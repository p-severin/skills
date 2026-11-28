---
name: refine-md
description: "Use when a README or other human-facing Markdown doc needs less text, verified commands, and visual structure that serves its purpose."
disable-model-invocation: true
metadata:
  version: "1.1.0"
---

# Refine Markdown Doc

## Goal

Rewrite one human-facing Markdown doc for the reader and section plan the
user approved. The doc states its purpose under the title, and every line
carries a fact, a command, or an instruction for that reader. Done means the
doc follows the approved plan, `scripts/check_md.py` exits `0`, and the fact
ledger explains every dropped fact.

## Workflow

### 1. Scope and snapshot

- Accept `README.md`, `CONTRIBUTING.md`, `docs/**/*.md`, and other docs that
  people read. For agent-facing files (`CLAUDE.md`, `AGENTS.md`, `SKILL.md`,
  prompts), stop and point to `skill-refine`: agents need different rules.
- Skip generated docs (a "generated" or "DO NOT EDIT" header, or a docs
  generator in the repo). Name the source file instead.
- Copy the original to the scratchpad as `before.md`.
- Run the baseline: `python3 scripts/check_md.py <doc>` from this skill's
  directory.

**Done when** `before.md` exists and the baseline error count is recorded.

### 2. Reader and plan (checkpoint)

Draft a plan and show it to the user. Wait for approval before step 3:
without this checkpoint, agents keep content for every possible reader.

```markdown
Reader: <who> uses <doc> to <outcome>.
Sections:
1. <H2> - <what it holds>
Cut: <section or fact> - <reason>
Validator conflicts: <rule, proposed change> or none
```

- Derive reader and outcome from the doc and the repo, not from the intro.
- Give each doc one reader. Put content for other readers under `Cut`. For a
  user README, that means contributing guides, validation and release steps,
  and dev-only scripts. Git history keeps the removed text.
- When the doc covers 2+ artifact kinds that readers install differently,
  plan one H2 per kind. Each kind gets its inventory and install commands
  for every supported target, in the form from the step 5 table. A link to
  another doc never replaces a target's install commands.
- Otherwise use this order: purpose, prerequisites, install or quick start,
  usage, configuration, architecture, troubleshooting, links. Omit sections
  without facts.
- When a repo validator (CI, pre-commit) enforces structure that blocks the
  plan, list the conflict and propose the validator change. Edit the
  validator only after approval: the validator serves the doc.
- Ask before you create new files.

**Done when** the user has approved the plan.

### 3. Fact ledger

List every fact in `before.md`: commands, flags, versions, ports, paths, env
vars, URLs, prerequisites, warnings, and limits. Prerequisites matter most:
shortening drops them first, and readers then fail on the first run.

| # | Fact | Line | Verified by | Fate |
| --- | --- | --- | --- | --- |
| 1 | Node 20+ | 12 | `.nvmrc` | keep |
| 2 | `npm run dev` | 18 | `package.json` uses pnpm | fix: `pnpm dev` |
| 3 | Badge row (6) | 3 | - | remove: decoration |
| 4 | `make bootstrap` | 30 | `Makefile` | remove: plan `Cut` |

Repo files override doc claims. Check lockfiles, manifests, CI workflows,
`Makefile`, and `scripts/`. Fix stale facts and log the fix in the ledger.

**Done when** every code span, URL, and command in `before.md` has a row.

### 4. Command verification

Give each command exactly one status:

- `traced: <file>` - the command exists in a manifest, task file, or CI.
- `ran: ok` - you ran it. Run only read-only or local commands: `--help`,
  install into the project, lint, test, build, dry runs.
- `unverified: <reason>` - deploy, publish, migrations, paid or networked
  side effects, or credentials you lack. Ask the user before you run one.

**Done when** every command in the ledger has a status.

### 5. Rewrite

Follow the approved plan. Pick the form for each fact with this table:

| Content | Form |
| --- | --- |
| Command the reader runs | fenced `bash` block, one command per line |
| Several commands | one block, aligned `# what it does` comments |
| Steps with an order | numbered list |
| 3+ items with 2+ shared attributes | table |
| 3+ components or steps with flow | Mermaid `flowchart`, max 12 nodes |
| Content for a minority, longer than 15 lines | `<details>` block |
| Install commands for 1-2 targets (harness, OS) | one block, a commented group per target |
| Install commands for 3+ targets | one `<details>` per target, target name in `<summary>` |
| Reference data owned by another file (`.env.example`) | one-line link |
| Symptom and fix | `**symptom** -> fix` bullet |

Text rules:

- Put a 1-2 sentence purpose paragraph right under the H1. Name what the
  doc gives and who it is for.
- Lead a command block with at most one imperative sentence.
- Use one idea per sentence, max 25 words, active voice, and imperatives for
  instructions.
- Wrap prose at 80 characters. Indent list continuation lines.
- Keep one term for one concept and keep the doc's language.
- Delete restated titles, "This section describes", marketing adjectives,
  and hand-written TOCs. GitHub renders an outline, and hand TOCs go stale.
- Use no emoji, no em dash (U+2014), and at most 3 badges.

**Done when** each ledger fate is applied and each section serves the purpose.

### 6. Verify

```bash
python3 scripts/check_md.py <doc> --before <scratch>/before.md \
  --mermaid-dir <scratch>/mermaid
npx -y @mermaid-js/mermaid-cli -i <scratch>/mermaid/diagram-1.mmd \
  -o <scratch>/mermaid/diagram-1.png -b white
```

- Compare the doc with the approved plan. Every planned H2 exists, and
  nothing under `Cut` remains.
- Fix every `ERROR` and rerun until the script exits `0`.
- Fix every `WARN` or give its reason in the report.
- Log each `dropped` warning in the ledger as `remove: <reason>`.
- Render each diagram to PNG and view the image. Fix crossing edges and
  labels that wrap mid-word. If `mmdc` cannot start a browser, list the
  diagram under `Open`.
- Run `grep -rn "<doc file name>#" . --exclude-dir=.git`. Every hit must
  point to a heading that still exists. Renamed headings break inbound links
  that `check_md.py` cannot see.
- Run the repo's own checks (pre-commit, CI lint). Some repos validate
  README text, such as catalog tables.

**Done when** the doc matches the plan and the script exits `0`. No inbound
anchor is broken, every diagram renders or is listed as open, and repo checks
pass.

### 7. Report

```markdown
Purpose: <reader> uses <doc> to <outcome>.
Prose words: <before> -> <after> (<delta>%). Errors: <n> -> 0.

| Section | Change | Why |
| --- | --- | --- |

| Command | Status |
| --- | --- |

| Removed fact | Reason |
| --- | --- |

Open: <unverified commands, unrendered diagrams, or "none">
```

## Gotchas

- In Mermaid labels, quote text with `()`, `:`, or `/`: `A["Run (local)"]`.
  A node ID named `end` breaks the diagram.
- Two sources that feed the same two targets always cross in a layered
  diagram. Drop the node that the text already explains.
- Long paths in node labels wrap mid-word. Use the file name only.
- The first `mermaid-cli` run can fail while it downloads a browser. Rerun
  once before you list the diagram as open.
- Inside `<details>`, leave a blank line after `</summary>`. Otherwise,
  GitHub shows the code fence as raw text.
- A wrapped list item needs continuation lines indented to the item text.
  Otherwise, the list breaks.
- The `filler` warning matches words like "just" inside valid phrases. Keep
  the word when deletion changes the meaning, and say so in the report.
