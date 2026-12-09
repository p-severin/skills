---
name: plain-talk
description: "Use when the user wants to toggle plain-talk mode (on, off, toggle, or status)."
disable-model-invocation: true
---

# Plain Talk Mode

## Goal

Set or report the `plain-talk` mode (`on` or `off`) and confirm it in one line.

## Steps

1. If hook context says `(updated by hook)`, skip the script. Otherwise run `python3 ../../scripts/plain_talk_mode.py <arg>` from this skill directory (`on`, `off`, `toggle`; `status` when no argument).
2. Reply with one line: `plain-talk: <mode>`. In Cursor or Antigravity the rules are static files and ignore this mode, so tell the user to disable the rule (`agy plugin disable plain-talk`).
