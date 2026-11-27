#!/usr/bin/env python3
"""Inject plain-talk rules on SessionStart for Claude Code, Codex, and Grok Build."""

from __future__ import annotations

import json
import sys
from pathlib import Path


def main() -> int:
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
