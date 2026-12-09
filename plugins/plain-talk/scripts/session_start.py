#!/usr/bin/env python3
"""Inject plain-talk rules on SessionStart for Claude Code, Codex, and Grok Build."""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
from plain_talk_mode import is_enabled


def read_session_id() -> str:
    if sys.stdin.isatty():
        return ""
    raw = sys.stdin.read().strip()
    if not raw:
        return ""
    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        return ""
    if not isinstance(data, dict):
        return ""
    for key in ("session_id", "sessionId"):
        val = data.get(key)
        if isinstance(val, str) and val.strip():
            return val.strip()
    return ""


def main() -> int:
    session_id = read_session_id()
    if session_id and not is_enabled(session_id):
        sys.stdout.write("{}\n")
        return 0
    rules_path = Path(__file__).resolve().parent.parent / "rules" / "AGENTS.md"
    rules = rules_path.read_text(encoding="utf-8").strip()
    payload = {
        "hookSpecificOutput": {
            "hookEventName": "SessionStart",
            "additionalContext": rules,
        }
    }
    json.dump(payload, sys.stdout, ensure_ascii=False)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
