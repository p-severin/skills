#!/usr/bin/env python3
"""Emit the plain-talk reminder once per user message in Antigravity.

Antigravity calls PreInvocation before every model call, so this stays silent
on the follow-up calls after tool results. It rejects the whole output if the
JSON has any key other than the documented ones.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path


def is_subagent_session(data: dict) -> bool:
    """Detect Antigravity subagent or system-only runs so their output stays uncut."""
    transcript_path = data.get("transcriptPath")
    if isinstance(transcript_path, str) and transcript_path:
        path = Path(transcript_path)
        if path.is_file():
            has_entries = False
            try:
                for raw in path.read_text(encoding="utf-8").splitlines():
                    if not raw.strip():
                        continue
                    try:
                        entry = json.loads(raw)
                    except ValueError:
                        continue
                    if not isinstance(entry, dict):
                        continue
                    has_entries = True
                    if entry.get("type") == "USER_INPUT" and entry.get("source") == "USER_EXPLICIT":
                        return False
            except OSError:
                return False
            if has_entries:
                return True
    if "lastUserInput" in data:
        val = data.get("lastUserInput")
        if not isinstance(val, str) or not val.strip():
            return True
    return False


def should_remind(raw: str) -> bool:
    try:
        data = json.loads(raw)
        if not isinstance(data, dict):
            return False
        # protojson may omit a zero, so a missing number means the first call.
        if int(data.get("invocationNum", 0)) != 0:
            return False
        return not is_subagent_session(data)
    except (AttributeError, TypeError, ValueError):
        return False


def main() -> int:
    payload: dict = {}
    if should_remind(sys.stdin.read()):
        reminder = Path(__file__).with_name("reminder.txt").read_text(encoding="utf-8").strip()
        payload = {"injectSteps": [{"systemMessage": {"systemMessage": reminder}}]}
    json.dump(payload, sys.stdout, ensure_ascii=False)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
