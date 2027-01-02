# Changelog

## 9.1.0

`explain` (`2.0.0`) opens with the bigger problem, finds the one missing fact
and only then chooses a form. Small questions get an answer in chat. Visual
stories modeled on Sam Rose's article about quantization build a drawing part
by part and ask for a prediction before each surprise.

## 9.0.0

Apply the 2026-12-31 skill review. Delete `issue-loop` and `refine-md`.
Merge `anki-flashcards` into `create-flashcards`, `to-contract-tickets`
into `write-ticket`, and `show-value` into `show-change`. Rewrite
`hook-setup` for `prek` and `p-severin/dev-hooks`. Update `obsidian-notes`
to the current vault. The catalog has 37 skills and 1 plugin.

## 8.29.0

Add `lavish-check`. It loads a Lavish page in its real frame and stops the
agent from sharing invisible text, blocked fonts or missing images.
The catalog has 42 skills and 1 plugin.

## 8.28.1

The Pi footer shortens context and quota labels and hides routine status
messages. Language server failures still appear on a separate line.

## 8.28.0

The Pi package adds a one-line footer with context tokens and subscription
limit. It replaces Pi's footer for everyone who installs the package in Pi.
The catalog has 41 skills and 1 plugin.

## 8.27.0

`skill-refine` (`3.0.0`) is rewritten. It checks real past results against the
user's goal, offers 1 to 3 ways to fix each flaw and waits for a yes to the
real result.

## 8.26.0

`show-value` (`2.5.0`) tries the ability a choice depends on before saying that an
option works for the user.

## 8.25.0

`show-value` (`2.4.0`) states what the reader loses by following
a recommendation.

## 8.24.0

`severin-principle-data-contracts` (`1.2.0`) catches dead legacy migration
validators, stored derived fields, ceremony `*Input` wrappers, trivial key/value
item classes, and logging-only diagnostic dataclasses, and requires naming every
proposed deletion symbol explicitly.

## 8.23.1

`severin-principle-data-contracts` (`1.1.1`) passes the strict style and type
checks and warns about code it could not read.

## 8.23.0

`severin-principle-data-contracts` (`1.1.0`) audits all 4 boundary class roles
(core payload, mode enums, input wrappers, and result/error containers) one
decision per turn with exact fields and readers, and checks hidden producer
cache/resume reads before cutting persisted fields.

## 8.22.0

Add user-invoked `elon-algorithm` under productivity. It questions requirements
and deletes parts before it simplifies, speeds up or automates the rest. The
catalog has 41 skills and 1 plugin.

## 8.21.1

`skill-create` no longer compares a new skill with an agent that does not have it.

## 8.21.0

Add `severin-principle-data-contracts`. It designs Python module boundary contracts
from first principles on one real JSON example, trims duplicate, leaky, and deeply
chained boundary models via `scripts/inventory_models.py`, and leaves private module
internals untouched. The catalog has 40 skills and 1 plugin.

## 8.20.0

`plain-talk` replaces hard 80-character line wraps with fast-reading layout rules
(vertical lists for 3+ items, code backticks, bold left anchors, short paragraphs,
and digits) and switches `length_check.py` to word limits (120/180 words) plus
automatic checks for manual hard wraps, tight lists, and inline 3+ symbol lists.

## 8.19.0

`web-scraping-scout` names the browser tools for finding a page's data requests:
`agent-browser` first, Chrome DevTools MCP as the fallback.

## 8.18.1

`step-by-step` asks in chat. It opens a page for visual comparisons or on request.

## 8.18.0

`skill-refine` improves a skill in a loop: goal, real uses and complaints, shared
cause, one change, and a comparison that the user judges. The catalog has 39 skills
and 1 plugin.

## 8.17.1

`step-by-step` shows the route first and each decision on one page with drawings.

## 8.17.0

`draw-diagram` answers "how does it work" with a picture instead of messages.

## 8.16.1

`draw-diagram` reports every object that covers a text in a picture.

## 8.16.0

`draw-diagram` lines up the labels in pictures and names objects that look alike.

## 8.15.1

`draw-diagram` no longer turns off the protection of Chrome when root runs it.

## 8.15.0

`draw-diagram` draws pictures of how something works, not only boxes and arrows.

## 8.14.4

`draw-diagram` no longer leaves an empty band inside titled frames.

## 8.14.3

`draw-diagram` reports an empty source instead of drawing a blank picture.

## 8.14.2

`draw-diagram` no longer drops ticket numbers such as #158 from messages.

## 8.14.1

`draw-diagram` breaks long labels into rows instead of rejecting the diagram.

## 8.14.0

Add `draw-diagram`. It draws steps, messages between participants and concept
maps from a short text source, as a page or an SVG file. The catalog has 39
skills and 1 plugin.

## 8.13.0

`plain-talk` adds per-session `/plain-talk on|off|toggle|status` in
Antigravity, skips length checks and reminders under `CI` or `PLAIN_TALK=off`
(for scripted `agy -p`), and tests `pi/index.ts` in CI. The catalog has 38
skills and 1 plugin.

## 8.12.1

`plain-talk` now leaves subagent and non-interactive runs untouched in
Antigravity (`PreInvocation`) and Pi (`before_agent_start`). The catalog has
38 skills and 1 plugin.

## 8.12.0

`plain-talk` now also checks finished answer length in Antigravity on `Stop`
and asks once for a shorter version above 20 prose lines. The catalog has 38
skills and 1 plugin.

## 8.11.1

`plain-talk` no longer deletes old files it did not create. The catalog has
38 skills and 1 plugin.

## 8.11.0

`plain-talk` picks the shape of an answer from the kind of question and
explains how things work by tracing one real example. It also sends answers
over 20 lines back to the agent once. The catalog has 38 skills and 1 plugin.

## 8.10.3

`issue-loop` no longer implements a merged ticket again when its issue could
not be closed. The catalog has 38 skills and 1 plugin.

## 8.10.2

`web-scraping-ops` withholds the verdict when the run stats and the exported
records differ in count. The catalog has 38 skills and 1 plugin.

## 8.10.1

The `web-scraping-build` HTTP client template closes every client even when
one fails to close. The catalog has 38 skills and 1 plugin.

## 8.10.0

Add `write-ticket` to turn user decisions into independently verifiable
tickets. The agent asks for approval of the breakdown before publishing.
The catalog has 38 skills and 1 plugin.

## 8.9.0

Add `clarify-requirements` under engineering. It uses examples to resolve
ambiguous requirements before implementation. The catalog has 37 skills
and 1 plugin.

## 8.8.0

Add two user-invoked Python principles for API design and module
encapsulation. Update deep modules. The three skills use one refund
example to distinguish calls, private changes and supported imports.
API design first agrees on the module's purpose with its owner.

The list of skills moves from `scripts/validate_catalog.py` to
`scripts/skill_catalog.py`. The catalog has 36 skills and 1 plugin.

## 8.7.0

Add `write-pr` to show the effect, cost and risk of a change before
reviewers open the diff. The catalog has 34 skills and 1 plugin.

## 8.6.0

Add `decision-review` for proposing global defaults from the past week of
agent sessions. The catalog has 33 skills and 1 plugin.

## 8.5.0

`plain-talk` caps long answers at 15 lines, explains topics to a first-time
reader and repeats its reminder in Pi and Antigravity. The catalog has 32
skills and 1 plugin.

## 8.4.4

`issue-loop` no longer merges a PR that targets the wrong branch. The
catalog has 32 skills and 1 plugin.

## 8.4.3

`issue-loop` no longer merges on a `PASS` from a reviewer that timed out or
failed. The catalog has 32 skills and 1 plugin.

## 8.4.2

`issue-loop` no longer overwrites commits that someone else pushed to a
ticket branch. The catalog has 32 skills and 1 plugin.

## 8.4.1

`system-design-review` explains each problem in plain language before
proposing a design. The catalog has 32 skills and 1 plugin.

## 8.4.0

Add `system-design-review` for reviewing the design of a Python system.
It collects import, complexity and Git co-change evidence, applies the
`severin-principle-*` skills in priority order and validates the review
before presenting it. The catalog has 32 skills and 1 plugin.

## 8.3.0

Rename `scripts/check-repo.py` to `scripts/validate_catalog.py`.
Use the new path for validation and `--sync-codex`.

Add `severin-principle-naming` for choosing Python names without changing
behavior. Its examples cover operations, values and design problems that
a rename cannot fix. The catalog has 31 skills and 1 plugin.

## 8.2.0

Add five user-invoked Python principles for authorization, deep modules,
dependency management, functional core and simplicity. Each pairs a
Python example with a refactor and checks for the behavior that matters.
The catalog has 30 skills and 1 plugin.

## 8.1.0

Add six user-invoked Python principles under engineering: boundaries,
control flow, domain modeling, error handling, idempotency and type safety.
Each compares two implementations of the same operation. The catalog has
25 skills and 1 plugin.

## 8.0.0

Rename `scrapy-build` and `scrapy-deploy` to `web-scraping-build` and
`web-scraping-deploy`. Update installed names, pinned paths and saved
commands together. Only `web-scraping-ops` allows automatic selection.
The four workflows share a glossary and an ownership map.

## 7.2.0

Add `explain` under learning for teaching a mechanism through a worked
example or an interactive experiment. The catalog has 19 skills and 1 plugin.

## 7.1.0

Add user-invoked `create-flashcards` under learning for goal-driven recall,
comparison, and application cards, with optional Anki export. The catalog has
18 skills and 1 plugin.

## 7.0.0

Rename `show-the-change` to `show-change` under engineering and overhaul it as a visual-first skill (`lavish-axi` Soft Slate 4-block template with dark inline SVG, right glossary sidebar, stacked Recommendation/Risk footer, and optional NavBar for multi-part changes; Markdown/ASCII/diff fallback; `## Goal`, `show-value` boundary). The catalog has 17 skills and 1 plugin.

## 6.0.0

Remove `emil-engineering-vocabulary`. Upstream `freekmurze/dotfiles` has no license, and this repository is public under MIT. The catalog has 17 skills and 1 plugin.
## 5.4.0

Add user-invoked `emil-engineering-vocabulary` under engineering. It names a frontend concept from a vague description. Upstream `freekmurze/dotfiles` publishes this skill with no license. The catalog has 18 skills and 1 plugin.

## 5.3.0

Add model-invoked `show-value` skill under productivity for translating features into concrete gains, material drawbacks, and conditional recommendations. The catalog has 17 skills and 1 plugin.

## 5.2.0

Add user-invoked `refine-md` skill under engineering for tightening human-facing Markdown docs, with a deterministic `check_md.py` validator for purpose, line and sentence length, filler, links, anchors, badges, and dropped facts. The catalog has 16 skills and 1 plugin.

## 5.1.0

Add user-invoked `issue-loop` skill under engineering with deterministic Ralph-loop orchestrator scripts (`issue_loop.py`, `github_dag.py`, `ticket_worker.py`) for draining GitHub issue dependency DAGs across isolated git worktrees and fresh CLI sessions. The catalog has 15 skills and 1 plugin.

## 5.0.0

Remove `project-statement`, `mlflow-analyzer`, `crawlee-build`, `web-scraping-pipeline-design`, and `web-scraping-simple`. Trim seven unused references from `web-scraping-references` and update cross-skill pointers. Move `plain-talk` from a skill to an always-on multi-harness plugin under `plugins/plain-talk/` (Antigravity, Claude Code, Codex, Cursor CLI, Grok Build, Pi) with root marketplace manifests and `scripts/link-plugins.sh`. The catalog has 14 skills and 1 plugin.

## 4.1.0

Add model-invoked step-by-step skill under productivity for walking through open decisions and recommendations one item at a time. The catalog has 20 skills.

## 4.0.0

Remove write-digica-readme. Allow model invocation for hook-setup,
mlflow-analyzer, and web-scraping-ops. Derive Codex `agents/openai.yaml` from
`SKILL.md` via `scripts/check-repo.py --sync-codex`. The catalog has 19 skills.

## 3.2.0

Add skill-create and skill-refine under productivity for creating, linting,
and baseline-testing agent skills. The catalog has 20 skills.

## 3.1.0

Add to-contract-tickets for turning plans and specs into contract-backed
tracker tickets. Add local pre-commit validation with an isolated
`skills-ref` installation. The catalog has 18 skills.

## 3.0.0

Replace generate-flashcards and anki-export with anki-flashcards. Card generation and `.apkg` export now live in that one skill. The catalog has 17 skills.

## 2.0.1

Drop the Version column from the four README catalog tables. Skill metadata versions and skill changelogs stay.

## 2.0.0

Move each skill from the repository root to `skills/<group>/<skill>/`. The groups are scraping, engineering, learning, and productivity. Skill names and skill text stay the same.
