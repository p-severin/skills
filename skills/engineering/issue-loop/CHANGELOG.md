# Changelog

## 1.0.4

Retry closing the issue after a merge. If it stays open, park the ticket
instead of reporting `MERGED` and implementing the issue again.

## 1.0.3

Check the PR's base branch before merging, not only after. A PR that
targets another branch parks the ticket and stays open.

## 1.0.2

Reject a `PASS` from a reviewer that timed out or exited with an error.
The review runs again, within the `--max-rework` limit.

## 1.0.1

Stop a resumed ticket from overwriting commits that someone else pushed to
its branch. The push now fails and parks the ticket. Requires Git 2.30.

## 1.0.0

Initial release of `issue-loop`: deterministic Ralph-loop orchestrator (`scripts/issue_loop.py`, `scripts/github_dag.py`, `scripts/ticket_worker.py`, `scripts/agent_runner.py`, `scripts/herdr_ui.py`) for draining a GitHub issue dependency DAG across isolated git worktrees and fresh CLI sessions with two-axis cold review, smart rebase checks, checkpoint resume, optional Herdr live observer tabs/notifications, and lint-rule candidate reporting.
