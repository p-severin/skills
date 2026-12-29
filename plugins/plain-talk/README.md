# Plain Talk Plugin

Always-on plain-language rules for agent messages to people. Install it once,
and six agent harnesses apply the rules in every session.

```mermaid
flowchart TD
  R["rules/AGENTS.md"]
  R --> A["Antigravity"]
  R --> H["Claude Code, Codex"]
  R --> G["Grok Build"]
  R --> P["Pi"]
  R -. "parity check" .-> C["plain-talk.mdc"]
  C --> U["Cursor"]
```

`rules/AGENTS.md` is the single source of truth. `scripts/validate_catalog.py`
checks that the Cursor copy matches it.

## Install

Run from any directory. No clone is needed.

```bash
# Claude Code (user scope)
claude plugin marketplace add p-severin/skills --scope user
claude plugin install plain-talk@p-severin-skills --scope user

# Grok Build (installs into ~/.grok)
grok plugin install "p-severin/skills#plugins/plain-talk" --trust

# Codex (installs into ~/.codex)
codex plugin marketplace add p-severin/skills
codex plugin add plain-talk@p-severin-skills

# Pi (adds the package to ~/.pi/agent/settings.json)
pi install git:github.com/p-severin/skills

# Antigravity (or: agy plugin import claude, after the Claude Code install)
agy plugin install https://github.com/p-severin/skills/tree/main/plugins/plain-talk
```

On the next Codex start, Codex shows **Hooks need review**. Choose **Trust all
and continue**. Codex runs no plugin hook until you trust it.

Grok Build ignores hook output, so the plugin hooks cannot add the rules.
Add the plugin's `rules/` directory to `~/.grok/config.toml` instead. The path
stays the same after `grok plugin update`:

```toml
[paths]
extra_rule_dirs = ["~/.grok/installed-plugins/plain-talk-99a0b665/plugins/plain-talk/rules"]
```

If that directory does not exist, run `grok plugin details plain-talk` and use
the `path` it prints, followed by `/plugins/plain-talk/rules`.

Cursor CLI / IDE installs from an interactive menu. First add the marketplace:

```bash
cursor-agent plugin marketplace add https://github.com/p-severin/skills
```

Then run `/plugin` in `cursor-agent`, open **Marketplace**, select
`plain-talk`, and choose **Install for you (user scope)**.

`npx skills` also lists a `plain-talk` skill. That skill only adds the
`/plain-talk` toggle command. It does not install the rules.

## Toggle and Status

| Harness | Toggle | Status display |
| --- | --- | --- |
| Claude Code, Codex, Antigravity | `/plain-talk on\|off\|toggle\|status` | Claude Code: set `statusLine` in `~/.claude/settings.json` to `plugins/plain-talk/scripts/statusline.sh` |
| Pi | `/plain-talk on\|off\|toggle\|status` | Footer slot: `plain-talk: on` / `plain-talk: off` |
| Grok Build | Remove or restore the `extra_rule_dirs` entry | - |
| Cursor CLI / IDE | Uninstall or reinstall the plugin | - |

Every session starts with `plain-talk` enabled (`on`). Toggling applies only to
the current conversation:

- **Pi**: kept in memory for the current session (zero state files).
- **Claude Code / Codex / Antigravity**: ephemeral marker in
  `${TMPDIR:-/tmp}/plain-talk-<uid>/<session_id>` (removed on `on` and pruned
  automatically after 7 days or on reboot). In Antigravity, turning the session
  off injects a notice overriding the static `rules/AGENTS.md` and skips the
  `Stop` length check.

Inspect or toggle a specific session from the shell:

```bash
python3 plugins/plain-talk/scripts/plain_talk_mode.py --session <id> status  # or: on, off, toggle
```

## Per-Harness Mechanics

Every harness loads the full rules. Four of them also repeat a short reminder,
`scripts/reminder.txt`, with each message you send, because models drift from
the rules in long sessions. Antigravity skips the reminder in subagent
transcripts (no `USER_EXPLICIT` prompt), and Pi skips both rules and reminders
outside interactive `tui` mode (`rpc`, `json`, `print`).

Models also miscount words and drift on layout. In Antigravity, Claude Code,
Codex and Pi, `scripts/length_check.py` checks each finished answer outside
code blocks and tables: above 180 prose words (target 120), manual line breaks
inside paragraphs or list items, missing blank lines around lists, or 3 or more
code symbols or links packed inline on one line. When a check fails, it asks
the agent once for a clean rewrite while leaving concise vertical lists alone.
You see the first answer and the fixed one below it. The check skips answers read by a script or parent agent, such as `claude -p`,
`codex exec`, Antigravity subagents (transcripts without `USER_EXPLICIT` or
mismatched `ANTIGRAVITY_CONVERSATION_ID` / `ANTIGRAVITY_ROOT_CONVERSATION_ID`),
and runs with `CI=true` or `PLAIN_TALK=off`. Antigravity hooks do not expose a
dedicated `-p` flag, so local scripts using `agy -p` can pass
`PLAIN_TALK=off agy -p "..."`. `/plain-talk off` turns it off for the session.

| Harness | Rules | Reminder with each message | Files used |
| --- | --- | --- | --- |
| Antigravity | Native plugin rule merge | `PreInvocation` + `Stop` length check | `plugin.json`, `rules/AGENTS.md`, `hooks.json`, `scripts/agy_reminder.py`, `scripts/length_check.py` |
| Claude Code | `SessionStart` hook | `UserPromptSubmit` hook | `.claude-plugin/plugin.json`, `hooks/hooks.json`, `scripts/*.py` |
| Codex | `SessionStart` hook | `UserPromptSubmit` hook | `.codex-plugin/plugin.json`, `hooks/hooks.json`, `scripts/*.py` |
| Cursor CLI / IDE | `alwaysApply: true` MDC rule | None: Cursor hooks cannot add text to a message | `.cursor-plugin/plugin.json`, `cursor-rules/plain-talk.mdc` |
| Grok Build | `extra_rule_dirs` rule file | None: Grok ignores the output of this hook | `~/.grok/config.toml`, `rules/AGENTS.md` |
| Pi | `before_agent_start` system prompt section | Hidden `before_agent_start` message | `package.json`, `pi/index.ts` |
