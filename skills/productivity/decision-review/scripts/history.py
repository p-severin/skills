"""Read local session logs without persisting a second copy of the history."""

import argparse
import json
import os
import re
import sys
from collections import Counter
from datetime import UTC, datetime, timedelta
from pathlib import Path


def plain(content):
    if isinstance(content, str):
        return content
    return "\n".join(
        block.get("text", "")
        for block in content or []
        if block.get("type") in ("text", "input_text", "output_text")
    )


def replies(details):
    """Option labels are the agent's words, even when the user clicked them."""
    if not isinstance(details, dict) or details.get("cancelled"):
        return
    for q in details.get("questions", []):
        if not isinstance(q, dict) or "question" not in q:
            continue
        prompt = q["question"]
        answer = details.get("answers", {}).get(prompt, "")
        if not isinstance(answer, str) or not answer.strip():
            continue
        labels = {opt["label"] for opt in q.get("options", [])}
        if q.get("multiSelect"):
            # A label can contain commas. Free text follows the selected labels.
            options = sorted(labels, key=len, reverse=True)
            while answer and answer not in labels:
                prefix = next((s for s in options if answer.startswith(s + ", ")), None)
                if prefix is None:
                    break
                answer = answer.removeprefix(prefix + ", ")
        if answer.strip() and answer not in labels:
            yield "reply", answer, prompt


def turns(source, row):
    t = row.get("type")
    if source == "codex":
        msg = row.get("payload") or {}
        if t == "event_msg" and msg.get("type") == "user_message":
            yield "user", msg["message"], ""
        elif t == "response_item" and msg.get("type") == "message":
            yield msg["role"], plain(msg["content"]), ""
        return
    msg = row.get("message") or {}
    if source == "pi":
        if t != "message":
            return
        if (
            msg.get("role") == "toolResult"
            and msg.get("toolName") == "ask_user_question"
        ):
            yield from replies(msg.get("details"))
            return
    elif t not in ("assistant", "user") or any(
        row.get(key) for key in ("isSidechain", "isMeta", "isCompactSummary")
    ):
        return
    elif "toolUseResult" in row:
        yield from replies(row["toolUseResult"])
        return
    if msg.get("role") in ("assistant", "user"):
        yield msg["role"], plain(msg.get("content")), ""


def clean(text):
    text = re.sub(r"<skill\b[^>]*>.*?</skill>", "", text, flags=re.DOTALL).strip()
    if text.startswith(
        (
            "<",
            "# AGENTS.md instructions",
            "The following is the Codex agent history",
            "\u2063FIRSTMATE_OP:",
            "FIRSTMATE_OP:",
            "This session is being continued from a previous",
            "Base directory for this skill:",
            "Another Claude session sent a message:",
            "[Request interrupted by user",
        )
    ):
        return ""
    text = re.sub(r"https?://\S+|\S{1,100}@\S+\.\S+|[\w+/=-]{36,}", "[redacted]", text)
    text = re.sub(
        r"(?i)\b(\w*(?:token|secret|password|api_key)|bearer|hasło)\s*[:= ]\s*\S+",
        r"\1 [redacted]",
        text,
    )
    return " ".join(text.split())


def scan(source, path, start, end, context):
    previous = ""
    project = path.parent.name
    seen = set()
    last_text = last_type = None
    with path.open("rb") as stream:
        for line, raw in enumerate(stream, 1):
            try:
                row = json.loads(raw)
                if row.get("type") in ("session", "session_meta"):
                    meta = row.get("payload", row)
                    origin = meta.get("source")
                    if isinstance(origin, dict) and "subagent" in origin:
                        return
                    project = Path(meta.get("cwd") or project).name
                    continue
                for role, body, question in turns(source, row):
                    if role not in ("user", "assistant", "reply") or not body:
                        continue
                    when = datetime.fromisoformat(row["timestamp"])
                    if not start <= when < end:
                        continue
                    if role == "assistant":
                        if context:
                            previous = clean(body)[-800:]
                        continue
                    text = clean(body)
                    if source == "codex" and text:
                        # Some versions log each turn as both an event and a message.
                        duplicate = text == last_text and row["type"] != last_type
                        last_text, last_type = text, row["type"]
                        if duplicate:
                            continue
                    if not text or (when, text) in seen:
                        continue
                    seen.add((when, text))
                    cwd = Path(row.get("cwd") or project).name
                    yield line, when, cwd, role, text, clean(question) or previous
                    previous = ""
            except (ValueError, KeyError, TypeError, AttributeError) as error:
                print(
                    f"Skipped {path.name}:{line}: {type(error).__name__}",
                    file=sys.stderr,
                )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--exclude", help="current session UUID when not exported")
    parser.add_argument(
        "--context", nargs="+", help="show full turns and prior context for refs"
    )
    parser.add_argument(
        "--page", type=int, help="1-based page of 80 previews (default: all)"
    )
    parser.add_argument(
        "--find", help="search full user text with a case-insensitive regex"
    )
    parser.add_argument("--end", help="reuse the UTC end timestamp from the first run")
    args = parser.parse_args()
    end = datetime.fromisoformat(args.end) if args.end else datetime.now(UTC)
    if end.tzinfo is None:
        parser.error("--end requires a timezone")
    match = re.compile(args.find, re.IGNORECASE) if args.find else None
    start = end - timedelta(days=7)
    print(f"Window {start.isoformat()} to {end.isoformat()}")
    home = Path.home()
    codex = Path(os.getenv("CODEX_HOME") or home / ".codex")
    roots = [
        (
            "pi",
            Path(
                os.getenv("PI_CODING_AGENT_SESSION_DIR") or home / ".pi/agent/sessions"
            ),
            "*/*.jsonl",
        ),
        (
            "claude",
            Path(os.getenv("CLAUDE_CONFIG_DIR") or home / ".claude") / "projects",
            "*/*.jsonl",
        ),
        ("codex", codex / "sessions", "**/rollout-*.jsonl"),
        ("codex", codex / "archived_sessions", "**/rollout-*.jsonl"),
    ]
    active = {
        os.getenv(k)
        for k in ("PI_SESSION_ID", "CODEX_THREAD_ID", "CLAUDE_CODE_SESSION_ID")
    }
    active.add(args.exclude)
    if not any(active) and not os.getenv("PI_SESSION_FILE"):
        parser.error(
            "Pass --exclude CURRENT_SESSION_UUID or use a shell with the session ID"
        )
    counts = Counter()
    sessions = set()
    shown = set()
    index = 0
    for source, root, pattern in roots:
        if not root.is_dir():
            print(f"Absent: {root}", file=sys.stderr)
            continue
        for path in sorted(root.glob(pattern)):
            sid = path.stem[-36:]
            if sid in active or str(path) == os.getenv("PI_SESSION_FILE"):
                continue
            key = f"{source}/{sid[:13]}"
            if args.context and not any(
                ref.startswith(key + ":") for ref in args.context
            ):
                continue
            try:
                for line, when, cwd, role, text, prompt in scan(
                    source, path, start, end, args.context
                ):
                    ref = f"{key}:{line}"
                    if args.context and ref not in args.context:
                        continue
                    if match and not match.search(text):
                        continue
                    index += 1
                    counts[source] += 1
                    sessions.add(key)
                    if args.page and (index - 1) // 80 + 1 != args.page:
                        continue
                    if key not in shown:
                        print(f"\n{key} {cwd}")
                        shown.add(key)
                    if args.context and prompt:
                        print("  Context only:", prompt)
                    if not args.context and len(text) > 250:
                        text = text[:165] + " [...] " + text[-80:]
                    print(when.astimezone().date(), ref, role, text)
            except OSError as error:
                print(f"Skipped {path.name}: {error.strerror}", file=sys.stderr)
    print(f"Turns {dict(counts)}, total {index}. Sessions matched: {len(sessions)}")


if __name__ == "__main__":
    main()
