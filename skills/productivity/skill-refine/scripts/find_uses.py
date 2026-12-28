#!/usr/bin/env python3
"""List past uses of a skill and what the user wrote next.

Reads the local history of Pi, Claude Code and Codex. The output holds the
user's own words, so an agent can look for complaints without guessing keywords.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections.abc import Iterator
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any

SKILL_BLOCK = re.compile(r"<skill name=\"([^\"]+)\".*?</skill>", re.DOTALL)
WRAPPER = re.compile(r"</?inline_skills>")
AUTOMATED = "not a user request"
SAME_TURN_SECONDS = 5
QUESTION_WIDTH = 160


@dataclass
class Message:
    """One thing the user wrote, with the way the skill was started, if any."""

    time: float
    text: str
    used: str = ""
    is_answer: bool = False


@dataclass
class Session:
    """One conversation in one tool."""

    tool: str
    path: str
    messages: list[Message] = field(default_factory=list)
    loads: list[tuple[float, str]] = field(default_factory=list)


def read_jsonl(path: Path) -> Iterator[dict[str, Any]]:
    """Yield every valid JSON object, because a live session can end mid-line."""
    with path.open(encoding="utf-8", errors="replace") as lines:
        for line in lines:
            try:
                item = json.loads(line)
            except json.JSONDecodeError:
                continue
            if isinstance(item, dict):
                yield item


def plain_text(content: object) -> str:
    """Join the text parts of a message."""
    if isinstance(content, str):
        return content
    if not isinstance(content, list):
        return ""
    parts = [part.get("text", "") for part in content if isinstance(part, dict)]
    return "\n".join(part for part in parts if isinstance(part, str))


def typed_call(skill: str) -> re.Pattern[str]:
    """Match /skill, /skill:skill, /plugin:skill and $skill, but not a path."""
    name = re.escape(skill)
    return re.compile(rf"(?:^|\s)[/$](?:[a-z0-9-]+:)?{name}(?=[\s.,?!:;)]|$)")


def user_message(time: float, raw: str, skill: str) -> Message | None:
    """Clean one user message and note whether it started the skill."""
    if AUTOMATED in raw[:200]:
        return None
    pasted = skill in SKILL_BLOCK.findall(raw)
    text = WRAPPER.sub("", SKILL_BLOCK.sub("", raw)).strip()
    called = pasted or typed_call(skill).search(text) is not None
    return Message(time, text, "user" if called else "")


def seconds(stamp: object) -> float:
    """Convert an ISO time to seconds."""
    if not isinstance(stamp, str):
        return 0.0
    return datetime.fromisoformat(stamp).timestamp()


def pi_load(item: dict[str, Any], skill: str) -> str:
    """Say who loaded the skill in this Pi record, or return an empty string."""
    kind = item.get("customType")
    if kind == "loaded-skill":
        return "agent" if (item.get("data") or {}).get("name") == skill else ""
    if kind == "inline-skill":
        names = SKILL_BLOCK.findall(plain_text(item.get("content")))
        return "user" if skill in names else ""
    message = item.get("message") or {}
    if message.get("role") != "assistant":
        return ""
    for part in message.get("content") or []:
        if (
            isinstance(part, dict)
            and str(part.get("name")).lower() == "read"
            and f"/{skill}/SKILL.md" in json.dumps(part.get("arguments"))
        ):
            return "agent"
    return ""


def typed_answers(message: dict[str, Any]) -> Iterator[str]:
    """Yield answers that the user typed instead of picking an option."""
    details = message.get("details")
    if message.get("toolName") != "ask_user_question" or not isinstance(details, dict):
        return
    answers = details.get("answers") or {}
    for item in details.get("questions") or []:
        question = item.get("question", "")
        answer = rest = str(answers.get(question) or "")
        for option in item.get("options") or []:
            rest = rest.replace(option.get("label", ""), "")
        if rest.strip(" ,"):
            yield f"{answer} (answer to: {shorten(question, QUESTION_WIDTH)})"


def pi_sessions(home: Path, skill: str) -> Iterator[Session]:
    """Read Pi sessions. A forked session repeats old records, so skip those."""
    seen: set[tuple[object, object]] = set()
    for path in sorted((home / ".pi/agent/sessions").rglob("*.jsonl")):
        if "subagent" in str(path) or "/run-" in str(path):
            continue
        session = Session("pi", str(path))
        for item in read_jsonl(path):
            key = (item.get("id"), item.get("timestamp"))
            if key in seen:
                continue
            seen.add(key)
            message = item.get("message") or {}
            time = seconds(item.get("timestamp"))
            if message.get("role") == "user":
                found = user_message(time, plain_text(message.get("content")), skill)
                if found:
                    session.messages.append(found)
            elif who := pi_load(item, skill):
                session.loads.append((time, who))
            for answer in typed_answers(message):
                session.messages.append(Message(time, answer, is_answer=True))
        yield session


@dataclass
class PromptLog:
    """A log that keeps the user's words but not the answers."""

    tool: str
    path: Path
    transcripts: Path
    id_key: str
    time_key: str
    text_key: str
    ticks_per_second: int


def prompt_sessions(log: PromptLog, skill: str) -> Iterator[Session]:
    """Group a prompt log by session and link the full transcript if it exists."""
    if not log.path.exists():
        return
    full = {path.stem[-36:]: str(path) for path in log.transcripts.rglob("*.jsonl")}
    sessions: dict[str, Session] = {}
    for item in read_jsonl(log.path):
        name = str(item.get(log.id_key) or item.get("project") or "")
        where = full.get(name, f"{log.path} (prompts only, session {name})")
        session = sessions.setdefault(name, Session(log.tool, where))
        time = float(item.get(log.time_key) or 0) / log.ticks_per_second
        found = user_message(time, str(item.get(log.text_key) or ""), skill)
        if found:
            session.messages.append(found)
    yield from sessions.values()


def attach_loads(session: Session) -> None:
    """Mark the message that led to each load."""
    session.messages.sort(key=lambda message: message.time)
    for time, who in session.loads:
        limit = time + (SAME_TURN_SECONDS if who == "user" else 0)
        before = [message for message in session.messages if message.time <= limit]
        if before and not before[-1].used:
            before[-1].used = who


def shorten(text: str, limit: int) -> str:
    """Put a message on one line and cut it."""
    line = " ".join(text.split())
    return line if len(line) <= limit else line[:limit] + " [...]"


def following(session: Session, use: int, replies: int) -> Iterator[int]:
    """Yield the use, the next messages, and every typed answer among them."""
    yield use
    for i in range(use + 1, len(session.messages)):
        if not session.messages[i].is_answer:
            replies -= 1
        if replies < 0:
            return
        yield i


def describe(session: Session, replies: int, width: int) -> tuple[float, str] | None:
    """Show the uses in one session and the messages that followed them."""
    attach_loads(session)
    uses = [i for i, message in enumerate(session.messages) if message.used]
    if not uses:
        return None
    shown = sorted({i for use in uses for i in following(session, use, replies)})
    last = session.messages[uses[-1]].time
    day = datetime.fromtimestamp(last).date()
    lines = [f"## {day} {session.tool}, uses: {len(uses)}", f"Log: {session.path}"]
    for i in shown:
        message = session.messages[i]
        mark = f"USE by {message.used}: " if message.used else ""
        lines.append(f"- {mark}{shorten(message.text, width)}")
    return last, "\n".join(lines)


def main() -> int:
    """Print the uses, newest first."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("skill", help="skill name, for example draw-diagram")
    parser.add_argument("--limit", type=int, default=15, help="newest sessions")
    parser.add_argument("--replies", type=int, default=5, help="messages after a use")
    parser.add_argument("--width", type=int, default=400, help="characters per message")
    parser.add_argument("--home", type=Path, default=Path.home(), help="home folder")
    args = parser.parse_args()

    claude = args.home / ".claude"
    codex = args.home / ".codex"
    logs = [
        PromptLog(
            tool="claude",
            path=claude / "history.jsonl",
            transcripts=claude / "projects",
            id_key="sessionId",
            time_key="timestamp",
            text_key="display",
            ticks_per_second=1000,
        ),
        PromptLog(
            tool="codex",
            path=codex / "history.jsonl",
            transcripts=codex / "sessions",
            id_key="session_id",
            time_key="ts",
            text_key="text",
            ticks_per_second=1,
        ),
    ]
    by_tool = {"pi": list(pi_sessions(args.home, args.skill))}
    by_tool |= {log.tool: list(prompt_sessions(log, args.skill)) for log in logs}

    blocks: list[tuple[float, str]] = []
    for tool, sessions in by_tool.items():
        described = (describe(s, args.replies, args.width) for s in sessions)
        found = [block for block in described if block]
        blocks += found
        print(f"{tool}: used in {len(found)} of {len(sessions)} sessions")
    blocks.sort(reverse=True)
    print(f"Showing {min(args.limit, len(blocks))} of {len(blocks)}, newest first.\n")
    print("\n\n".join(text for _, text in blocks[: args.limit]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
