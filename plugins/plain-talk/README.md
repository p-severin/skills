# Plain Talk Plugin

Always-on plain-language communication rules for user-facing messages.

`rules/AGENTS.md` is the single source of truth. `cursor-rules/plain-talk.mdc` carries the same text with Cursor frontmatter and is checked for parity by `scripts/check-repo.py`.

## Install From GitHub (From Any Repo)

Install globally from any directory, without a clone:

- **Claude Code** (user scope):
  ```bash
  claude plugin marketplace add p-severin/skills --scope user
  claude plugin install plain-talk@p-severin-skills --scope user
  ```
- **Grok Build**:
  Uses the same Claude-compatible marketplace commands (`.claude-plugin/marketplace.json`), or clone and place under `~/.grok/plugins/plain-talk`.
- **Codex** (installs into `~/.codex`):
  ```bash
  codex plugin marketplace add p-severin/skills
  codex plugin add plain-talk@p-severin-skills
  ```
- **Cursor CLI / IDE**:
  Add `p-severin/skills` (`.cursor-plugin/marketplace.json`), or link `cursor-rules/plain-talk.mdc` to `~/.cursor/rules/plain-talk.mdc`.
- **Pi** (adds the package to `~/.pi/agent/settings.json`; uses root `package.json`):
  ```bash
  pi install git:github.com/p-severin/skills
  ```
- **Antigravity**:
  ```bash
  agy plugin install https://github.com/p-severin/skills/tree/main/plugins/plain-talk
  ```
  (or `agy plugin import claude` after installing in Claude Code).

## Local Install and Uninstall (Cloned Repo)

From the repository root, link or unlink globally for all 6 harnesses (or pass specific harness names):

```bash
./scripts/link-plugins.sh
./scripts/link-plugins.sh --unlink
./scripts/link-plugins.sh --unlink claude codex
```

## Toggle On / Off & Status Bar

Toggle inside a session with `/plain-talk`:

```text
/plain-talk off
/plain-talk on
/plain-talk toggle
/plain-talk status
```

Or from the shell:

```bash
python3 plugins/plain-talk/scripts/plain_talk_mode.py off
python3 plugins/plain-talk/scripts/plain_talk_mode.py on
python3 plugins/plain-talk/scripts/plain_talk_mode.py status
```

- **Pi**: `/plain-talk on|off|toggle|status` works natively and updates the footer status slot (`plain-talk: on` / `plain-talk: off`).
- **Claude Code / Codex / Grok Build**: `/plain-talk on|off` flips `~/.config/plain-talk/mode` directly in the `UserPromptSubmit` hook. For Claude Code's status bar, point `statusLine` in `~/.claude/settings.json` to `plugins/plain-talk/scripts/statusline.sh`.
- **Antigravity**: toggle live with `agy plugin disable plain-talk` / `agy plugin enable plain-talk`.

## Per-Harness Mechanics

| Harness | Mechanism | Files used |
| --- | --- | --- |
| Antigravity | Native plugin rule merge | `plugin.json`, `rules/AGENTS.md` |
| Claude Code | `SessionStart` + 1-line `UserPromptSubmit` hook | `.claude-plugin/plugin.json`, `hooks/hooks.json`, `scripts/*.py` |
| Codex | `SessionStart` + `UserPromptSubmit` via OpenAI plugin extension | `plugin.json`, `hooks/hooks.json`, `scripts/*.py` |
| Cursor CLI / IDE | `alwaysApply: true` MDC rule | `.cursor-plugin/plugin.json`, `cursor-rules/plain-talk.mdc` |
| Grok Build | Claude-compatible `SessionStart` + `UserPromptSubmit` hooks | `.claude-plugin/plugin.json`, `hooks/hooks.json`, `scripts/*.py` |
| Pi | `before_agent_start` extension hook | `package.json`, `pi/index.ts` |
