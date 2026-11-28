---
name: plain-talk
description: "Use when the user wants to toggle plain-talk mode (on, off, toggle, or status)."
disable-model-invocation: true
---

# Plain Talk Mode

Toggle or check whether `plain-talk` is active (`on` or `off`).

## Steps

1. Check whether hook context already updated the mode (`(updated by hook)`). If so, skip running `plain_talk_mode.py` and go to step 2. Otherwise, run `python3 ../../scripts/plain_talk_mode.py <arg>` from this skill directory (`on`, `off`, `toggle`, or `status` if no argument was given).
2. Reply with one short line showing `plain-talk: <mode>`.
3. If running in Antigravity or Cursor where rules are static files rather than hooks, note that `agy plugin disable plain-talk` / `agy plugin enable plain-talk` (or disabling the Cursor rule) controls the always-on rule directly.
