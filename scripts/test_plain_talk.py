"""Check that each plain-talk hook emits the shape its harness accepts."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / "plugins/plain-talk/scripts"
REMINDER = (SCRIPTS / "reminder.txt").read_text(encoding="utf-8").strip()


def run_hook(script: str, stdin: str, state_dir: str = "") -> dict:
    result = subprocess.run(
        [sys.executable, "-B", str(SCRIPTS / script)],
        input=stdin,
        capture_output=True,
        text=True,
        check=True,
        env={"PLAIN_TALK_STATE_DIR": state_dir},
    )
    return json.loads(result.stdout)


class AntigravityReminderTest(unittest.TestCase):
    expected = {"injectSteps": [{"systemMessage": {"systemMessage": REMINDER}}]}

    def test_reminds_on_the_first_model_call(self) -> None:
        self.assertEqual(run_hook("agy_reminder.py", '{"invocationNum": 0}'), self.expected)

    def test_reads_an_omitted_number_as_the_first_call(self) -> None:
        self.assertEqual(run_hook("agy_reminder.py", '{"conversationId": "a"}'), self.expected)

    def test_stays_silent_after_tool_results(self) -> None:
        self.assertEqual(run_hook("agy_reminder.py", '{"invocationNum": 3}'), {})

    def test_stays_silent_on_unreadable_input(self) -> None:
        self.assertEqual(run_hook("agy_reminder.py", "not json"), {})


class PromptReminderTest(unittest.TestCase):
    def test_reminds_until_the_session_turns_it_off(self) -> None:
        with tempfile.TemporaryDirectory() as state:

            def send(prompt: str) -> dict:
                stdin = json.dumps({"session_id": "s1", "prompt": prompt})
                return run_hook("prompt_reminder.py", stdin, state)

            context = send("hello")["hookSpecificOutput"]["additionalContext"]
            self.assertEqual(context, REMINDER)
            send("/plain-talk off")
            self.assertEqual(send("hello"), {})


if __name__ == "__main__":
    unittest.main()
