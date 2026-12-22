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


def is_first_call(raw: str) -> bool:
    try:
        data = json.loads(raw)
        # protojson may omit a zero, so a missing number means the first call.
        return int(data.get("invocationNum", 0)) == 0
    except (AttributeError, TypeError, ValueError):
        return False


def main() -> int:
    payload: dict = {}
    if is_first_call(sys.stdin.read()):
        reminder = Path(__file__).with_name("reminder.txt").read_text(encoding="utf-8").strip()
        payload = {"injectSteps": [{"systemMessage": {"systemMessage": reminder}}]}
    json.dump(payload, sys.stdout, ensure_ascii=False)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
