# Skills

A catalog of agent skills and always-on plugins for people who use coding
agents. Install skills with `npx skills` and plugins with each harness CLI.

## Skills

```bash
npx skills add p-severin/skills --list             # list the skills
npx skills add p-severin/skills --skill <name>     # install into this project
npx skills add p-severin/skills --skill <name> -g  # install for your user
```

### Scraping

| Skill | When to use |
| --- | --- |
| [web-scraping-scout](skills/scraping/web-scraping-scout/SKILL.md) | Use when verifying sources, access and cost for a new target or replacement source, or extracting data once. |
| [web-scraping-build](skills/scraping/web-scraping-build/SKILL.md) | Use when creating or migrating a Scrapy project, adding a domain or field, or implementing a verified replacement source. |
| [web-scraping-deploy](skills/scraping/web-scraping-deploy/SKILL.md) | Use when deploying a tested Scrapy project or configuring and repairing its image, schedule, runtime secrets, monitoring or alerts. |
| [web-scraping-ops](skills/scraping/web-scraping-ops/SKILL.md) | Use when auditing a scraper run, diagnosing an unexplained failure or restoring previously working scraper behavior. |
| [web-scraping-references](skills/scraping/web-scraping-references/SKILL.md) | Use when looking up a shared scraping term, ownership rule, contract or tool. |

Use the [workflow map](skills/scraping/web-scraping-references/references/lifecycle.md)
to choose the owner and the [glossary](skills/scraping/web-scraping-references/references/glossary.md)
for shared terms. Install the five skills together so relative links resolve.
Agents can select Ops automatically. Invoke Scout, Build, Deploy and
References explicitly. Each workflow reads shared references by path.

### Engineering

| Skill | When to use |
| --- | --- |
| [clarify-requirements](skills/engineering/clarify-requirements/SKILL.md) | Use when the same requirement still allows different observable outcomes after checking the available sources. |
| [hook-setup](skills/engineering/hook-setup/SKILL.md) | Use when the user wants Python or JS/TS pre-commit hooks set up or repaired. |
| [issue-loop](skills/engineering/issue-loop/SKILL.md) | Use when draining a dependency graph of GitHub issues into verified, merged PRs across isolated worktrees and fresh CLI agent sessions. |
| [refine-md](skills/engineering/refine-md/SKILL.md) | Use when a README or other human-facing Markdown doc needs less text, verified commands, and visual structure that serves its purpose. |
| [severin-principle-api-design](skills/engineering/severin-principle-api-design/SKILL.md) | Use when deciding how Python callers express a task and use the result of a function, class or module. |
| [severin-principle-authorization](skills/engineering/severin-principle-authorization/SKILL.md) | Use when deciding whether an actor may perform an action on a specific resource in Python. |
| [severin-principle-boundaries](skills/engineering/severin-principle-boundaries/SKILL.md) | Use when sharing Python business rules across HTTP, CLI or worker entry points. |
| [severin-principle-control-flow](skills/engineering/severin-principle-control-flow/SKILL.md) | Use when simplifying Python branches and loops without changing which operations run or in what order. |
| [severin-principle-data-contracts](skills/engineering/severin-principle-data-contracts/SKILL.md) | Use when choosing which Python data contracts belong on a module's boundary so modules stay independent, or reducing redundant and deeply chained models. |
| [severin-principle-deep-modules](skills/engineering/severin-principle-deep-modules/SKILL.md) | Use when deciding which implementation details a Python module should hide so callers survive a private change. |
| [severin-principle-dependency-management](skills/engineering/severin-principle-dependency-management/SKILL.md) | Use when Python code constructs a concrete dependency that callers need to replace or share. |
| [severin-principle-domain-modeling](skills/engineering/severin-principle-domain-modeling/SKILL.md) | Use when Python models allow contradictory business states or store facts that can drift apart. |
| [severin-principle-error-handling](skills/engineering/severin-principle-error-handling/SKILL.md) | Use when defining Python error contracts, translating exceptions or checking callers with ty. |
| [severin-principle-functional-core](skills/engineering/severin-principle-functional-core/SKILL.md) | Use when testing a Python business calculation requires a clock, database or external service. |
| [severin-principle-idempotency](skills/engineering/severin-principle-idempotency/SKILL.md) | Use when a Python operation can repeat after a timeout, restart or partial write. |
| [severin-principle-module-encapsulation](skills/engineering/severin-principle-module-encapsulation/SKILL.md) | Use when deciding which Python modules may depend on each other and which names callers may import. |
| [severin-principle-naming](skills/engineering/severin-principle-naming/SKILL.md) | Use when choosing or changing Python names to express intent and observable behavior. |
| [severin-principle-simplicity](skills/engineering/severin-principle-simplicity/SKILL.md) | Use when a Python class, wrapper or extension point adds steps without solving a current problem. |
| [severin-principle-type-safety](skills/engineering/severin-principle-type-safety/SKILL.md) | Use when Python signatures let callers mix up values or lose type information that ty could check. |
| [show-change](skills/engineering/show-change/SKILL.md) | Use when proposing a change in code, UI, configuration, architecture, data, or process, or when a result is hard to picture. |
| [system-design-review](skills/engineering/system-design-review/SKILL.md) | Use when evaluating a Python system's architecture and deciding what to keep, restructure or redesign. |
| [to-contract-tickets](skills/engineering/to-contract-tickets/SKILL.md) | Use when the user wants a plan, spec, or conversation turned into tracker tickets whose interface, rules, and test names are fixed in a code contract before implementation. |
| [write-pr](skills/engineering/write-pr/SKILL.md) | Use when writing or updating a pull request title and description for a reviewer deciding whether to merge. |
| [write-ticket](skills/engineering/write-ticket/SKILL.md) | Use when the user asks to draft, create or update issue tracker tickets from a request, conversation, plan or specification. |

### Learning

| Skill | When to use |
| --- | --- |
| [anki-flashcards](skills/learning/anki-flashcards/SKILL.md) | Use when the user wants flashcards from text, a file, or a URL, or wants those cards as an Anki .apkg deck. |
| [create-flashcards](skills/learning/create-flashcards/SKILL.md) | Use when the user wants flashcards focused on what they need to remember and apply. |
| [draw-diagram](skills/learning/draw-diagram/SKILL.md) | Use when the user asks for a diagram, flowchart, architecture drawing, mind map or a picture of how something works, or when an explanation links 4 or more elements through a branch, a loop or 3 or more participants. |
| [explain](skills/learning/explain/SKILL.md) | Use when you want to understand a mechanism well enough to predict what happens in a new case. |
| [kolbs-reflection](skills/learning/kolbs-reflection/SKILL.md) | Use when the user asks for a Kolb cycle reflection or a socratic pass through Experience, Reflection, Abstraction, and Experiment. |

### Productivity

| Skill | When to use |
| --- | --- |
| [decision-review](skills/productivity/decision-review/SKILL.md) | Use when you want global defaults proposed from your objections, praise and decisions in the past week of Pi, Claude Code and Codex sessions. |
| [elon-algorithm](skills/productivity/elon-algorithm/SKILL.md) | Use when you want to cut an existing system or a new plan down to what it needs before you simplify, speed up or automate it. |
| [lavish-check](skills/productivity/lavish-check/SKILL.md) | Use when an agent has opened an HTML page with lavish-axi and is about to give the user its link. |
| [obsidian-notes](skills/productivity/obsidian-notes/SKILL.md) | Use when the user wants notes found, created, edited, summarized, or organized in an Obsidian vault. |
| [show-value](skills/productivity/show-value/SKILL.md) | Use when the user asks about practical value, gains, drawbacks, whether something is worth using, or which option to choose. |
| [skill-create](skills/productivity/skill-create/SKILL.md) | Use when creating a new agent skill from notes, links, a real task, or project artifacts. |
| [skill-refine](skills/productivity/skill-refine/SKILL.md) | Use when you want to check how well an existing skill meets your goal and improve it. |
| [step-by-step](skills/productivity/step-by-step/SKILL.md) | Use when a task has two or more open decisions, trade-offs, or recommendations to walk through with the user, or when the user asks to go step by step. |

## Plugins

Run the commands for your harness from any directory. No clone is needed.

<details>
<summary>Claude Code</summary>

```bash
claude plugin marketplace add p-severin/skills --scope user
claude plugin install plain-talk@p-severin-skills --scope user
```

</details>

<details>
<summary>Codex</summary>

```bash
codex plugin marketplace add p-severin/skills
codex plugin add plain-talk@p-severin-skills
```

On the next start, Codex shows **Hooks need review**. Choose **Trust all and
continue**. Codex runs no plugin hook until you trust it.

</details>

<details>
<summary>Cursor</summary>

1. Add the marketplace:

   ```bash
   cursor-agent plugin marketplace add https://github.com/p-severin/skills
   ```

2. Run `/plugin` in `cursor-agent` and open **Marketplace**.
3. Select `plain-talk` and choose **Install for you (user scope)**.

</details>

<details>
<summary>Grok Build</summary>

1. Install the plugin:

   ```bash
   grok plugin install "p-severin/skills#plugins/plain-talk" --trust
   ```

2. Add the rules to `~/.grok/config.toml`. Grok Build ignores hook output,
   so the hooks cannot load them:

   ```toml
   [paths]
   extra_rule_dirs = ["~/.grok/installed-plugins/plain-talk-99a0b665/plugins/plain-talk/rules"]
   ```

   If that directory is missing, run `grok plugin details plain-talk`. Use
   its `path` plus `/plugins/plain-talk/rules`.

</details>

<details>
<summary>Pi</summary>

```bash
pi install git:github.com/p-severin/skills
```

</details>

<details>
<summary>Antigravity</summary>

```bash
agy plugin install https://github.com/p-severin/skills/tree/main/plugins/plain-talk
# or, after the Claude Code install: agy plugin import claude
```

</details>

`npx skills` does not install plugins. Its `plain-talk` entry only adds the
`/plain-talk` toggle command.

| Plugin | Purpose |
| --- | --- |
| [plain-talk](plugins/plain-talk/README.md) | Always-on plain-language communication rules for user-facing messages. |

## Pi extensions

`pi install git:github.com/p-severin/skills` also loads these.

### All done

`extensions/all-done.ts` finishes the work so you do not have to ask "all
done?". When the agent changed a repository, it checks for uncommitted files,
unpushed commits, a missing pull request and failing checks. It asks the agent
once to fix them, then shows only what needs you:

```text
Your decision: ~/dotfiles (fix/account): merge PR #285? https://github.com/...
```

- Files that were already changed before the agent started are left alone.
- After you press Escape, it leaves the interrupted changes as they are.
- `/all-done off` turns it off for the session. It runs only in Pi's terminal
  UI and needs `gh` for pull requests.

### Footer

`extensions/footer.ts` shows one line during normal use:

```text
~/dotfiles  main ±2    opus 5.6 high · ctx 174k/300k (58%) · limit 73% · reset 3h41m
```

- The number after the slash is the model's context window. If your
  `compaction.reserveTokens` is above the default, it is the window minus it.
- `limit` shows how much of your subscription quota you used. At 70%, the
  footer also shows the time to reset when available. Without a subscription
  login or [quota-axi](https://www.npmjs.com/package/quota-axi), it shows cost.
- The footer hides routine fast mode and language server updates and
  `plain-talk: on`. Failures and other extensions' messages get a second line.
- To hide pi-lens's separate language list when idle, set
  `"widget": { "hideWhenClean": true }` in `~/.pi-lens/config.json`.
- To keep Pi's own footer, replace the package entry in
  `~/.pi/agent/settings.json`:

  ```json
  {
    "source": "git:github.com/p-severin/skills",
    "extensions": ["!extensions/footer.ts"]
  }
  ```
