---
name: plain-talk
description: "Use when the user wants to toggle plain-talk mode (on, off, toggle, or status) for the current session."
disable-model-invocation: true
---

# Plain Talk Mode

## Goal

Report or toggle `plain-talk` mode (`on` or `off`) for the current session and confirm in one line.

## Decision Tree

1. **Static-rule harness** (Antigravity, Cursor, Grok Build): skip any script (these harnesses load static rules, which no script can switch off) and reply in one line:
   - Antigravity: `plain-talk: static rule - run \`agy plugin disable plain-talk\` (or \`enable\`).`
   - Cursor: `plain-talk: static rule - disable or uninstall \`plain-talk\` via \`/plugin\`.`
   - Grok Build: `plain-talk: static rule - remove or restore \`extra_rule_dirs\` in \`~/.grok/config.toml\`.`
2. **Hook/extension harness** (Claude Code, Codex, Pi):
   - If hook context contains `(updated by hook)` -> do not run `plain_talk_mode.py` (the hook already updated this session's state; re-running `toggle` would flip it back). Confirm `plain-talk: <mode>` in one line, or report the hook's one-line error if no `session_id` was provided.
   - If the argument is non-empty and not one of `on`, `off`, `toggle`, `status` -> reply `usage: /plain-talk [on|off|toggle|status]`.
   - Otherwise (no hook intercepted, e.g. standalone skill installed without the plugin) -> reply in one line that per-session `/plain-talk` requires the installed plugin hook or Pi extension as a standalone `/plain-talk <arg>` command.
