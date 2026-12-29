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


def run_hook(script: str, stdin: str, state_dir: str = "", env: dict[str, str] | None = None) -> dict:
    result = subprocess.run(
        [sys.executable, "-B", str(SCRIPTS / script)],
        input=stdin,
        capture_output=True,
        text=True,
        check=True,
        env={"PLAIN_TALK_STATE_DIR": state_dir, **(env or {})},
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

    def test_skips_subagent_transcripts(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            transcript = Path(folder) / "transcript.jsonl"
            transcript.write_text(
                json.dumps({"step_index": 0, "type": "SYSTEM_MESSAGE", "source": "SYSTEM", "content": "research"})
                + "\n",
                encoding="utf-8",
            )
            payload = {"invocationNum": 0, "transcriptPath": str(transcript), "lastUserInput": ""}
            self.assertEqual(run_hook("agy_reminder.py", json.dumps(payload)), {})

    def test_reminds_user_conversation_even_after_system_message(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            transcript = Path(folder) / "transcript.jsonl"
            entries = [
                {"step_index": 0, "type": "USER_INPUT", "source": "USER_EXPLICIT", "content": "start"},
                {"step_index": 1, "type": "SYSTEM_MESSAGE", "source": "SYSTEM", "content": "subagent done"},
            ]
            transcript.write_text("".join(json.dumps(e) + "\n" for e in entries), encoding="utf-8")
            payload = {"invocationNum": 0, "transcriptPath": str(transcript), "lastUserInput": ""}
            self.assertEqual(run_hook("agy_reminder.py", json.dumps(payload)), self.expected)

    def test_skips_when_last_user_input_is_empty_without_transcript(self) -> None:
        self.assertEqual(run_hook("agy_reminder.py", '{"invocationNum": 0, "lastUserInput": ""}'), {})

    def test_toggles_per_conversation_and_overrides_static_rules_when_off(self) -> None:
        with tempfile.TemporaryDirectory() as state:

            def send(prompt: str) -> dict:
                payload = {"invocationNum": 0, "conversationId": "c1", "lastUserInput": prompt}
                return run_hook("agy_reminder.py", json.dumps(payload), state)

            self.assertEqual(send("hello"), self.expected)
            off_reply = send("/plain-talk off")["injectSteps"][0]["systemMessage"]["systemMessage"]
            self.assertIn("plain-talk mode is now off", off_reply)
            after_off = send("hello")["injectSteps"][0]["systemMessage"]["systemMessage"]
            self.assertIn("OFF for this session", after_off)
            on_reply = send("/plain-talk on")["injectSteps"][0]["systemMessage"]["systemMessage"]
            self.assertIn("plain-talk mode is now on", on_reply)
            self.assertEqual(send("hello"), self.expected)

    def test_skips_when_env_marks_subagent_or_opt_out(self) -> None:
        child_env = {"ANTIGRAVITY_CONVERSATION_ID": "child", "ANTIGRAVITY_ROOT_CONVERSATION_ID": "root"}
        self.assertEqual(run_hook("agy_reminder.py", '{"invocationNum": 0}', env=child_env), {})
        ci_msg = run_hook("agy_reminder.py", '{"invocationNum": 0}', env={"CI": "true"})["injectSteps"][0]["systemMessage"]["systemMessage"]
        self.assertIn("OFF for this session", ci_msg)
        opt_out = run_hook("agy_reminder.py", '{"invocationNum": 0}', env={"PLAIN_TALK": "off"})["injectSteps"][0]["systemMessage"]["systemMessage"]
        self.assertIn("OFF for this session", opt_out)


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



LONG = " ".join(f"word{n}" for n in range(181))
EXACT_LIMIT = " ".join(f"word{n}" for n in range(180))
VERTICAL_LIST = "Removed items:\n\n" + "\n".join(f"- Item{n}" for n in range(30))


class LengthCheckTest(unittest.TestCase):
    def check(self, text: str, state: str = "", **fields: object) -> str:
        stdin = json.dumps({"last_assistant_message": text, **fields})
        return run_hook("length_check.py", stdin, state).get("decision", "")

    def test_returns_an_overlong_answer(self) -> None:
        self.assertEqual(self.check(LONG), "block")

    def test_accepts_max_words_and_clean_vertical_lists(self) -> None:
        self.assertEqual(self.check(EXACT_LIMIT), "")
        self.assertEqual(self.check(VERTICAL_LIST), "")

    def test_asks_only_once(self) -> None:
        self.assertEqual(self.check(LONG, stop_hook_active=True), "")

    def test_ignores_code_and_tables(self) -> None:
        self.assertEqual(self.check("Done.\n\n```text\n" + LONG + "\n```\n\n" + "| a | b |\n" * 100), "")

    def test_ignores_bare_list_markers_in_word_count(self) -> None:
        bullets = "\n".join(f"- word{n}" for n in range(180))
        self.assertEqual(self.check(bullets), "")
        self.assertEqual(self.check(bullets + "\n- extra"), "block")

    def test_blocks_hard_wraps_and_missing_blank_lines_around_lists(self) -> None:
        self.assertEqual(self.check("First line of paragraph\nsecond line of paragraph."), "block")
        self.assertEqual(self.check("- Bullet first line\ncontinuation line."), "block")
        self.assertEqual(self.check("Updated files:\n- `a.py`\n- `b.py`"), "block")
        self.assertEqual(self.check("- `a.py`\n- `b.py`\nClosing line without blank."), "block")

    def test_accepts_clean_paragraphs_nested_lists_and_fenced_blocks(self) -> None:
        clean = (
            "Updated 2 files.\n\n"
            "- Parent item\n"
            "  - Child item\n\n"
            "```text\n"
            "wrapped line 1\n"
            "wrapped line 2 with `a`, `b`, `c`\n"
            "```\n\n"
            "Closing sentence."
        )
        self.assertEqual(self.check(clean), "")

    def test_blocks_inline_lists_of_three_or_more_symbols_or_links(self) -> None:
        self.assertEqual(self.check("Removed `A`, `B` and `C`."), "block")
        self.assertEqual(self.check("Usunięto `A`, `B`, `C`."), "block")
        links = "Updated [`a.md`](file:///a), [`b.md`](file:///b) i [`c.md`](file:///c)."
        self.assertEqual(self.check(links), "block")

    def test_accepts_two_inline_symbols_or_three_non_list_symbols(self) -> None:
        self.assertEqual(self.check("Updated `a.py` and `b.py`."), "")
        self.assertEqual(self.check("In `length_check.py`, `count_words()` returns `0`."), "")

    def test_respects_the_session_toggle(self) -> None:
        with tempfile.TemporaryDirectory() as state:
            run_hook("prompt_reminder.py", '{"session_id": "s1", "prompt": "/plain-talk off"}', state)
            self.assertEqual(self.check(LONG, state, session_id="s1"), "")

    def test_leaves_codex_exec_answers_whole(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            for source, expected in (("exec", ""), ("cli", "block")):
                path = Path(folder) / source
                path.write_text(json.dumps({"payload": {"source": source}}) + "\n", encoding="utf-8")
                self.assertEqual(self.check(LONG, turn_id="t1", transcript_path=str(path)), expected)
            self.assertEqual(self.check(LONG, turn_id="t1", transcript_path=None), "")

    def test_leaves_claude_print_answers_whole(self) -> None:
        env = {"CLAUDE_CODE_ENTRYPOINT": "sdk-cli"}
        self.assertEqual(run_hook("length_check.py", json.dumps({"last_assistant_message": LONG}), env=env), {})


class AntigravityLengthCheckTest(unittest.TestCase):
    def check_transcript(
        self,
        entries: list[dict],
        full_entries: list[dict] | None = None,
        state: str = "",
        **fields: object,
    ) -> dict:
        with tempfile.TemporaryDirectory() as folder:
            transcript = Path(folder) / "transcript.jsonl"
            transcript.write_text(
                "".join(json.dumps(item) + "\n" for item in entries),
                encoding="utf-8",
            )
            if full_entries is not None:
                (Path(folder) / "transcript_full.jsonl").write_text(
                    "".join(json.dumps(item) + "\n" for item in full_entries),
                    encoding="utf-8",
                )
            payload = {
                "conversationId": "c1",
                "transcriptPath": str(transcript),
                "terminationReason": "NO_TOOL_CALL",
                "continuationActive": False,
                **fields,
            }
            return run_hook("length_check.py", json.dumps(payload), state)

    def test_continues_once_on_overlong_answer(self) -> None:
        entries = [
            {"step_index": 0, "type": "USER_INPUT", "source": "USER_EXPLICIT", "content": "explain"},
            {"step_index": 1, "type": "PLANNER_RESPONSE", "source": "MODEL", "content": LONG},
        ]
        result = self.check_transcript(entries)
        self.assertEqual(result.get("decision"), "continue")
        self.assertIn("181 prose words", result.get("reason", ""))
        self.assertEqual(self.check_transcript(entries, continuationActive=True), {})

    def test_accepts_short_answers_and_code_blocks(self) -> None:
        short = [
            {"step_index": 0, "type": "USER_INPUT", "source": "USER_EXPLICIT", "content": "hi"},
            {"step_index": 1, "type": "PLANNER_RESPONSE", "source": "MODEL", "content": "Done.\n```text\n" + LONG + "\n```"},
        ]
        self.assertEqual(self.check_transcript(short), {})

    def test_skips_non_normal_terminations_and_errors(self) -> None:
        entries = [
            {"step_index": 0, "type": "USER_INPUT", "source": "USER_EXPLICIT", "content": "explain"},
            {"step_index": 1, "type": "PLANNER_RESPONSE", "source": "MODEL", "content": LONG},
        ]
        self.assertEqual(self.check_transcript(entries, terminationReason="USER_CANCELED"), {})
        self.assertEqual(self.check_transcript(entries, error="tool failed"), {})

    def test_leaves_subagent_transcripts_whole(self) -> None:
        entries = [
            {"step_index": 0, "type": "SYSTEM_MESSAGE", "source": "SYSTEM", "content": "research task"},
            {"step_index": 1, "type": "PLANNER_RESPONSE", "source": "MODEL", "content": LONG},
        ]
        self.assertEqual(self.check_transcript(entries), {})

    def test_reads_full_transcript_when_content_is_truncated(self) -> None:
        compact = [
            {"step_index": 0, "type": "USER_INPUT", "source": "USER_EXPLICIT", "content": "explain"},
            {
                "step_index": 1,
                "type": "PLANNER_RESPONSE",
                "source": "MODEL",
                "content": "Line 0\n<truncated>",
                "truncated_fields": ["content"],
            },
        ]
        full = [
            {"step_index": 0, "type": "USER_INPUT", "source": "USER_EXPLICIT", "content": "explain"},
            {"step_index": 1, "type": "PLANNER_RESPONSE", "source": "MODEL", "content": LONG},
        ]
        self.assertEqual(self.check_transcript(compact, full_entries=full).get("decision"), "continue")

    def test_ignores_previous_turn_when_current_turn_has_no_text(self) -> None:
        entries = [
            {"step_index": 0, "type": "USER_INPUT", "source": "USER_EXPLICIT", "content": "turn 1"},
            {"step_index": 1, "type": "PLANNER_RESPONSE", "source": "MODEL", "content": LONG},
            {"step_index": 2, "type": "USER_INPUT", "source": "USER_EXPLICIT", "content": "turn 2"},
        ]
        self.assertEqual(self.check_transcript(entries), {})

    def test_fails_open_when_transcript_is_missing(self) -> None:
        payload = {
            "conversationId": "c1",
            "transcriptPath": "/nonexistent/transcript.jsonl",
            "terminationReason": "NO_TOOL_CALL",
        }
        self.assertEqual(run_hook("length_check.py", json.dumps(payload)), {})

    def test_respects_conversation_toggle_and_env_opt_out(self) -> None:
        entries = [
            {"step_index": 0, "type": "USER_INPUT", "source": "USER_EXPLICIT", "content": "explain"},
            {"step_index": 1, "type": "PLANNER_RESPONSE", "source": "MODEL", "content": LONG},
        ]
        with tempfile.TemporaryDirectory() as state:
            run_hook(
                "agy_reminder.py",
                json.dumps({"invocationNum": 0, "conversationId": "c1", "lastUserInput": "/plain-talk off"}),
                state,
            )
            self.assertEqual(self.check_transcript(entries, state=state), {})
        with tempfile.TemporaryDirectory() as folder:
            transcript = Path(folder) / "transcript.jsonl"
            transcript.write_text("".join(json.dumps(e) + "\n" for e in entries), encoding="utf-8")
            payload = json.dumps(
                {
                    "conversationId": "c1",
                    "transcriptPath": str(transcript),
                    "terminationReason": "NO_TOOL_CALL",
                    "continuationActive": False,
                }
            )
            self.assertEqual(run_hook("length_check.py", payload, env={"CI": "true"}), {})
            self.assertEqual(run_hook("length_check.py", payload, env={"PLAIN_TALK": "off"}), {})
            child_env = {"ANTIGRAVITY_CONVERSATION_ID": "child", "ANTIGRAVITY_ROOT_CONVERSATION_ID": "root"}
            self.assertEqual(run_hook("length_check.py", payload, env=child_env), {})


class PiExtensionTest(unittest.TestCase):
    def test_pi_extension_modes_toggle_and_length_check(self) -> None:
        pi_entry = Path(__file__).resolve().parents[1] / "plugins/plain-talk/pi/index.ts"
        script = f"""
import assert from "node:assert/strict";
import plainTalk from {json.dumps(pi_entry.as_uri())};

const handlers = {{}};
const commands = {{}};
plainTalk({{
  on: (event, fn) => {{ handlers[event] = fn; }},
  registerCommand: (name, spec) => {{ commands[name] = spec; }},
}});

const tuiEvent = {{ systemPromptOptions: {{ sections: {{}} }}, messageType: "user" }};
const tuiRes = handlers.before_agent_start(tuiEvent, {{ mode: "tui" }});
assert.ok(tuiEvent.systemPromptOptions.sections.plain_talk);
assert.ok(tuiRes?.message?.content);

const customEvent = {{ systemPromptOptions: {{ sections: {{}} }}, messageType: "custom" }};
const customRes = handlers.before_agent_start(customEvent, {{ mode: "tui" }});
assert.ok(customEvent.systemPromptOptions.sections.plain_talk);
assert.equal(customRes?.message, undefined);

for (const mode of ["rpc", "print", "json"]) {{
  const ev = {{ systemPromptOptions: {{ sections: {{}} }}, messageType: "user" }};
  const res = handlers.before_agent_start(ev, {{ mode }});
  assert.equal(ev.systemPromptOptions.sections.plain_talk, undefined);
  assert.equal(res, undefined);
}}

const longText = Array.from({{ length: 181 }}, (_, i) => `word${{i}}`).join(" ");
const makeCtx = (mode) => ({{
  mode,
  sessionManager: {{
    getBranch: () => [{{ type: "message", message: {{ role: "assistant", stopReason: "stop", content: longText }} }}],
  }},
}});

const settleRpc = await handlers.agent_before_settle({{ entries: [] }}, makeCtx("rpc"));
assert.equal(settleRpc, undefined);

const settleFirst = await handlers.agent_before_settle({{ entries: [] }}, makeCtx("tui"));
assert.equal(settleFirst?.continue, true);
const settleSecond = await handlers.agent_before_settle({{ entries: [] }}, makeCtx("tui"));
assert.equal(settleSecond, undefined);
handlers.agent_settled();

commands["plain-talk"].handler("off", {{}});
const offEvent = {{ systemPromptOptions: {{ sections: {{}} }}, messageType: "user" }};
assert.equal(handlers.before_agent_start(offEvent, {{ mode: "tui" }}), undefined);
assert.equal(await handlers.agent_before_settle({{ entries: [] }}, makeCtx("tui")), undefined);

commands["plain-talk"].handler("toggle", {{}});
const onEvent = {{ systemPromptOptions: {{ sections: {{}} }}, messageType: "user" }};
assert.ok(handlers.before_agent_start(onEvent, {{ mode: "tui" }})?.message?.content);
"""
        env = {k: v for k, v in os.environ.items() if k not in ("CI", "PLAIN_TALK")}
        env["PATH"] = f"{Path(sys.executable).parent}{os.pathsep}{env.get('PATH', '')}"
        result = subprocess.run(
            ["node", "--input-type=module", "-e", script],
            capture_output=True,
            text=True,
            env=env,
        )
        self.assertEqual(result.returncode, 0, msg=result.stderr)


if __name__ == "__main__":
    unittest.main()
