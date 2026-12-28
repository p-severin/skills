---
name: skill-refine
description: "Use when an existing skill gives results you are not happy with and you want to improve it."
disable-model-invocation: true
metadata:
  version: "2.0.0"
---

# Refine Skill

## Goal

Make one existing skill give results the user is happy with. Find what bothers
them in real uses, fix the shared cause, and repeat until they accept the result
on a new task.

## The loop

```text
1. Goal    agree on what the skill should give the user
2. Act     collect real uses and ask what bothers the user
3. Think   find the cause that those complaints share
4. Adjust  show one change and apply it after approval
5. Repeat  the user compares old and new on another task
             accepted      → stop
             rejected once → back to 3
             rejected twice → back to 1, the goal is probably wrong
```

Keep notes in `~/.agents/skill-refine/<skill>.md`: the agreed goal, remarks that
led to no change, and each change with the user's reaction. Read them first, so a
new round does not repeat a rejected change. Session history can be deleted, the
notes stay.

### 1. Agree on the goal

Check first whose skill it is, for example with `git remote -v` in its folder. An
update overwrites changes to someone else's skill. Name the owner and offer to
make the user's own version instead.

Read every file of the skill and its notes. Say in one sentence, in your own
words, what the skill should give the user, and ask if that is right. Name the
difference if the `## Goal` in the skill says something else. Polishing a detail
before the goal is agreed costs the user several rounds.

Skip the question if the notes hold a goal the user agreed to in an earlier round.

**Done when:** the user has confirmed the goal and it is in the notes.

### 2. Collect real uses

```bash
python3 scripts/find_uses.py <skill>
```

The path is relative to this skill. The script prints each session that used the
skill in Pi, Claude Code or Codex, with the user's next messages and, from Pi, the
answers they typed into question dialogs. Read all of them, because a complaint
often comes several messages later and without keywords. For each complaint, open
the log and read what the skill produced and which steps led there. If the log
holds only prompts, the reason is missing, so leave it open and ask.

Then show the user what you found, with their own words and the task, and ask
what else bothers them. Ask also when you found nothing. If they work in another
tool, ask where it keeps its history.

**Done when:** the user has answered, and each complaint has a task, a quote and
either the output or the note "output missing".

### 3. Find the shared cause

A complaint shows a symptom. The cause is the first place where the skill told the
agent to do the wrong thing, or left a decision open. Read the
`principle-fix-root-causes` skill if it is installed.

1. For each complaint, ask "why" until the answer is a line in the skill, a
   missing line, or the way the skill is built.
2. Join complaints that share an answer.
3. Name at least 2 other tasks where the same cause would do harm. If you cannot,
   write the remark in the notes and leave the skill alone. A rule for one case
   helps once and gets in the way later.
4. Search the skill for every other place with the same cause.

Example: a user called a diagram of Docker "not visual enough". Adding a Docker
example would fix one topic. The cause was that the skill knew only boxes and
arrows, so every "how does it work" question would fail. The fix was a new kind
of drawing.

**Done when:** you have one cause, its place in the skill, the complaints it
explains and 2 other tasks it would harm.

### 4. Make one change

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
├── The agent does as well without the skill → delete it, after step 5 shows this
└── None of these                            → design a change and say why it fits
```

Look through the installed skills before you write new steps. Read
`../skill-create/references/standards.md` before you edit, and
`../skill-create/references/patterns.md` when you add a script.

Show the change on one real task from step 2: what the skill does today, what it
would do after, and what the user gives up. Recommend it and wait for approval.
Make one change per round, because with two you cannot tell which one helped.
Replace or delete the faulty line instead of adding an exception under it.

After approval, keep a copy of the old version in a temporary folder, edit, and
run:

```bash
python3 ../skill-create/scripts/lint_skill.py <skill-folder>
```

Read `../skill-create/references/repo-conventions.md` if the repository has
`scripts/validate_catalog.py`.

**Done when:** the approved change is in place and the checks exit with 0.

### 5. Let the user compare

Take a real task from the history that is not among the complaints, or ask for
one. The task that revealed the problem only proves that this one case is fixed.

1. Run the old and the new version 3 times each on that exact task, every run in a
   fresh agent. One run cannot separate the change from chance. Compare "without
   the skill" and "with the skill" instead when the question is whether to delete
   it.
2. Fill in a copy of `assets/comparison.html` and open it in the user's browser. They
   must be able to judge it in under 1 minute, because they skip a wall of text and
   then nobody has judged anything. Put in unedited outputs, in the form the user
   would receive them. If an output is long, show only the first part the user would
   react to, such as 1 question or 1 screen, and take the same part from both
   versions. Always show run 1 open and the other runs closed, because choosing the
   pair would mean choosing the winner.
3. In chat, give the path and ask which one they prefer and what bothers them in
   the other. Then wait. The user is the only judge: leave out scores, a winner
   and defects you noticed, because these steer the choice.
4. After the choice, tell them at most 3 things that repeat across the runs and
   that they could have missed, such as invented facts. Give a quote and a count,
   for example "2 of 3 new, 0 of 3 old". Use the `draw-diagram` skill if it is
   installed and the counts are easier to see than to read.

Write the reaction in the notes and follow the loop. Publish the change only after
the user accepts it.

**Done when:** the user has accepted the result on the new task, or has told you
to stop.

## Gotchas

- An agent without the skill may still load it, because `AGENTS.md` or a skill
  list names it. Turn both off for that run and check its log.
- A run can edit the skill it tests. Give it a copy.
- Silence, "ok" or "merge it" ends a task. It does not say that the user liked the
  result.
