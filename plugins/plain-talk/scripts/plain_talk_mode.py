#!/usr/bin/env python3
"""Toggle or inspect the plain-talk active mode (on/off)."""

from __future__ import annotations

import os
import sys
from pathlib import Path


def state_path() -> Path:
    override = os.environ.get("PLAIN_TALK_STATE_FILE")
    if override:
        return Path(override).expanduser()
    return Path.home() / ".config" / "plain-talk" / "mode"


def current_mode() -> str:
    path = state_path()
    if not path.is_file():
        return "on"
    value = path.read_text(encoding="utf-8").strip().lower()
    return "off" if value == "off" else "on"


def set_mode(mode: str) -> str:
    path = state_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(f"{mode}\n", encoding="utf-8")
    return mode


def toggle_mode() -> str:
    return set_mode("off" if current_mode() == "on" else "on")


def is_enabled() -> bool:
    return current_mode() == "on"


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if not args or (len(args) == 1 and args[0] == "status"):
        print(current_mode())
        return 0
    if len(args) == 1 and args[0] in ("on", "off"):
        print(set_mode(args[0]))
        return 0
    if len(args) == 1 and args[0] == "toggle":
        print(toggle_mode())
        return 0
    print("usage: plain_talk_mode.py [on|off|toggle|status]", file=sys.stderr)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
