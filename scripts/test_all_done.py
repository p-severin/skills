"""Run the all-done Pi extension against real Git repositories and a fake gh."""

from __future__ import annotations

import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

EXTENSION = Path(__file__).resolve().parents[1] / "extensions/all-done.ts"
FAKE_GH = """#!/bin/sh
if [ -f "$FAKE_PR" ]; then cat "$FAKE_PR"; else echo 'no pull requests found for branch' >&2; exit 1; fi
"""
# Each step is a tool call followed by shell work, or the end of an answer.
DRIVER = """
import { execSync } from "node:child_process";
import allDone from %s;
const handlers = {}, commands = {}, notes = [];
allDone({ on: (name, fn) => { handlers[name] = fn; }, registerCommand: (name, c) => { commands[name] = c; } });
const steps = JSON.parse(process.argv[1]);
const ctx = { cwd: process.env.HOME, mode: "tui", ui: { notify: (text) => notes.push(text) } };
const out = [];
for (const step of steps) {
  if (step.command) {
    await handlers.tool_call({ input: { command: step.command } }, { ...ctx, mode: step.mode ?? "tui" });
    execSync(step.command, { stdio: "pipe" });
  } else if (step.shell) execSync(step.shell, { stdio: "pipe" });
  else if (step.slash) await commands["all-done"].handler(step.slash, ctx);
  else if (step.settled) handlers.agent_settled({ aborted: step.settled === "aborted" });
  else {
    notes.length = 0;
    const result = await handlers.agent_before_settle({ entries: [] }, ctx);
    out.push({ request: result?.continue ? result.entries[0].content : null, notes: notes.join("\\n") });
  }
}
console.log(JSON.stringify(out));
"""
STOP = {"stop": True}


class AllDoneTest(unittest.TestCase):
    def setUp(self) -> None:
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.home = Path(scratch.name).resolve()
        self.pr = self.home / "pr.json"
        fake = self.home / "bin/gh"
        fake.parent.mkdir()
        fake.write_text(FAKE_GH)
        fake.chmod(0o755)
        self.env = {
            "PATH": f"{fake.parent}{os.pathsep}{os.environ['PATH']}",
            "HOME": str(self.home),
            "TMPDIR": "/nonexistent",
            "FAKE_PR": str(self.pr),
            "GIT_CONFIG_NOSYSTEM": "1",
        }
        self.sh(
            "git config --global user.name t; git config --global user.email t@example.org;"
            "git config --global init.defaultBranch main;"
            'git config --global url."$HOME/origin.git".insteadOf https://github.com/o/r;'
            "git init -q --bare origin.git; git clone -q https://github.com/o/r repo 2>/dev/null; cd repo;"
            "git commit -q --allow-empty -m init; git push -q origin main; git remote set-head origin main;"
            "git switch -q -c feat/x; echo mine > user.txt"
        )

    def sh(self, command: str) -> str:
        done = subprocess.run(
            command, shell=True, cwd=self.home, env=self.env, check=True, capture_output=True, text=True
        )
        return done.stdout.strip()

    def run_steps(self, *steps: dict) -> list[dict]:
        driver = DRIVER % json.dumps(EXTENSION.as_uri())
        done = subprocess.run(
            ["node", "--input-type=module", "-e", driver, json.dumps(steps)],
            cwd=self.home, env=self.env, capture_output=True, text=True,
        )
        self.assertEqual(done.returncode, 0, msg=done.stderr)
        return json.loads(done.stdout)

    def set_pr(self, **fields: object) -> None:
        pr = {"number": 7, "state": "OPEN", "url": "https://github.com/o/r/pull/7", "labels": [],
              "statusCheckRollup": [{"conclusion": "SUCCESS"}], "headRefOid": "", **fields}
        self.pr.write_text(json.dumps(pr))

    def test_reading_a_repository_asks_for_nothing(self) -> None:
        self.assertEqual(self.run_steps({"command": "cat ~/repo/user.txt"}, STOP), [{"request": None, "notes": ""}])

    def test_asks_once_and_leaves_the_users_file_out(self) -> None:
        first, second = self.run_steps({"command": "cd ~/repo && echo a > agent.txt"}, STOP, STOP)
        self.assertIn("1 uncommitted: agent.txt", first["request"])
        self.assertNotIn("user.txt", first["request"])
        self.assertIsNone(second["request"])
        self.assertIn("Not finished: ~/repo (feat/x)", second["notes"])

    def test_an_item_the_agent_declined_is_not_asked_again(self) -> None:
        change = {"command": "cd ~/repo && echo a > agent.txt"}
        look = {"command": "ls ~/repo"}
        results = self.run_steps(change, STOP, STOP, {"settled": "done"}, look, STOP)
        self.assertIsNone(results[2]["request"])

    def test_commit_push_and_pull_request(self) -> None:
        commit = {"command": "cd ~/repo && echo a > agent.txt && git add agent.txt && git commit -q -m a"}
        self.assertIn("not pushed; no pull request", self.run_steps(commit, STOP)[0]["request"])
        push = {"command": "cd ~/repo && git commit -q --allow-empty -m b && git push -q origin feat/x"}
        self.set_pr()
        ready = self.run_steps(push, STOP)[0]
        self.assertIsNone(ready["request"])
        self.assertIn("Your decision: ~/repo (feat/x): merge PR #7? https://", ready["notes"])
        again = {"command": "cd ~/repo && git commit -q --allow-empty -m c && git push -q origin feat/x"}
        self.set_pr(statusCheckRollup=[{"conclusion": "FAILURE"}])
        self.assertIn("checks fail on PR #7", self.run_steps(again, STOP)[0]["request"])
        self.set_pr(labels=[{"name": "auto-merge"}], statusCheckRollup=[{"conclusion": ""}])
        waiting = self.run_steps({**again, "command": again["command"].replace("-m c", "-m d")}, STOP)[0]
        self.assertIsNone(waiting["request"])
        self.assertIn("merges itself", waiting["notes"])

    def test_merged_branch_deleted_on_the_server_is_done(self) -> None:
        self.sh("cd repo; git commit -q --allow-empty -m b")
        self.set_pr(state="MERGED", headRefOid=self.sh("git -C repo rev-parse HEAD"))
        amend = {"command": "cd ~/repo && git reset -q --soft HEAD && touch new && rm new"}
        clone = {"command": "git -C ~/repo worktree list"}
        self.assertEqual(self.run_steps(amend, clone, STOP)[0]["notes"], "")
        self.sh("cd repo; git switch -q -c feat/y; git switch -q main")
        result = self.run_steps({"command": "git -C ~/repo worktree add -q ~/wt/x feat/x"}, STOP)[0]
        self.assertIsNone(result["request"])
        self.assertIn("PR #7 is merged", result["notes"])
        more = {"command": "cd ~/wt/x && git commit -q --allow-empty -m more"}
        self.assertIn("new commits after PR #7", self.run_steps(more, STOP)[0]["request"])

    def test_sees_a_worktree_the_agent_creates(self) -> None:
        make = {"command": "git -C ~/repo worktree add -q -b feat/new ~/repo/.wt/new && echo a > ~/repo/.wt/new/a"}
        self.assertIn("~/repo/.wt/new (feat/new)", self.run_steps(make, STOP)[0]["request"])

    def test_commits_on_the_default_branch_wait_for_the_user(self) -> None:
        commit = {"command": "cd ~/repo && git switch -q main && git commit -q --allow-empty -m a"}
        result = self.run_steps(commit, STOP)[0]
        self.assertIsNone(result["request"])
        self.assertIn("Your decision: ~/repo (main): push 1 commits to main?", result["notes"])

    def test_escape_off_and_child_agents_stay_quiet(self) -> None:
        change = {"command": "cd ~/repo && echo a > agent.txt"}
        look = {"command": "ls ~/repo"}
        quiet = {"request": None, "notes": ""}
        self.assertEqual(self.run_steps(change, {"settled": "aborted"}, look, STOP), [quiet])
        self.sh("rm repo/agent.txt")
        self.assertEqual(self.run_steps({**change, "mode": "json"}, STOP), [quiet])
        self.sh("rm repo/agent.txt")
        off = self.run_steps({"slash": "off"}, change, STOP)[0]
        self.assertIsNone(off["request"])


if __name__ == "__main__":
    unittest.main()
