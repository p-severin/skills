# Changelog

## 1.9.0

- Remove hard 80-character line wraps inside paragraphs and bullets so terminals wrap text evenly and keep hanging indents intact.
- Add fast-reading scanning rules: vertical lists (1 item per line, blank lines around them, parallel grammar) for 3 or more items, always highlight code symbols in backticks, bold 1-3 word left anchors on labeled bullets (max 1 per bullet), max 2 sentences per paragraph, and digits over number words.
- Switch `scripts/length_check.py` from raw line counts (15/20 lines) to prose word counts (120/180 words, excluding code blocks, tables and list markers) plus automatic checks for manual hard wraps, missing blank lines around lists, and 3 or more code symbols or links listed inline on one line.

## 1.8.0

- Support per-session `/plain-talk on|off|toggle|status` in Antigravity via `PreInvocation` (`conversationId` markers), overriding the static plugin rules and disabling the `Stop` length check while off.
- Respect `CI` and `PLAIN_TALK=off` environment opt-outs (for scripted `agy -p` and CI runs) plus `ANTIGRAVITY_CONVERSATION_ID != ANTIGRAVITY_ROOT_CONVERSATION_ID` subagent detection across Antigravity hooks and `length_check.py`.
- Run automated Node 22 unit tests for `pi/index.ts` inside `scripts/test_plain_talk.py` and CI.

## 1.7.1

Skip injecting plain-talk reminders in Antigravity subagent transcripts (no `USER_EXPLICIT` prompt) and skip injecting plain-talk rules and reminders in Pi outside interactive `tui` mode (`rpc`, `json`, `print`).

## 1.7.0

Count the lines of a finished answer in Antigravity too via a `Stop` hook in `hooks.json`. Above 20 prose lines (without code blocks and tables), the hook asks the agent once for a shorter version using `transcript.jsonl` (falling back to `transcript_full.jsonl` when truncated) while leaving subagent transcripts whole.

## 1.6.1

Cleaning up old session markers no longer deletes other files when `PLAIN_TALK_STATE_DIR` points to a shared directory.

## 1.6.0

- Open the rules with a table that picks the answer's shape and limit from the kind of question.
- Explain how or why something works by tracing one real example in at most 5 steps. Before, an explanation got 3 bullets and often stayed abstract.
- Put the condition before the action: "If the test fails, revert the change".
- Give the 15-line limit in words too (about 120), and add the reason to rules that lacked one.
- Count the lines of a finished answer in Claude Code, Codex and Pi. Above 20 lines, the plugin asks the agent once for a shorter version. Code blocks and tables do not count, and answers read by scripts or parent agents stay whole.
- Let the user's request for a full list or a longer answer in chat beat the limits. Before, a model could refuse it.

## 1.5.0

- Cap designs, plans, reviews and comparisons at 15 lines. The old limit covered only simple answers, so long topics had none.
- Write for someone who sees the topic for the first time: describe a thing by what it does, and never use made-up labels such as `P0`.
- Remove em dashes from the rules and ask for one recommended next step at the end.
- Repeat the reminder with each message in Pi and Antigravity too. All four harnesses that support it read `scripts/reminder.txt`.

## 1.4.0

Switch `/plain-talk` from a global `~/.config/plain-talk/mode` file to per-session state: every session starts `on`, Pi keeps mode in memory with zero files, and Claude Code/Codex hooks + `statusline.sh` store ephemeral markers under `${TMPDIR:-/tmp}/plain-talk-<uid>/<session_id>`. Rewrite `skills/plain-talk/SKILL.md` as a decision tree covering all 6 harnesses, `(updated by hook)` rationale, and error branches.

## 1.3.2

Add a 80-character line-width rule to the rules and the per-prompt reminder. Shorten `skills/plain-talk/SKILL.md` (add `## Goal`, merge steps) to cut tokens spent on each mode toggle.

## 1.3.1

Fix Codex: add `.codex-plugin/plugin.json` with `hooks`, so Codex loads the `SessionStart` and `UserPromptSubmit` hooks. Codex ignored the root `plugin.json`, so the rules never reached Codex sessions.

## 1.3.0

Add `/plain-talk on|off|toggle|status` slash command (Pi extension command, `UserPromptSubmit` hook interception, and bundled `skills/plain-talk/SKILL.md`), live status-bar indicator in Pi (`ctx.ui.setStatus`), and optional `scripts/statusline.sh` for Claude Code.

## 1.2.0

Add one-line `UserPromptSubmit` reminder hook (`scripts/prompt_reminder.py`), on/off mode toggle (`scripts/plain_talk_mode.py` + `~/.config/plain-talk/mode` respected by hooks and Pi), and `--unlink` teardown support in `scripts/link-plugins.sh`.

## 1.1.0

Tighten default response shape (~5 lines: 1 lead sentence + up to 3 bullets), gate tables/headings to 4+ compared items or explicit detail requests, ban double-telling, require root-cause accuracy over surface symptoms, and prune no-op rules from 89 lines to 44.

## 1.0.0

Package `plain-talk` as an always-on plugin for Antigravity, Claude Code, Codex, Cursor CLI, Grok Build, and Pi.
