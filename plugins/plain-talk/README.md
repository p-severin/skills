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

`rules/AGENTS.md` is the single source of truth. `scripts/check-repo.py`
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
the `path` it prints, followed by `/plugins/plain-talk/rules`. From a clone,
point `extra_rule_dirs` at the clone's `plugins/plain-talk/rules` instead.

Cursor CLI / IDE installs from an interactive menu. First add the marketplace:

```bash
cursor-agent plugin marketplace add https://github.com/p-severin/skills
```

Then run `/plugin` in `cursor-agent`, open **Marketplace**, select
`plain-talk`, and choose **Install for you (user scope)**.

`npx skills` also lists a `plain-talk` skill. That skill only adds the
`/plain-talk` toggle command. It does not install the rules.

From a clone, run the link script in the repository root. Harness names are
`antigravity`, `claude`, `codex`, `cursor`, `grok`, and `pi`.

```bash
./scripts/link-plugins.sh                        # link all harnesses
./scripts/link-plugins.sh --unlink               # unlink all harnesses
./scripts/link-plugins.sh --unlink claude codex  # unlink named harnesses
```

## Toggle and Status

| Harness | Toggle | Status display |
| --- | --- | --- |
| Claude Code, Codex | `/plain-talk on\|off\|toggle\|status` | Claude Code: set `statusLine` in `~/.claude/settings.json` to `plugins/plain-talk/scripts/statusline.sh` |
| Pi | `/plain-talk on\|off\|toggle\|status` | Footer slot: `plain-talk: on` / `plain-talk: off` |
| Antigravity | `agy plugin disable plain-talk` / `agy plugin enable plain-talk` | - |
| Grok Build | Remove or restore the `extra_rule_dirs` entry | - |
| Cursor CLI / IDE | Uninstall or reinstall the plugin | - |

All hook-based harnesses share one state file: `~/.config/plain-talk/mode`.
Change the state from the shell:

```bash
python3 plugins/plain-talk/scripts/plain_talk_mode.py status  # or: on, off, toggle
```

## Per-Harness Mechanics

| Harness | Mechanism | Files used |
| --- | --- | --- |
| Antigravity | Native plugin rule merge | `plugin.json`, `rules/AGENTS.md` |
| Claude Code | `SessionStart` + 1-line `UserPromptSubmit` hook | `.claude-plugin/plugin.json`, `hooks/hooks.json`, `scripts/*.py` |
| Codex | `SessionStart` + `UserPromptSubmit` hooks | `.codex-plugin/plugin.json`, `hooks/hooks.json`, `scripts/*.py` |
| Cursor CLI / IDE | `alwaysApply: true` MDC rule | `.cursor-plugin/plugin.json`, `cursor-rules/plain-talk.mdc` |
| Grok Build | `extra_rule_dirs` rule file (Grok ignores hook output) | `~/.grok/config.toml`, `rules/AGENTS.md` |
| Pi | `before_agent_start` extension hook | `package.json`, `pi/index.ts` |
