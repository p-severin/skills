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

## Key rule

The ideal version doesn't exist, but every round should come closer. Question
the skill, your own recommendations and the user's decisions without being
asked. A skill is close to ideal when nothing is left to remove and only the
essential parts remain.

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
complained. Mark missing results as unknown instead of guessing.

The user's decision is evidence, not proof. "Remove it" or "OK" tells you what
they chose from what they were told, so check what the recommendation left
out. Only they know whether they understood or liked it, so ask.

Then question the skill itself, even if the result was good. Which part did
nothing for this result? What would serve the goal better? A part that
changes no result is a gap too.

Choose the gap that most obstructs the goal in this conversation. Otherwise
use a case the user named or recently discussed. If the only evidence comes
from older work, quote the request and check that they recognize it first.
If they feel lost, return to their last clear request instead of introducing
another example.

Show just that request and the part of the result that fell short. Ask what
else bothered them. Stop without editing only if every part of the skill earns
its place and neither of you finds a gap.

**Done when:** the user has responded and you can point to the gap in one
familiar task. Keep that task through the final review.

## 3. Trace the cause

If installed, read the `principle-fix-root-causes` skill. Trace the gap back
to the first wrong instruction, omission or design choice. Check whether
the agent followed the rule and had the information it required. If the
fault lies outside the skill, report it rather than adding a rule.

Group gaps with the same cause. Find every place it occurs in the skill.
Each separate cause is one aspect to improve. Work on several at once only
if their fixes don't touch the same instructions. Otherwise finish the one
that most obstructs the goal first.

**Done when:** the notes link the cause to the original result and its place
in the skill.

## 4. Propose one change per aspect

Choose the change from the cause:

```text
What is the cause?
├── A part changes no result                 → delete it
├── A rule is wrong, vague or missing        → change the rule or the step
├── Two jobs in one skill fail separately    → split it
├── Another skill already does this part     → use that skill, delete the copy
├── The agent decides on the user's taste    → ask the user at that point
├── The agent redoes mechanical work         → move it to a script
├── The skill starts too often or too rarely → change how it is started
├── The goal is wrong                        → go back to step 1
└── None of these                            → design a change and say why it fits
```

Delete, shorten or merge before you add, because each extra rule makes the
others easier to miss. Look through the installed skills before you write new
steps. Read
`../skill-create/references/standards.md` before you edit, and
`../skill-create/references/patterns.md` when you add a script.

On the same task, show what went wrong, why and how the response would
change. Label the proposed response as a preview. State the cost and wait
for approval. Keep the request to one question and at most 60 words. Use
the page in step 6 if the difference needs a picture.

Save a temporary copy of the old skill. Replace the faulty instruction
instead of adding exceptions. Keep each aspect in its own commit so the user
can accept one and reject another. Run this from the skill-refine folder:

```bash
python3 ../skill-create/scripts/lint_skill.py <skill-folder>
```

If the repository has `scripts/validate_catalog.py`, follow
`../skill-create/references/repo-conventions.md` too.

**Done when:** the approved change is in place and the checks pass.

## 5. Replay the familiar request

For each aspect, run its familiar request once with the revised skill, in a
fresh agent. Give it a copy of the skill, because a run can edit the skill
it tests. Keep the original inputs and capture the first response or screen
that answers the goal question. If the result still misses the goal, revisit
the cause before asking the user to review it. If the run is blocked, tell
the user that the result is unverified before they decide.

**Done when:** you have the actual replay or have told the user why not.

## 6. Show each aspect in its own tab

Copy `assets/case.html` to `~/.agents/skill-refine/<skill>/<aspect>/index.html`,
one page per aspect. A page with two fixes gets one answer, and you can't
tell which fix it's about. Give each page a short, distinct title, because
the title names its browser tab.

Use the user's language and at most 60 visible words, not counting the form:

1. **Problem.** Name the task and the skill under review. State what went
   wrong for the user.
2. **The shared steps.** Quote the request and what followed, up to the
   moment where the two routes split.
3. **Now**, in red. Quote the original result and mark what the user gains
   and loses.
4. **After**, in green. Quote the matching part of the replay, with its gain
   and loss. Label a proposal as a preview until you have a real result.
5. **Question.** Ask whether the change meets the goal.

If the fault is in how a screen or picture looks, put the matching crop of the
real result in the step instead of a quote. Escape quoted text. Check desktop
and phone widths. Can you tell what failed and what changed from the map
alone? Fix the page until the answer is clear in under a minute.

Open every page with `lavish-axi <file>`, which shows it in the user's browser.
Collect the answers with `lavish-axi poll <file>`, one poll per page, as
background jobs that wake you when they end. If your tool has no such jobs,
poll one page at a time. When the user writes in chat, read any finished polls
before you reply. Poll again after each answer until they accept, reject or
close the page.

If Lavish isn't available, open the file itself. The page then hides its form
and asks for an answer in chat. Never show an answer button or a comment
field that you can't read, because the user's comments would be lost.

Record their reaction in their own words. Publish only after they accept the
result.

**Done when:** for every aspect, the user accepts the correction, asks you to
stop, or rejects it. After a rejection of a proposal or a result, take that
aspect to step 7.

## 7. Decide whether to improve or start over

If they gave no reason, ask what still gets in the way. Then compare the
remark with every earlier one in the notes, by meaning and not by wording:
"a wall of text" and "I won't read all this" are one remark.

```text
What did they say?
├── Something new                                → improve it, back to step 3
├── A remark you already tried to fix came back  → the approach fails
└── They are lost or reject the idea as a whole  → the approach fails
```

The number of rejections decides nothing, because users often improve
a result in small steps on purpose.

When the approach fails, change nothing yet. Say that your approach isn't
working, quote the remark that came back and ask: keep improving this, or
try something new? Wait. If they want to keep it, return to step 3.

For something new:

1. Write in the notes the idea that all failed attempts shared, for example
   "the user compares two texts".
2. Start a fresh agent, because with the old draft in view every remark looks
   like a request to patch it. Give it the goal, the familiar request with
   its original input, the user's remarks word for word and the failed idea
   as forbidden. Leave the drafts out.
3. Have it read the `prototype` skill and build 3 versions of the result for
   the familiar request, one at a time in its picker. Each must drop the
   failed idea in a different way. That skill is written for UI, so for a text
   result treat the whole response as the piece. Stop before it promotes
   a winner, because the choice changes a skill and not a product. If the
   skill is missing, show 3 directions in chat, one sentence each.
4. Try the picker yourself, then open it the way step 6 opens a page. Ask
   which version to build on. Offer the old approach and "none" too.

Take the chosen direction to step 4 as the next change for that aspect.

**Done when:** the user has chosen to improve, a new direction or to stop,
and the notes hold the choice.

## Gotchas

- A dialog can return a paste placeholder instead of the user's words.
  Ask them to paste the missing text directly in chat.
