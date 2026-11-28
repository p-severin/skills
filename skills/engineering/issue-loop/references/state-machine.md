# State Machine, Smart Rebase, and Checkpoint Contract

Load this reference when inspecting exact state transitions, debugging a parked checkpoint, or switching CLI runners.

## 1. Orchestrator Loop (`scripts/issue_loop.py`)

```mermaid
stateDiagram-v2
    [*] --> FETCH_GRAPH
    FETCH_GRAPH --> COMPUTE_FRONTIER: Fetch open issues, labels, blockers
    COMPUTE_FRONTIER --> DONE: Frontier empty and no blocked issues
    COMPUTE_FRONTIER --> BLOCKED_STOP: Frontier empty, parked or blocked remain
    COMPUTE_FRONTIER --> DISPATCH_WAVE: Frontier non-empty
    DISPATCH_WAVE --> RUN_WORKERS: Spawn up to max-parallel workers
    RUN_WORKERS --> COLLECT_RESULTS: Wait for wave outcomes
    COLLECT_RESULTS --> FETCH_GRAPH: Merged PRs close issues and unlock next wave
    COLLECT_RESULTS --> PARK_TICKET: FAILED or NEEDS_HUMAN -> comment and swap labels
    PARK_TICKET --> FETCH_GRAPH: Continue independent tracks
    DONE --> [*]
    BLOCKED_STOP --> [*]
```

## 2. Single-Ticket State Machine (`scripts/ticket_worker.py`)

```mermaid
stateDiagram-v2
    [*] --> PREPARE_WORKTREE
    PREPARE_WORKTREE --> IMPLEMENT: Fresh branch off origin/default
    PREPARE_WORKTREE --> REWORK: Resumed parked branch with new human comments
    IMPLEMENT --> LOCAL_CHECKS: Committed changes ahead of base
    LOCAL_CHECKS --> REWORK: Verify command failed (attempts < max_rework)
    LOCAL_CHECKS --> COLD_REVIEW: Verify command green
    COLD_REVIEW --> REWORK: Blocking findings from Standards or Spec
    COLD_REVIEW --> NEEDS_HUMAN: Contract conflict or product decision
    COLD_REVIEW --> PUSH_AND_PR: Both axes PASS
    REWORK --> LOCAL_CHECKS: Fresh fixer session committed
    REWORK --> FAILED: Attempts exhausted
    PUSH_AND_PR --> WAIT_CI: Force-with-lease push + PR with Closes #N
    WAIT_CI --> REWORK: CI failed (attempts < max_rework)
    WAIT_CI --> REBASE_CHECK: CI green
    REBASE_CHECK --> REBASE_AND_RETEST: Trunk touched overlapping files or conflicted
    REBASE_AND_RETEST --> LOCAL_CHECKS: Clean rebase onto origin/default
    REBASE_AND_RETEST --> FAILED: Conflict or rebase cap reached
    REBASE_CHECK --> MERGE: Trunk clean (or READY_PR with --no-merge)
    MERGE --> CLEANUP: Squash merge verified + issue closed
    CLEANUP --> [*]: Remove worktree and local branch
    NEEDS_HUMAN --> [*]: Keep branch/PR for resume
    FAILED --> [*]: Keep branch/PR for resume
```

## 3. Smart Rebase Rule (Serialized Under `merge_lock`)

1. Fetch `origin <default-branch>` and compute `merge-base` against `HEAD`.
2. Skip rebase when `merge-base == origin/<default-branch>`.
3. Compute `trunk_files = git diff --name-only <merge-base>..origin/<default-branch>` and `branch_files = git diff --name-only <merge-base>..HEAD`.
4. Run `git merge-tree --write-tree origin/<default-branch> HEAD` to detect merge conflicts without touching the worktree.
5. Rebase onto `origin/<default-branch>`, re-run `LOCAL_CHECKS -> COLD_REVIEW -> PUSH_AND_PR -> WAIT_CI` only when `trunk_files & branch_files` is non-empty or `merge-tree` exits non-zero.
6. Cap rebases at `--max-rebase` (default `2`) so hot-file contention surfaces to the human instead of looping indefinitely.

## 4. Checkpoint Schema (`<git-common-dir>/issue-loop/state.json`)

Every state transition writes atomically (`state.json.tmp` -> `os.replace`):

```json
{
  "repo": "owner/name",
  "updated_at": "2026-11-28T14:00:00Z",
  "issues": {
    "108": {
      "issue_number": 108,
      "status": "NEEDS_HUMAN",
      "state": "COLD_REVIEW",
      "branch": "issue-108-expose-resolved-paths",
      "head_sha": "abc1234",
      "pr_number": null,
      "pr_url": "",
      "attempts": 1,
      "rebases": 0,
      "summary": "",
      "blocking_reason": "Cold review escalated a human decision.",
      "human_questions": ["Should legacy group names remain in JSON output?"],
      "lint_candidates": [],
      "parked_at": "2026-11-28T13:55:00Z"
    }
  }
}
```

### Resume Semantics

- **Closed on GitHub**: skipped automatically regardless of `state.json`.
- **Parked (`FAILED` or `NEEDS_HUMAN`)**: skipped until the human removes `needs-human` and re-adds `ready-for-agent` (or passes `--retry <N>`).
- **On resume**: `PREPARE_WORKTREE` reattaches the existing branch/worktree, fetches human comments posted after `parked_at` (ignoring the bot's `<!-- issue-loop:parked -->` comment), and enters `REWORK` directly with those comments so completed work is preserved.

## 5. CLI Runner Adapter Matrix

| Runner | Non-interactive invocation | Read-only review guard | Model / thinking flags |
| --- | --- | --- | --- |
| `pi` (default) | `pi -p --no-session @<prompt-file> "..."` | `--exclude-tools edit,write` | `--model <id>`, `--thinking <level>` |
| `claude` | `claude -p --no-session-persistence --dangerously-skip-permissions` (stdin) | Prompt-enforced | `--model <id>`, `--effort <level>` |
| `codex` | `codex exec -s workspace-write -` (stdin) | `-s read-only` | `-m <id>` |
| `opencode` | `opencode run <prompt>` | Prompt-enforced | `--model <id>` |

## 6. Herdr Live Observer (`scripts/herdr_ui.py`)

- **Activation**: `--herdr auto` enables Herdr only when `HERDR_ENV=1` and `herdr` is on `PATH` (never mutates an unrelated session from outside Herdr). `--herdr on` forces activation; `--herdr off` disables it.
- **Observer pattern**: `agent_runner.py` runs each agent with `subprocess.Popen` to keep exact exit codes, timeouts, and clean JSON stdout, while teeing every line to `<git-common-dir>/issue-loop/runs/<run-id>/issue-<N>/live.log`.
- **Per-ticket tab lifecycle**:
  - Open: resolves parent tab label via `herdr tab get "$HERDR_TAB_ID"`, runs `herdr tab create --no-focus --workspace "$HERDR_WORKSPACE_ID" --cwd <worktree> --label "<parent-tab>/#<N> <title>" --env ISSUE_LOOP_PARENT_TAB=<tab-id>`, streams `tail -n +1 -f <live.log>`, and attaches `parent_tab` metadata via `herdr pane report-metadata`.
  - Progress: `herdr pane report-agent --source issue-loop --agent issue-<N> --state working --message <STATE>`.
  - `MERGED`: releases agent badge and closes the tab (`herdr tab close`).
  - `READY_PR`: sets badge to `idle` and keeps the tab open.
  - `FAILED` / `NEEDS_HUMAN`: sets badge to `blocked`, keeps the tab open at the ticket worktree, and fires `herdr notification show --sound request`.
- **Failure isolation**: every `herdr` CLI call uses a 5-second timeout and `check=False`; a Herdr crash or manually closed tab never aborts the ticket or wave.
