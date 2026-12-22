"""Check that issue-loop reports an issue that stays open after its PR merged."""

import os
import sys
import tempfile
import threading
import unittest
from pathlib import Path
from unittest.mock import DEFAULT, patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/engineering/issue-loop/scripts"))

import ticket_worker  # noqa: E402
from github_dag import IssueNode  # noqa: E402

# Stands in for the `gh` CLI. The first $GH_FAILURES `issue close` calls fail.
GH = """#!/bin/sh
case "$1 $2" in
  "issue close")
    echo close >> "$GH_CALLS"
    if [ "$(wc -l < "$GH_CALLS")" -le "$GH_FAILURES" ]; then echo "HTTP 502" >&2; exit 1; fi ;;
  "api "*) echo '{"number": 7, "state": "open"}' ;;
esac
"""


class IssueCloseTest(unittest.TestCase):
    def merge_ticket(self, failures: int) -> tuple[ticket_worker.TicketOutcome, int]:
        """Run the worker with every step before the merge already successful."""
        with tempfile.TemporaryDirectory() as tmp:
            gh, calls = Path(tmp) / "gh", Path(tmp) / "calls"
            gh.write_text(GH)
            gh.chmod(0o755)
            env = {
                "PATH": f"{tmp}{os.pathsep}{os.environ['PATH']}",
                "GH_CALLS": str(calls),
                "GH_FAILURES": str(failures),
            }
            cfg = ticket_worker.WorkerConfig(
                "o/r", Path(tmp), "main", "claude", None, None, None, None, "", 2, 2,
                False, "ready", "human", Path(tmp), "run",
            )  # fmt: skip
            issue = IssueNode(7, "t", "b", "open", ("ready",), "u", "now", ())
            steps = {
                "prepare_worktree": (Path(tmp) / "gone", "branch", True),
                "git_head_sha": "sha",
                "discover_repo_context": {"detected_cmd": ""},
                "fetch_issue_comments": [],
                "git_has_uncommitted": False,
                "git_commits_ahead": 1,
                "run_local_checks": (True, "ok"),
                "run_cold_review": ("PASS", [], [], []),
                "create_or_update_pr": {"number": 1, "url": "pr-url"},
                "wait_for_ci": ("GREEN", ""),
                "check_trunk_collision": (False, []),
                "squash_merge_pr": (True, "merged"),
            }
            with (
                patch.dict(os.environ, env),
                patch("time.sleep"),
                patch.multiple(ticket_worker, push_branch=DEFAULT, cleanup_worktree=DEFAULT, **{
                    name: (lambda value: lambda *_, **__: value)(value) for name, value in steps.items()
                }) as mocks,
            ):  # fmt: skip
                mocks["push_branch"].return_value.returncode = 0
                outcome = ticket_worker.process_ticket(issue, cfg, None, threading.Lock(), lambda _: None)
            mocks["cleanup_worktree"].assert_called_once()
            return outcome, len(calls.read_text().splitlines())

    def test_closed_issue_is_merged(self) -> None:
        outcome, calls = self.merge_ticket(failures=0)
        self.assertEqual((outcome.status, calls), ("MERGED", 1))

    def test_retries_a_temporary_failure(self) -> None:
        outcome, calls = self.merge_ticket(failures=2)
        self.assertEqual((outcome.status, calls), ("MERGED", 3))

    def test_parks_a_ticket_whose_issue_stays_open(self) -> None:
        outcome, calls = self.merge_ticket(failures=9)
        self.assertEqual((outcome.status, calls), ("FAILED", 3))
        self.assertIn("HTTP 502", outcome.blocking_reason)


if __name__ == "__main__":
    unittest.main()
