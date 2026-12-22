"""Check that issue-loop merges only into the expected branch."""

import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/engineering/issue-loop/scripts"))

from github_dag import squash_merge_pr  # noqa: E402

# Stands in for the `gh` CLI and leaves a file behind when it merges.
GH = """#!/bin/sh
case "$2" in
  merge) touch "$GH_MERGED" ;;
  view)
    [ -n "$GH_BASE" ] || exit 1
    printf '{"state": "MERGED", "mergedAt": "now", "baseRefName": "%s"}' "$GH_BASE" ;;
esac
"""


class SquashMergeTest(unittest.TestCase):
    def merge(self, pr_base: str) -> tuple[bool, bool]:
        with tempfile.TemporaryDirectory() as tmp:
            gh = Path(tmp) / "gh"
            gh.write_text(GH)
            gh.chmod(0o755)
            merged = Path(tmp) / "merged"
            env = {
                "PATH": f"{tmp}{os.pathsep}{os.environ['PATH']}",
                "GH_BASE": pr_base,
                "GH_MERGED": str(merged),
            }
            with patch.dict(os.environ, env):
                ok, _ = squash_merge_pr("o/r", 1, "sha", "main")
            return ok, merged.exists()

    def test_merges_into_expected_base(self) -> None:
        self.assertEqual(self.merge("main"), (True, True))

    def test_does_not_merge_into_other_base(self) -> None:
        self.assertEqual(self.merge("release"), (False, False))

    def test_does_not_merge_when_base_is_unreadable(self) -> None:
        self.assertEqual(self.merge(""), (False, False))


if __name__ == "__main__":
    unittest.main()
