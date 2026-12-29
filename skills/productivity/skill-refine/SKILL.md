---
name: skill-refine
description: "Use when you want to check how well an existing skill meets your goal and improve it."
disable-model-invocation: true
metadata:
  version: "3.0.0"
---

# Refine Skill

## Goal

Find where a skill misses the user's goal, even if they never complained.
Fix the cause and let them judge the corrected result in a conversation
they remember.

## 1. Agree on what success looks like

Check who owns the skill in its source repository. If it belongs to someone
else, offer a personal copy first. An update could overwrite local edits.

Read the skill's files and `~/.agents/skill-refine/<skill>.md` if it exists.
Keep the agreed goal, evidence, changes and reactions in these local notes.
Check past rejections before proposing the same change.

Reuse a confirmed goal. Otherwise state what the user wants to do in one
sentence and ask if that's right. Mention any difference from the skill's
stated goal. Turn the agreed goal into a question the user can answer from
one result, such as "Can you see what you gain and lose with each option?"

**At any step**, if feedback conflicts with the goal, show the conflict in
the user's words. Ask whether to keep the goal or change it, then wait.
"Less text" still allows gains and losses. "Leave out the losses" conflicts
with that goal. If they keep it, resume with the original question. If they
change it, update the notes and check the evidence against the new question.

**Done when:** the notes hold a confirmed goal and the question that tests it.

## 2. Find the gap in a familiar task

Start with the current conversation. From this skill's folder, run:

```bash
python3 scripts/find_uses.py <skill>
```

The script finds candidate sessions in Pi, Claude Code and Codex. Read the
follow-ups and typed answers. Check the log for actual use: a mention or
a file read alone proves nothing. If the user works in another tool, ask
where it keeps its history.

For each real use, find the request, the result the user saw and the steps
that led to it. Check the result against the goal question even if nobody
complained. Separate what the result shows from what the user said. Only
the user knows whether they understood or liked it. Mark missing results
as unknown instead of guessing.

Choose the gap that most obstructs the goal in this conversation. Otherwise
use a case the user named or recently discussed. If the only evidence comes
from older work, quote the request and check that they recognize it first.
If they feel lost, return to their last clear request instead of introducing
another example.

Show just that request and the part of the result that fell short. Ask what
else bothered them. If you found no gap, ask what they would change. Stop
without editing if neither of you finds one.

**Done when:** the user has responded and you can point to the gap in one
familiar task. Keep that task through the final review.

## 3. Trace the cause

If installed, read the `principle-fix-root-causes` skill. Trace the gap back
to the first wrong instruction, omission or design choice. Check whether
the agent followed the rule and had the information it required. If the
fault lies outside the skill, report it rather than adding a rule.

Group gaps with the same cause. Find every place it occurs in the skill.
Name two other tasks where it would do harm. If you can't, record the
remark and leave the skill alone. A rule for one case gets in the way later.

**Done when:** the notes link the cause to the original result, its place in
the skill and two other tasks it affects.

## 4. Propose one change

Choose the change from the cause:

```text
What is the cause?
├── A rule is wrong, vague or missing        → change the rule or the step
├── Two jobs in one skill fail separately    → split it
├── Another skill already does this part     → use that skill, delete the copy
├── The agent decides on the user's taste    → ask the user at that point
├── The agent redoes mechanical work         → move it to a script
├── The skill starts too often or too rarely → change how it is started
├── The goal is wrong                        → go back to step 1
├── The agent does as well without the skill → test deletion in step 5
└── None of these                            → design a change and say why it fits
```

Look through the installed skills before you write new steps. Read
`../skill-create/references/standards.md` before you edit, and
`../skill-create/references/patterns.md` when you add a script.

On the same task, show what went wrong, why and how the response would
change. Label the proposed response as a preview. State the cost and wait
for approval. Keep the request to one question and at most 60 words. Use
the page in step 6 if the difference needs a picture.

Save a temporary copy of the old skill. Replace the faulty instruction
instead of adding exceptions. Fix one cause per round so you can tell what
helped. Run this from the skill-refine folder:

```bash
python3 ../skill-create/scripts/lint_skill.py <skill-folder>
```

If the repository has `scripts/validate_catalog.py`, follow
`../skill-create/references/repo-conventions.md` too.

**Done when:** the approved change is in place and the checks pass.

## 5. Test privately

Replay the familiar request with the revised skill. Keep the original inputs
and capture the first response or screen that answers the goal question.
If the result still misses the goal, revisit the cause before asking the
user to review it.

Pick another real task before looking at trial outputs. On that same input,
run each version three times in fresh agents, with permission for the cost.
For a proposed deletion, compare with and without the skill instead.
Give each run a copy. For the unassisted runs, disable skill lists and
`AGENTS.md` and check the logs for accidental loads.

Check each result against the same goal. Keep runs, counts and supporting
quotes in the notes. If a failure repeats, revisit the cause. If a test is
blocked or declined, record what remains unverified and tell the user before
they decide. A successful replay alone says nothing about other tasks.

**Done when:** you have the actual replay and have recorded what the separate
test established or why it couldn't run.

## 6. Show the change on one familiar case

Copy `assets/case.html` to a temporary folder. Use the user's language and
at most 60 visible words across four parts, in this order:

1. **Problem.** Name the task. State where the skill failed the user and why.
2. **Now.** Show the moment it went wrong in one small picture. Quote the
   original fragment that shows the problem.
3. **After.** Show that same moment with the fix. Keep the input and scale
   constant so the user sees the difference. Quote the matching part of the
   replay. Label a proposal as a preview until you have a real result.
4. **Feedback.** Ask one question about whether the change meets the goal.
   Tell the user how to accept it or explain what still bothers them in chat.

For each picture, use the relevant crop of the actual result or draw a simple
illustration of it. For text, highlight the decisive words in context. Use
`draw-diagram` if installed when a relationship needs a diagram. Save both
visuals beside the page, with descriptive alt text. A diagram of your testing
process doesn't show the user what changes for them.

Keep the centered, top-to-bottom layout. Escape quoted text. Check desktop and phone widths. Can you
tell what failed and what changed from the pictures alone? Fix the page
until the answer is clear in under a minute. Open it in the user's browser
and collect the answer in chat. If the page is unavailable, show the same
four parts in chat.

Record their reaction. If they reject the result, ask what still gets in
the way and return to step 3. After two rejections, recheck the goal with
them. Publish only after they accept the result.

**Done when:** the user accepts the correction or asks you to stop.

## Gotchas

- "OK" or "merge it" may end a task without saying the result helped.
- A dialog can return a paste placeholder instead of the user's words.
  Ask them to paste the missing text directly in chat.
