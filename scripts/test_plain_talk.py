"""Check that each plain-talk hook emits the shape its harness accepts."""

import json
import os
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

    def test_cleanup_deletes_only_old_markers(self) -> None:
        with tempfile.TemporaryDirectory() as state:
            marker, notes = Path(state, "old-session"), Path(state, "notes.txt")
            marker.write_text("off\n", encoding="utf-8")
            notes.write_text("keep me\n", encoding="utf-8")
            for path in (marker, notes):
                os.utime(path, (0, 0))
            run_hook("prompt_reminder.py", '{"session_id": "s1", "prompt": "/plain-talk off"}', state)
            self.assertEqual({path.name for path in Path(state).iterdir()}, {"s1", "notes.txt"})


if __name__ == "__main__":
    unittest.main()
