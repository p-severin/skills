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
from plain_talk_mode import is_enabled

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


def review(data: dict) -> dict:
    text = data.get("last_assistant_message")
    session_id = data.get("session_id")
    if not isinstance(text, str) or data.get("stop_hook_active") or is_automated(data):
        return {}
    if isinstance(session_id, str) and session_id and not is_enabled(session_id):
        return {}
    lines = count_lines(text)
    if lines <= MAX_LINES:
        return {}
    return {
        "decision": "block",
        "reason": (
            f"Plain talk length check: your last message has {lines} lines and the limit is "
            f"{TARGET_LINES}. If the user explicitly asked for this length in chat, reply only "
            "with one sentence saying that the full answer is above. Otherwise write it again in "
            f"at most {TARGET_LINES} lines (about 120 words). "
            "Keep the answer, the root cause, serious risks and every question the user must "
            "answer. Drop the least useful points whole. If the user asked for long material, "
            "save it to a file and give the path. Send only the shorter message and do not "
            "mention this check."
        ),
    }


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
