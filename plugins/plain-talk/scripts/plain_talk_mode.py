#!/usr/bin/env python3
"""Toggle or inspect per-session plain-talk mode (on/off) using ephemeral tmp markers."""

from __future__ import annotations

import os
import re
import sys
import time
from pathlib import Path

STALE_SECONDS = 7 * 24 * 60 * 60
OFF_MARKER = b"off\n"
SAFE_ID_RE = re.compile(r"[^A-Za-z0-9._-]+")


def state_dir() -> Path:
    override = os.environ.get("PLAIN_TALK_STATE_DIR")
    if override:
        return Path(override).expanduser()
    tmp_root = os.environ.get("TMPDIR") or "/tmp"
    return Path(tmp_root) / f"plain-talk-{os.getuid()}"


def sanitize_session_id(session_id: str) -> str:
    cleaned = SAFE_ID_RE.sub("_", session_id.strip()).strip(".")
    return cleaned


def marker_path(session_id: str) -> Path | None:
    safe = sanitize_session_id(session_id)
    if not safe:
        return None
    return state_dir() / safe


def _prune_stale(directory: Path) -> None:
    cutoff = time.time() - STALE_SECONDS
    try:
        entries = list(directory.iterdir())
    except OSError:
        return
    for entry in entries:
        try:
            # PLAIN_TALK_STATE_DIR can hold files that are not ours.
            if entry.is_file() and entry.stat().st_mtime < cutoff and entry.read_bytes() == OFF_MARKER:
                entry.unlink(missing_ok=True)
        except OSError:
            continue


def current_mode(session_id: str) -> str:
    path = marker_path(session_id)
    if path is None or not path.is_file():
        return "on"
    try:
        value = path.read_text(encoding="utf-8").strip().lower()
    except OSError:
        return "on"
    return "off" if value == "off" else "on"


def set_mode(session_id: str, mode: str) -> str:
    path = marker_path(session_id)
    if path is None:
        raise ValueError("missing session_id")
    if mode == "on":
        path.unlink(missing_ok=True)
        return "on"
    directory = path.parent
    directory.mkdir(parents=True, exist_ok=True, mode=0o700)
    _prune_stale(directory)
    path.write_bytes(OFF_MARKER)
    return "off"


def toggle_mode(session_id: str) -> str:
    return set_mode(session_id, "off" if current_mode(session_id) == "on" else "on")


def is_enabled(session_id: str) -> bool:
    return current_mode(session_id) == "on"


def is_env_disabled() -> bool:
    """Return True when the environment opts out of plain-talk (CI or PLAIN_TALK=off)."""
    plain_talk = os.environ.get("PLAIN_TALK", "").strip().lower()
    if plain_talk in ("0", "false", "off", "no"):
        return True
    ci = os.environ.get("CI", "").strip().lower()
    return ci not in ("", "0", "false", "no")


def is_antigravity_child_env() -> bool:
    """Return True when Antigravity env vars mark this process as a subagent."""
    conv = os.environ.get("ANTIGRAVITY_CONVERSATION_ID", "").strip()
    root = os.environ.get("ANTIGRAVITY_ROOT_CONVERSATION_ID", "").strip()
    return bool(conv and root and conv != root)


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if len(args) not in (2, 3) or args[0] != "--session" or not args[1].strip():
        print(
            "usage: plain_talk_mode.py --session <id> [on|off|toggle|status]",
            file=sys.stderr,
        )
        return 2
    session_id = args[1]
    action = args[2].lower() if len(args) == 3 else "status"
    if action == "status":
        print(current_mode(session_id))
        return 0
    if action in ("on", "off"):
        print(set_mode(session_id, action))
        return 0
    if action == "toggle":
        print(toggle_mode(session_id))
        return 0
    print(
        "usage: plain_talk_mode.py --session <id> [on|off|toggle|status]",
        file=sys.stderr,
    )
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
