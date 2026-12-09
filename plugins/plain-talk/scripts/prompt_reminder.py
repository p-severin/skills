#!/usr/bin/env python3
"""Handle /plain-talk commands and emit a 1-line reminder on UserPromptSubmit."""

from __future__ import annotations

import json
import re
import sys

sys.dont_write_bytecode = True
from plain_talk_mode import current_mode, is_enabled, set_mode, toggle_mode

REMINDER = (
    "Plain talk active: lead with the answer, keep simple replies to ~5 lines "
    "(1 sentence + up to 3 tight bullets), state root cause over symptoms, "
    "omit headings/tables unless comparing 4+ items or asked for detail, "
    "and wrap every line at under 80 characters."
)

CMD_RE = re.compile(
    r"^\s*/(?:plain-talk:)?plain-talk(?:\s+(on|off|toggle|status))?\s*$",
    re.IGNORECASE,
)


def read_prompt() -> str:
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
    for key in ("prompt", "lastUserInput"):
        val = data.get(key)
        if isinstance(val, str):
            return val
    return ""


def emit(context: str) -> int:
    payload = {
        "hookSpecificOutput": {
            "hookEventName": "UserPromptSubmit",
            "additionalContext": context,
        }
    }
    json.dump(payload, sys.stdout, ensure_ascii=False)
    sys.stdout.write("\n")
    return 0


def main() -> int:
    prompt = read_prompt()
    match = CMD_RE.match(prompt)
    if match:
        action = (match.group(1) or "status").lower()
        if action in ("on", "off"):
            mode = set_mode(action)
        elif action == "toggle":
            mode = toggle_mode()
        else:
            mode = current_mode()
        return emit(
            f"plain-talk mode is now {mode} "
            "(updated by hook) — do not run plain_talk_mode.py again. "
            f"Confirm `plain-talk: {mode}` in one short line."
        )
    if not is_enabled():
        sys.stdout.write("{}\n")
        return 0
    return emit(REMINDER)


if __name__ == "__main__":
    raise SystemExit(main())
