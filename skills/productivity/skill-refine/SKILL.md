---
name: skill-refine
description: "Use when you want to check how well an existing skill meets your goal and improve it."
disable-model-invocation: true
metadata:
  version: "3.0.0"
---

# Skill Refine

## Goal

Find where the named skill misses the user's goal, even if they never
complained, and fix the cause. Done when a real result meets that goal and the
user says yes to it.

## Key rule

Weigh the user's decisions, but do not treat them as revealed truth. Be
critical of your own recommendations and of how each skill works, and keep
asking, unprompted, how it could work even better. Never stop looking for the
best options, including ones the user does not name. Never ignore a comment:
it is important feedback, though not the only feedback.

The ideal version does not exist, but strive for it. Perfection and excellence
show in minimalism: nothing is left to take away, and only the essential parts
remain.

## Steps

Paths below start at this skill's folder. Keep the goal, cases, comments,
choices and results in `~/.agents/skill-refine/<skill>.md`, the notes.

1. **Goal.** Reuse the goal confirmed in the notes. If there is none,
   propose one sentence and get the user's yes before you look for flaws.
2. **Case.** Run `scripts/find_uses.py` with the skill's name to list past uses
   and what the user wrote next. A mention or a file read is not a use. Pick
   a real case they will remember and check its result against the goal, even
   if they were satisfied. Example: asked "do we need Docker in this repo?",
   an agent advised removing it and never said what the user would lose. Their
   "remove it" proved only what they chose from what they were told.
3. **Cause.** Trace each flaw to the instruction, omission or design choice
   behind it. A part that changes no result is also a flaw; deleting it is a
   fix.
4. **Choice.** Show 1 to 3 ways to fix each flaw, depending on the problem,
   with the gain and loss of each. Put your recommendation first and
   include better ideas the user never mentioned. They pick one or none and
   can always comment. Change nothing before they pick.
5. **Edit.** If someone else owns the source repository, work on a personal
   copy. Follow `../skill-create/references/standards.md`, then run
   `python3 ../skill-create/scripts/lint_skill.py <skill-folder>`. If the
   repository's `scripts/` folder has `validate_catalog.py`, also follow
   `../skill-create/references/repo-conventions.md`. Commit each flaw's fix
   separately, so the user can accept one and reject another.
6. **Test.** Give the original request to a fresh agent with a copy of the
   skill, because a run can edit the skill it tests. Rerun the earlier fixed
   cases from the notes too; mention them only if a flaw came back.
7. **Result.** Show the real result. Publish only after the user's yes.

Read `references/review-page.md` before you show fixes or results.

## The user's answers

Save every comment word for word in the notes. Answer each one: what changed
because of it, or why you disagree. Then take the first branch that fits:

```text
They are lost, reject the whole idea, or repeat a remark after a fix
└── The approach is failing → New approach
A comment conflicts with the goal
└── Show the conflict and ask: keep the goal or change it?
They have a new remark, or say "yes, but..."
└── Not a yes yet → back to Cause with that remark
They say yes to the result
└── Name the gap that now most blocks the goal, or say you found none
```

Do not count rejections: users often iterate on purpose, so a new remark is
a normal improvement.

## New approach

1. Change nothing. Go back to their last clear request, not to another example.
2. Find the idea that all failed attempts shared. Example: "every page made you
   compare two texts, so shorter texts did not help".
3. Describe up to 3 prototypes that remove that cause and ask if the user
   agrees.
4. After they agree, have a fresh agent build them with the `prototype` skill.
   Never show it the failed drafts, or it will repeat their idea.
5. They pick one or none. Continue from Edit with that pick.

## Messages

- The user hates walls of text. Each message asks one question and holds only
  what they need to answer it.
- The question dialog can return a placeholder such as
  "[paste #1 1059 chars]" instead of their words. Ask for the text in chat.
