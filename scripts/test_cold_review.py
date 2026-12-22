"""Check that only a reviewer that finished can approve a ticket."""

import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/engineering/issue-loop/scripts"))

from github_dag import IssueNode  # noqa: E402
from ticket_worker import WorkerConfig, run_cold_review  # noqa: E402

# Stands in for the `claude` CLI. Only the Spec reviewer gets the extra step.
REVIEWER = """#!/bin/sh
prompt=$(cat)
printf '```json\\n{{"verdict": "{verdict}"}}\\n```\\n'
case "$prompt" in *"Axis: SPEC"*) {spec_step} ;; esac
"""


class ColdReviewTest(unittest.TestCase):
    def review(self, spec_step: str, verdict: str = "PASS", timeout_s: int = 30) -> tuple[str, list[str]]:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            cli = root / "claude"
            cli.write_text(REVIEWER.format(verdict=verdict, spec_step=spec_step))
            cli.chmod(0o755)
            cfg = WorkerConfig(
                repo="o/r", repo_root=root, default_branch="main", runner="claude",
                model=None, reviewer_model=None, thinking=None, reviewer_thinking=None,
                verify_cmd=None, max_rework=2, max_rebase=2, no_merge=False,
                ready_label="ready", human_label="human", state_dir=root / "state",
                run_id="run", agent_timeout_s=timeout_s,
            )
            issue = IssueNode(1, "Title", "Body", "OPEN", (), "url", "", ())
            path = f"{root}{os.pathsep}{os.environ['PATH']}"
            with patch.dict(os.environ, {"PATH": path}):
                result = run_cold_review(cfg, root, issue, {"docs": [], "verify_skills": []}, 1)
        return result[0], [finding["rule"] for finding in result[1]]

    def test_accepts_pass_from_finished_reviewers(self) -> None:
        self.assertEqual(self.review("exit 0"), ("PASS", []))

    def test_rejects_pass_from_timed_out_reviewer(self) -> None:
        self.assertEqual(self.review("sleep 60", timeout_s=2), ("REWORK", ["review-incomplete"]))

    def test_rejects_pass_from_failed_reviewer(self) -> None:
        self.assertEqual(self.review("exit 1"), ("REWORK", ["review-incomplete"]))

    def test_keeps_escalation_from_failed_reviewer(self) -> None:
        self.assertEqual(self.review("exit 1", verdict="NEEDS_HUMAN")[0], "NEEDS_HUMAN")


if __name__ == "__main__":
    unittest.main()
