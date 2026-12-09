#!/usr/bin/env python3
"""Handle per-session /plain-talk commands and emit a 1-line reminder on UserPromptSubmit."""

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


def read_hook_input() -> tuple[str, str]:
    if sys.stdin.isatty():
        return "", ""
    raw = sys.stdin.read().strip()
    if not raw:
        return "", ""
    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        return "", ""
    if not isinstance(data, dict):
        return "", ""
    prompt = ""
    for key in ("prompt", "lastUserInput"):
        val = data.get(key)
        if isinstance(val, str):
            prompt = val
            break
    session_id = ""
    for key in ("session_id", "sessionId"):
        val = data.get(key)
        if isinstance(val, str) and val.strip():
            session_id = val.strip()
            break
    return prompt, session_id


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
    prompt, session_id = read_hook_input()
    match = CMD_RE.match(prompt)
    if match:
        action = (match.group(1) or "status").lower()
        if not session_id:
            if action == "status":
                return emit(
                    "plain-talk mode is on (updated by hook) - do not run plain_talk_mode.py again. "
                    "Confirm `plain-talk: on` in one short line."
                )
            return emit(
                "Per-session plain-talk toggle unavailable: hook input had no session_id (updated by hook). "
                "Tell the user in one short line that this harness did not provide a session_id."
            )
        if action in ("on", "off"):
            mode = set_mode(session_id, action)
        elif action == "toggle":
            mode = toggle_mode(session_id)
        else:
            mode = current_mode(session_id)
        return emit(
            f"plain-talk mode is now {mode} for this session "
            "(updated by hook) - do not run plain_talk_mode.py again. "
            f"Confirm `plain-talk: {mode}` in one short line."
        )
    if session_id and not is_enabled(session_id):
        sys.stdout.write("{}\n")
        return 0
    return emit(REMINDER)


if __name__ == "__main__":
    raise SystemExit(main())
