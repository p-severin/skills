"""Check that find_uses.py finds uses and the user's words in every history."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "skills/productivity/skill-refine/scripts/find_uses.py"


def write_jsonl(path: Path, items: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(item) + "\n" for item in items) + '{"cut')


def pi(minute: int, role: str, content: object) -> dict:
    stamp = f"2026-01-05T10:{minute:02d}:00.000Z"
    return {
        "id": f"m{minute}",
        "timestamp": stamp,
        "message": {"role": role, "content": content},
    }


class FindUsesTest(unittest.TestCase):
    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)

    def run_script(self, *args: str) -> str:
        command = [sys.executable, str(SCRIPT), "draw", "--home", str(self.home), *args]
        return subprocess.run(
            command, check=True, capture_output=True, text=True
        ).stdout

    def test_no_history(self) -> None:
        self.assertIn("Showing 0 of 0", self.run_script())

    def test_pi_command_agent_read_and_fork(self) -> None:
        read = {
            "type": "toolCall",
            "name": "read",
            "arguments": {"path": "/s/draw/SKILL.md"},
        }
        items = [
            pi(1, "user", "before the use"),
            pi(2, "user", '<skill name="draw" location="x">BODY</skill>\n\nDocker'),
            pi(3, "user", "[tool check - not a user request] lint"),
            pi(4, "user", "too much text"),
            pi(5, "user", "now a map"),
            pi(6, "assistant", [read]),
        ]
        sessions = self.home / ".pi/agent/sessions/project"
        write_jsonl(sessions / "a.jsonl", items)
        write_jsonl(sessions / "b-fork.jsonl", items)
        output = self.run_script()
        self.assertIn("used in 1 of 2 sessions", output)
        self.assertIn("- USE by user: Docker\n- too much text", output)
        self.assertIn("- USE by agent: now a map", output)
        for hidden in ("BODY", "before the use", "lint"):
            self.assertNotIn(hidden, output)

    def test_typed_answers_do_not_use_up_replies(self) -> None:
        def ask(minute: int, answer: str) -> dict:
            item = pi(minute, "toolResult", [])
            question = {"question": "Which?", "options": [{"label": "Left"}]}
            item["message"] |= {
                "toolName": "ask_user_question",
                "details": {"questions": [question], "answers": {"Which?": answer}},
            }
            return item

        items = [
            pi(1, "user", "/draw a queue"),
            ask(2, "Left"),
            ask(3, "which of what?"),
            pi(4, "user", "thanks"),
            pi(5, "user", "next task"),
        ]
        write_jsonl(self.home / ".pi/agent/sessions/p/a.jsonl", items)
        output = self.run_script("--replies", "1")
        self.assertIn("- which of what? (answer to: Which?)\n- thanks", output)
        self.assertNotIn("Left", output)
        self.assertNotIn("next task", output)

    def test_claude_and_codex_prompts(self) -> None:
        claude = [
            {"sessionId": "s1", "timestamp": 1000, "display": "/my:draw a queue"},
            {"sessionId": "s1", "timestamp": 2000, "display": "ugly"},
            {"sessionId": "s2", "timestamp": 3000, "display": "open /tmp/draw/x"},
            {"sessionId": "s3", "timestamp": 3000, "display": "/draw-map a queue"},
        ]
        write_jsonl(self.home / ".claude/history.jsonl", claude)
        codex = [
            {"session_id": "c1", "ts": 9, "text": "use $draw here"},
            {"session_id": "c1", "ts": 10, "text": "wrong arrow"},
        ]
        write_jsonl(self.home / ".codex/history.jsonl", codex)
        output = self.run_script()
        self.assertIn("claude: used in 1 of 3 sessions", output)
        self.assertIn("- USE by user: /my:draw a queue\n- ugly", output)
        self.assertIn("- USE by user: use $draw here\n- wrong arrow", output)
        self.assertIn("prompts only", output)
        self.assertNotIn("ugly", self.run_script("--limit", "1"))


if __name__ == "__main__":
    unittest.main()
