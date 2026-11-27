# Plain Talk Plugin

Always-on plain-language communication rules for user-facing messages.

`rules/AGENTS.md` is the single source of truth. `cursor-rules/plain-talk.mdc` carries the same text with Cursor frontmatter and is checked for parity by `scripts/check-repo.py`.

## Install From GitHub (From Any Repo)

Once pushed to `p-severin/skills`, install globally from any directory:

- **Claude Code**:
  ```text
  /plugin marketplace add p-severin/skills
  /plugin install plain-talk@p-severin-skills
  ```
- **Grok Build**:
  Uses the same Claude-compatible marketplace commands (`.claude-plugin/marketplace.json`), or clone and place under `~/.grok/plugins/plain-talk`.
- **Codex**:
  Add `p-severin/skills` (`.agents/plugins/marketplace.json`) or install via `/plugins`.
- **Cursor CLI / IDE**:
  Add `p-severin/skills` (`.cursor-plugin/marketplace.json`), or link `cursor-rules/plain-talk.mdc` to `~/.cursor/rules/plain-talk.mdc`.
- **Pi**:
  Add `"git:github.com/p-severin/skills"` to `packages` in `~/.pi/agent/settings.json` (uses root `package.json`).
- **Antigravity**:
  ```bash
  agy plugin install https://github.com/p-severin/skills/tree/main/plugins/plain-talk
  ```
  (or `agy plugin import claude` after installing in Claude Code).

## Local Install (Cloned Repo)

From the repository root, symlink globally for all 6 harnesses (or pass specific harness names):

```bash
./scripts/link-plugins.sh
./scripts/link-plugins.sh antigravity claude codex cursor grok pi
```

## Per-Harness Mechanics

| Harness | Mechanism | Files used |
| --- | --- | --- |
| Antigravity | Native plugin rule merge | `plugin.json`, `rules/AGENTS.md` |
| Claude Code | `SessionStart` hook (`additionalContext`) | `.claude-plugin/plugin.json`, `hooks/hooks.json`, `scripts/session_start.py` |
| Codex | `SessionStart` hook via OpenAI plugin extension | `plugin.json`, `hooks/hooks.json`, `scripts/session_start.py` |
| Cursor CLI / IDE | `alwaysApply: true` MDC rule | `.cursor-plugin/plugin.json`, `cursor-rules/plain-talk.mdc` |
| Grok Build | Claude-compatible `SessionStart` hook | `.claude-plugin/plugin.json`, `hooks/hooks.json`, `scripts/session_start.py` |
| Pi | `before_agent_start` extension hook | `package.json`, `pi/index.ts` |
