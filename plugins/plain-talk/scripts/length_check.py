#!/usr/bin/env python3
"""Send an overlong final answer back to the agent once, on Stop."""

from __future__ import annotations

import json
import math
import os
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True
from plain_talk_mode import is_antigravity_child_env, is_enabled, is_env_disabled

TARGET_LINES = 15
# Between the target and this number, a second answer costs the reader more than it saves.
MAX_LINES = 20
LINE_WIDTH = 80
FENCE_RE = re.compile(r"^\s*(`{3,}|~{3,})")


def count_lines(text: str) -> int:
    """Count prose lines as the reader sees them: wrapped at 80, without code, tables and blanks."""
    total = 0
    fence = ""
    for line in text.splitlines():
        match = FENCE_RE.match(line)
        if fence:
            if match and match.group(1).startswith(fence):
                fence = ""
            continue
        if match:
            fence = match.group(1)
            continue
        stripped = line.strip()
        if stripped and not stripped.startswith("|"):
            total += math.ceil(len(stripped) / LINE_WIDTH)
    return total


def is_automated(data: dict) -> bool:
    """Tell whether a script, not a person, reads the answer. Shortening it would lose data."""
    if os.environ.get("CLAUDE_CODE_ENTRYPOINT", "").startswith("sdk"):
        return True
    # Grok Build also loads this hook, but its headless runs cannot be told apart yet.
    if os.environ.get("GROK_PLUGIN_ROOT"):
        return True
    if "turn_id" not in data:
        return False
    # Codex: `codex exec` marks its transcript, and `--ephemeral` runs have none.
    transcript = data.get("transcript_path")
    if not isinstance(transcript, str):
        return True
    try:
        with Path(transcript).open(encoding="utf-8") as file:
            return json.loads(file.readline())["payload"]["source"] == "exec"
    except (OSError, ValueError, KeyError, TypeError):
        return False


def _reason(lines: int) -> str:
    return (
        f"Plain talk length check: your last message has {lines} lines and the limit is "
        f"{TARGET_LINES}. If the user explicitly asked for this length in chat, reply only "
        "with one sentence saying that the full answer is above. Otherwise write it again in "
        f"at most {TARGET_LINES} lines (about 120 words). "
        "Keep the answer, the root cause, serious risks and every question the user must "
        "answer. Drop the least useful points whole. If the user asked for long material, "
        "save it to a file and give the path. Send only the shorter message and do not "
        "mention this check."
    )


def _is_antigravity(data: dict) -> bool:
    return any(
        key in data
        for key in ("conversationId", "transcriptPath", "terminationReason", "continuationActive")
    )


def _read_full_entry(full_path: Path, line_idx: int, step_index: object) -> dict | None:
    try:
        with full_path.open(encoding="utf-8") as file:
            fallback: dict | None = None
            for idx, raw in enumerate(file):
                if idx == line_idx:
                    parsed = json.loads(raw)
                    if isinstance(parsed, dict) and (
                        step_index is None or parsed.get("step_index") == step_index
                    ):
                        return parsed
                if step_index is not None and f'"step_index":{step_index}' in raw.replace(" ", ""):
                    parsed = json.loads(raw)
                    if isinstance(parsed, dict) and parsed.get("step_index") == step_index:
                        fallback = parsed
            return fallback
    except (OSError, ValueError):
        return None


def _read_antigravity_last_message(transcript_path: str) -> str | None:
    """Read the current turn's final model response from an Antigravity transcript.

    Skips subagent and system-triggered transcripts that have no explicit user prompt.
    """
    path = Path(transcript_path)
    try:
        raw_lines = path.read_text(encoding="utf-8").splitlines()
    except OSError:
        return None

    has_user_input = False
    last_idx = -1
    last_entry: dict | None = None
    for idx, raw in enumerate(raw_lines):
        if not raw.strip():
            continue
        try:
            entry = json.loads(raw)
        except ValueError:
            continue
        if not isinstance(entry, dict):
            continue
        if entry.get("type") == "USER_INPUT":
            last_idx = -1
            last_entry = None
            if entry.get("source") == "USER_EXPLICIT":
                has_user_input = True
        elif entry.get("type") == "PLANNER_RESPONSE" and entry.get("source") == "MODEL":
            last_idx = idx
            last_entry = entry

    if not has_user_input or last_entry is None:
        return None

    truncated = last_entry.get("truncated_fields")
    if isinstance(truncated, list) and "content" in truncated:
        full_entry = _read_full_entry(
            path.with_name("transcript_full.jsonl"),
            last_idx,
            last_entry.get("step_index"),
        )
        if full_entry is not None:
            last_entry = full_entry

    content = last_entry.get("content")
    return content if isinstance(content, str) and content.strip() else None


def _review_antigravity(data: dict) -> dict:
    if data.get("continuationActive") or data.get("error") or is_env_disabled() or is_antigravity_child_env():
        return {}
    termination = data.get("terminationReason")
    if isinstance(termination, str) and termination and termination != "NO_TOOL_CALL":
        return {}
    conversation_id = data.get("conversationId")
    if isinstance(conversation_id, str) and conversation_id and not is_enabled(conversation_id):
        return {}
    transcript_path = data.get("transcriptPath")
    if not isinstance(transcript_path, str) or not transcript_path:
        return {}
    text = _read_antigravity_last_message(transcript_path)
    if not text:
        return {}
    lines = count_lines(text)
    if lines <= MAX_LINES:
        return {}
    return {"decision": "continue", "reason": _reason(lines)}


def review(data: dict) -> dict:
    if _is_antigravity(data):
        return _review_antigravity(data)
    text = data.get("last_assistant_message")
    session_id = data.get("session_id")
    if not isinstance(text, str) or data.get("stop_hook_active") or is_automated(data) or is_env_disabled():
        return {}
    if isinstance(session_id, str) and session_id and not is_enabled(session_id):
        return {}
    lines = count_lines(text)
    if lines <= MAX_LINES:
        return {}
    return {"decision": "block", "reason": _reason(lines)}


def main() -> int:
    try:
        data = json.load(sys.stdin)
    except ValueError:
        data = {}
    json.dump(review(data) if isinstance(data, dict) else {}, sys.stdout, ensure_ascii=False)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
