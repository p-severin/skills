# Changelog

## 3.0.0

- Replace the trial picker with a map of a single familiar case: the shared
  steps, then the current result and the fix with what each gains and loses.
- Review all aspects on one Lavish page, each in its own tab. Answers and
  comments come straight back to the agent, which listens while the page is
  open and closes it after the last answer.
- Answer every comment, also one that comes with a "Yes": say what changed
  because of it, or why not.
- Compare at least three fixes, one that nobody has mentioned, and propose the
  best. After an acceptance, name the next gap.
- Question the skill, the agent's own recommendations and the user's decisions
  without being asked. Remove every part that changes no result.
- Check real results against the goal even without a complaint. When
  feedback conflicts with the goal, ask whether to keep or change it.
- When a remark comes back after a fix, diagnose why the attempts failed and
  recommend 3 prototypes that address the cause. Once the user agrees, a fresh
  agent that has not seen the old drafts builds them with the `prototype`
  skill.
- Remove the six trial runs on a separate task, the comparison with an agent
  without the skill, the two-other-tasks gate and the rule that two
  rejections mean a wrong goal.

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
