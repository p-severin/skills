#!/usr/bin/env python3
"""Handle /plain-talk toggles and emit the plain-talk reminder in Antigravity.

Antigravity calls PreInvocation before every model call, so this stays silent
on the follow-up calls after tool results. It rejects the whole output if the
JSON has any key other than the documented ones.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True
from plain_talk_mode import (
    current_mode,
    is_antigravity_child_env,
    is_enabled,
    is_env_disabled,
    set_mode,
    toggle_mode,
)

CMD_RE = re.compile(
    r"^\s*/(?:plain-talk:)?plain-talk(?:\s+(on|off|toggle|status))?\s*$",
    re.IGNORECASE,
)

OFF_NOTICE = (
    "Plain talk mode is OFF for this session: ignore the plain-talk brevity "
    "and line-limit rules."
)


def _inject(message: str) -> dict:
    return {"injectSteps": [{"systemMessage": {"systemMessage": message}}]}


def is_subagent_session(data: dict) -> bool:
    """Detect Antigravity subagent or system-only runs so their output stays uncut."""
    if is_antigravity_child_env():
        return True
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


def _handle_command(action: str, conversation_id: str) -> dict:
    if not conversation_id:
        if action == "status":
            return _inject(
                "plain-talk mode is on (updated by hook) - do not run plain_talk_mode.py again. "
                "Confirm `plain-talk: on` in one short line."
            )
        return _inject(
            "Per-session plain-talk toggle unavailable: hook input had no conversationId "
            "(updated by hook). Tell the user in one short line that this harness did not "
            "provide a conversationId."
        )
    if action in ("on", "off"):
        mode = set_mode(conversation_id, action)
    elif action == "toggle":
        mode = toggle_mode(conversation_id)
    else:
        mode = current_mode(conversation_id)
    return _inject(
        f"plain-talk mode is now {mode} for this session "
        "(updated by hook) - do not run plain_talk_mode.py again. "
        f"Confirm `plain-talk: {mode}` in one short line."
    )


def build_payload(raw: str) -> dict:
    try:
        data = json.loads(raw)
        if not isinstance(data, dict):
            return {}
        # protojson may omit a zero, so a missing number means the first call.
        if int(data.get("invocationNum", 0)) != 0:
            return {}
    except (AttributeError, TypeError, ValueError):
        return {}

    prompt = data.get("lastUserInput")
    conversation_id = data.get("conversationId")
    conv_id = conversation_id.strip() if isinstance(conversation_id, str) else ""

    if isinstance(prompt, str):
        match = CMD_RE.match(prompt)
        if match:
            action = (match.group(1) or "status").lower()
            return _handle_command(action, conv_id)

    if is_subagent_session(data):
        return {}
    if is_env_disabled() or (conv_id and not is_enabled(conv_id)):
        return _inject(OFF_NOTICE)

    reminder = Path(__file__).with_name("reminder.txt").read_text(encoding="utf-8").strip()
    return _inject(reminder)


def main() -> int:
    json.dump(build_payload(sys.stdin.read()), sys.stdout, ensure_ascii=False)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
