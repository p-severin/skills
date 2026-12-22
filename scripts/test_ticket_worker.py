"""Check that issue-loop pushes never drop someone else's commits."""

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/engineering/issue-loop/scripts"))

from github_dag import run_cmd  # noqa: E402
from ticket_worker import _ff_from_origin, push_branch  # noqa: E402


def git(cwd: Path, *args: str) -> str:
    identity = ["-c", "user.name=test", "-c", "user.email=test@example.com"]
    return run_cmd(["git", *identity, *args], cwd=cwd).stdout


def commit(repo: Path, name: str) -> None:
    (repo / name).write_text(name)
    git(repo, "add", name)
    git(repo, "commit", "-qm", name)


class PushBranchTest(unittest.TestCase):
    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.origin = self.root / "origin.git"
        self.repo = self.root / "repo"
        self.ticket = self.root / "ticket"
        git(self.root, "init", "-q", "--bare", "-b", "main", str(self.origin))
        git(self.root, "clone", "-q", str(self.origin), str(self.repo))
        git(self.repo, "checkout", "-q", "-B", "main")
        commit(self.repo, "base")
        git(self.repo, "push", "-q", "origin", "main")
        git(self.repo, "worktree", "add", "-q", "-b", "ticket", str(self.ticket))
        commit(self.ticket, "agent-1")
        # The first push has no remote branch to compare with.
        self.assertEqual(push_branch(self.ticket, "ticket").returncode, 0)

    def push_from_colleague(self) -> None:
        colleague = self.root / "colleague"
        git(self.root, "clone", "-q", "-b", "ticket", str(self.origin), str(colleague))
        commit(colleague, "colleague")
        git(colleague, "push", "-q")

    def rebase_ticket(self) -> None:
        commit(self.repo, "main-2")
        git(self.repo, "push", "-q", "origin", "main")
        git(self.ticket, "rebase", "-q", "origin/main")

    def resume_and_push(self) -> int:
        _ff_from_origin(self.ticket, "ticket")
        return push_branch(self.ticket, "ticket").returncode

    def remote_commits(self) -> list[str]:
        return git(self.origin, "log", "--format=%s", "ticket").split()

    def test_rejects_push_over_diverged_remote(self) -> None:
        self.push_from_colleague()
        commit(self.ticket, "agent-2")
        self.assertNotEqual(self.resume_and_push(), 0)
        self.assertEqual(self.remote_commits(), ["colleague", "agent-1", "base"])

    def test_rejects_rebased_push_over_diverged_remote(self) -> None:
        self.push_from_colleague()
        self.rebase_ticket()
        self.assertNotEqual(self.resume_and_push(), 0)
        self.assertIn("colleague", self.remote_commits())

    def test_pushes_own_rebase_after_resume(self) -> None:
        self.rebase_ticket()
        self.assertEqual(self.resume_and_push(), 0)
        self.assertEqual(self.remote_commits(), ["agent-1", "main-2", "base"])

    def test_keeps_colleague_commit_after_fast_forward(self) -> None:
        self.push_from_colleague()
        _ff_from_origin(self.ticket, "ticket")
        commit(self.ticket, "agent-2")
        self.assertEqual(push_branch(self.ticket, "ticket").returncode, 0)
        self.assertIn("colleague", self.remote_commits())


if __name__ == "__main__":
    unittest.main()
