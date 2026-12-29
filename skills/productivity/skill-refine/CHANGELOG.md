# Changelog

## 3.0.0

Rewrite the skill from scratch around one key rule: keep looking for the best
version, question every decision and remove what isn't essential.

- Check real results against the goal even without a complaint.
- Show 1 to 3 ways to fix a flaw. The user picks one or none and can comment.
- Rerun the original request and the cases fixed earlier, then wait for a yes.
- Answer every comment. "Yes, but..." is not a yes yet.
- When a remark comes back after a fix, find the cause that all failed attempts
  shared and propose prototypes that remove it.
- Review fixes on one Lavish page with a tab per flaw. It replaces the
  side-by-side comparison, and answers come straight back to the agent.
- Remove the six trial runs on a separate task, the comparison with an agent
  without the skill and the rule that two rejections mean a wrong goal.

## 2.0.0

Improve a skill in a loop: agree on its goal, collect real uses and complaints
from Pi, Claude Code and Codex, find the shared cause, make one change, and let
the user compare old and new on another task.

- `scripts/find_uses.py` lists the uses with the user's next messages.
- The comparison page shows unedited outputs side by side, short enough to
  judge in under 1 minute. The user picks, and the agent no longer fills in a
  verdict table.
- A remark that would help in only one case goes to the notes, not to the skill.
- Modes A and B are gone.

## 1.0.2

Use `scripts/validate_catalog.py` to detect and validate the catalog.

## 1.0.1

Keep the skill user-invoked in Codex with `agents/openai.yaml`.

## 1.0.0

First release in this catalog.
