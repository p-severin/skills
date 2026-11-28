# Skills

This repository is the catalog of agent skills. Each skill lives at `skills/<group>/<skill>/`. Install one skill with the skills CLI.

```bash
npx skills add p-severin/skills --skill <name>
```

`scripts/link-skills.sh` links every skill into `~/.claude/skills` and `~/.agents/skills`.

## Install a Plugin

Install a plugin globally (user scope) on any machine, without a clone:

```bash
claude plugin marketplace add p-severin/skills --scope user
claude plugin install plain-talk@p-severin-skills --scope user
```

Inside a Claude Code session, the same commands are:

```text
/plugin marketplace add p-severin/skills
/plugin install plain-talk@p-severin-skills
```

`npx skills` does not install plugins. Its `plain-talk` entry only adds the
`/plain-talk` toggle command.

For Codex, Cursor, Pi, Grok Build, and Antigravity, see
[plugins/plain-talk/README.md](plugins/plain-talk/README.md#install).
In a cloned repository, `scripts/link-plugins.sh` links every plugin under
`plugins/` locally.

## Validation

Install the local hook:

```bash
uvx pre-commit install --install-hooks
```

Run every check manually:

```bash
uvx pre-commit run --all-files
```

The hook runs `scripts/check-repo.py` (with `skills-ref` in an isolated
environment) and `ruff` pyflakes checks on Python scripts, matching CI.
After changing `disable-model-invocation` in a `SKILL.md`, run
`python3 scripts/check-repo.py --sync-codex` to regenerate `agents/openai.yaml`.

## Scraping

| Skill | When to use |
| --- | --- |
| [web-scraping-scout](skills/scraping/web-scraping-scout/SKILL.md) | Use when the user wants a site scouted before a scraper is built or redesigned, or the scrape request is still unclear. |
| [web-scraping-ops](skills/scraping/web-scraping-ops/SKILL.md) | Use when a scraper already exists and the user wants a failing run diagnosed or a run audited before the data is trusted. |
| [web-scraping-references](skills/scraping/web-scraping-references/SKILL.md) | Use when another scraping skill points at a shared reference, or when a scraping workflow needs one shared reference loaded. |
| [scrapy-build](skills/scraping/scrapy-build/SKILL.md) | Use when the user wants a Scrapy project created, a domain or spider added, or page objects written. |
| [scrapy-deploy](skills/scraping/scrapy-deploy/SKILL.md) | Use when the user wants an existing Scrapy project deployed or scheduled. |

## Engineering

| Skill | When to use |
| --- | --- |
| [hook-setup](skills/engineering/hook-setup/SKILL.md) | Use when the user wants Python or JS/TS pre-commit hooks set up or repaired. |
| [issue-loop](skills/engineering/issue-loop/SKILL.md) | Use when draining a dependency graph of GitHub issues into verified, merged PRs across isolated worktrees and fresh CLI agent sessions. |
| [refine-md](skills/engineering/refine-md/SKILL.md) | Use when a README or other human-facing Markdown doc needs less text, verified commands, and visual structure that serves its purpose. |
| [show-the-change](skills/engineering/show-the-change/SKILL.md) | Use when proposing a change in code, UI, configuration, architecture, data, or process, or when a result is hard to picture. |
| [to-contract-tickets](skills/engineering/to-contract-tickets/SKILL.md) | Use when the user wants a plan, spec, or conversation turned into tracker tickets whose interface, rules, and test names are fixed in a code contract before implementation. |

## Learning

| Skill | When to use |
| --- | --- |
| [anki-flashcards](skills/learning/anki-flashcards/SKILL.md) | Use when the user wants flashcards from text, a file, or a URL, or wants those cards as an Anki .apkg deck. |
| [kolbs-reflection](skills/learning/kolbs-reflection/SKILL.md) | Use when the user asks for a Kolb cycle reflection or a socratic pass through Experience, Reflection, Abstraction, and Experiment. |

## Productivity

| Skill | When to use |
| --- | --- |
| [obsidian-notes](skills/productivity/obsidian-notes/SKILL.md) | Use when the user wants notes found, created, edited, summarized, or organized in an Obsidian vault. |
| [skill-create](skills/productivity/skill-create/SKILL.md) | Use when creating a new agent skill from notes, links, a real task, or project artifacts. |
| [skill-refine](skills/productivity/skill-refine/SKILL.md) | Use when auditing, testing, or improving an existing agent skill from feedback, traces, or a no-skill baseline. |
| [step-by-step](skills/productivity/step-by-step/SKILL.md) | Use when a task has two or more open decisions, trade-offs, or recommendations to walk through with the user, or when the user asks to go step by step. |

## Plugins

| Plugin | Purpose |
| --- | --- |
| [plain-talk](plugins/plain-talk/README.md) | Always-on plain-language communication rules for user-facing messages. |
