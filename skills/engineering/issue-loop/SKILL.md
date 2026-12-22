---
name: issue-loop
description: "Use when draining a dependency graph of GitHub issues into verified, merged PRs across isolated worktrees and fresh CLI agent sessions."
disable-model-invocation: true
metadata:
  version: "1.0.4"
---

# Issue Loop

## Goal

Drain a dependency graph of `ready-for-agent` GitHub issues into verified, squash-merged PRs using a deterministic Ralph-loop orchestrator that isolates each ticket in a fresh `git worktree` and CLI session, enforces repo checks plus two-axis cold review, and resumes cleanly from parked checkpoints.

## Workflow

Follow these steps in order. Do not skip the dry-run plan gate.

### 1. Plan and validate the DAG (read-only)

Run the deterministic planner from the target repository root before mutating any branch or issue:

```bash
python3 scripts/issue_loop.py --plan [--parent <N> | --issues <N,M,...>]
```

- `--plan` reads open GitHub issues, resolves native `dependencies/blocked_by` edges (falling back to a `Blocked by` body section), filters by `--ready-label` (default `ready-for-agent`), excludes map/human/blocked labels (`wayfinder:map`, `ready-for-human`, `needs-info`, `needs-human`, `wontfix`), and emits the wave schedule.
- Exit code `2` indicates a dependency cycle. Fix the blocking edges on GitHub and re-run `--plan` until it exits `0`.
- **Done when**: `--plan` exits `0`, zero cycles exist, and Wave 1 lists the exact frontier issues to execute.

### 2. Confirm run parameters

Lock these defaults with the user (or accept explicit overrides) before launching `--run`:

- **Scope**: all `ready-for-agent` issues, `--parent <map-issue>`, or `--issues <csv>`.
- **Runner and models**: `--runner pi` (default; also supports `claude`, `codex`, `opencode`), optional `--model <provider/id>` for implementation, and optional `--reviewer-model <provider/id>` for cross-model cold review.
- **Concurrency and caps**: `--max-parallel 3`, `--max-rework 2`, `--max-rebase 2`.
- **Verification command**: auto-detected (`just test`, `make test`, `pytest`, `npm test`) or explicit `--verify-cmd "<cmd>"`.
- **Herdr visibility**: `--herdr auto` (default; opens one non-focused observer tab per active ticket when `HERDR_ENV=1`, streams `live.log`, updates sidebar badges, closes merged tabs, and keeps parked tabs open with a notification). Pass `--herdr off` to disable or `--herdr on` to force.
- **Merge mode**: auto squash-merge on green gates by default; pass `--no-merge` to stop after Wave 1 with open green PRs.
- **Done when**: the exact `issue_loop.py` command line is fixed and every override is explicit.

### 3. Execute the deterministic Ralph-loop

Run the orchestrator from the target repository root:

```bash
python3 scripts/issue_loop.py --run \
  [--parent <N> | --issues <N,M,...>] \
  [--runner pi] [--model <id>] [--reviewer-model <id>] \
  [--max-parallel 3] [--verify-cmd "<cmd>"] [--no-merge]
```

Each ticket advances through one deterministic state machine (read `references/state-machine.md` when debugging transitions, rebase rules, or checkpoints):

1. `PREPARE_WORKTREE`: creates an isolated `git worktree` under `<git-common-dir>/issue-loop/worktrees/issue-<N>` on branch `issue-<N>-<slug>` off `origin/<default-branch>`.
2. `IMPLEMENT`: spawns one fresh CLI session that loads repo rules (`AGENTS.md`, `CLAUDE.md`, `GLOSSARY.md`, `STRATEGY.md`, project `verify-*` skills), enforces the minimalism and file-organization contract, and commits on the ticket branch.
3. `LOCAL_CHECKS`: runs the deterministic verification command (`--verify-cmd` or detected repo check) before review.
4. `COLD_REVIEW`: runs two independent read-only fresh sessions in parallel—**Standards** (repo standards + 12 Fowler smells + minimalism/duplication/layout) and **Spec** (ticket requirements and scope-creep check). Reviewers never wrote the code and return strict JSON verdicts (`PASS` | `REWORK` | `NEEDS_HUMAN`) plus `lint_candidates`.
5. `REWORK`: on check, review, or CI failure, spawns a fresh fixer session with only the exact findings (capped at `--max-rework`, default `2`).
6. `PUSH_AND_PR` -> `WAIT_CI`: pushes with `--force-with-lease --force-if-includes` (parks the ticket as `FAILED` if the remote branch has commits the local branch never contained), opens/updates a PR containing `Closes #<N>`, and waits for GitHub checks on that exact head SHA.
7. `REBASE_CHECK` -> `MERGE` -> `CLEANUP` (serialized via `merge_lock`): fetches `origin/<default-branch>`, rebases and retests only when trunk touched overlapping files or introduced a conflict (capped at `--max-rebase`, default `2`), confirms that the PR targets `<default-branch>`, squash-merges with `--match-head-commit`, verifies the PR reads `MERGED`, closes the issue, and removes the worktree. If the issue stays open after three attempts, the ticket is parked as `FAILED`; close the issue by hand, because a retry would implement it again.

- **Done when**: the orchestrator drains every unblocked wave, prints the `## Issue Loop Report` table, and exits `0` (all drained) or `1` (at least one ticket parked while independent tracks completed).

### 4. Resume parked checkpoints

When a ticket hits `NEEDS_HUMAN` or exhausts its rework/rebase cap, the orchestrator posts a structured handoff comment on the GitHub issue, adds `needs-human`, removes `ready-for-agent`, saves the checkpoint in `<git-common-dir>/issue-loop/state.json`, and continues all independent tracks.

To inspect or resume after the human answers or pushes a fix:

```bash
python3 scripts/issue_loop.py --status
python3 scripts/issue_loop.py --resume [--retry <N>]
```

- Removing `needs-human` and re-adding `ready-for-agent` on GitHub automatically unparks the ticket on the next `--resume`.
- Resuming reuses the existing branch/worktree/PR and feeds new human comments since `parked_at` straight into a fresh `REWORK` session instead of restarting from scratch.
- **Done when**: every parked ticket is either resolved and merged or explicitly deferred by the human.

### 5. Verify outcome and harvest deterministic lint rules

Verify the completed run against `## Goal`:

1. Confirm every `MERGED` row in `## Issue Loop Report` has a merged PR URL and closed issue state on GitHub.
2. Check `--status` for any remaining `FAILED` or `NEEDS_HUMAN` checkpoints and surface their GitHub issue links and exact resume commands to the user.
3. Review the `## Lint-Rule Candidates` section at the bottom of the report. Convert recurring mechanical findings into permanent deterministic checks in the target repository (lint rules, type checks, or a control loop) so future runs catch them before review.
- **Done when**: the user receives the final status table, links to any parked issues with resume instructions, and the prioritized list of lint-rule candidates.

## Gotchas

- **Separate before serializing shared state**: parallel workers never share a checkout; each runs in its own worktree under `.git/issue-loop/worktrees/`, and `merge_lock` serializes only the final `REBASE_CHECK -> MERGE` critical section so trunk never races.
- **`--no-merge` stops after Wave 1**: Wave 2 issues stay blocked on GitHub until Wave 1 PRs merge and close their issues; re-run `--resume` after human merges to advance to Wave 2.
- **Zero-check repositories**: if a repo has no GitHub Actions workflows, `WAIT_CI` treats zero checks after a 25-second grace period as green unless `--require-ci` is passed.
- **State lives inside `.git/issue-loop/`**: keeping `state.json`, logs, and worktrees inside `<git-common-dir>` prevents dirty working trees and accidental commits across all worktrees.
- **Read-only reviewers in `pi` and `codex`**: `pi` enforces read-only review via `--exclude-tools edit,write` and `codex` via `-s read-only`; `claude` and `opencode` rely on the prompt guard, so prefer `pi` or `codex` for strict cold review.
- **Herdr observer is best-effort**: Python still owns process execution (`Popen`), exit codes, and clean JSON stdout parsing. If Herdr restarts or a tab is closed manually, the worker continues unaffected; unhandled worker exceptions are caught per ticket so independent tracks finish.

## References

- Read `references/state-machine.md` when inspecting state transitions, the smart rebase rule, checkpoint/resume JSON fields, CLI runner adapter flags, or Herdr observer behavior.
- Read `references/prompts.md` when tuning implementer minimalism rules, two-axis cold review JSON verdict schemas, or the GitHub human-handoff comment format.
- Execute `scripts/issue_loop.py` as the CLI entry point for `--plan`, `--run`, `--resume`, and `--status` (it imports `scripts/github_dag.py` for GitHub DAG/PR operations, `scripts/ticket_worker.py` for the single-ticket state machine, `scripts/agent_runner.py` for CLI adapters and prompts, and `scripts/herdr_ui.py` for optional Herdr tabs and notifications).
