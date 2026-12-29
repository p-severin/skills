---
name: 5-step-algorithm
description: "Use when you want to cut an existing system or a new plan down to what it needs before you simplify, speed up or automate it."
disable-model-invocation: true
metadata:
  version: "1.0.0"
---

# 5-step algorithm

## Goal

Take one existing system or one new plan through Elon Musk's five steps in
order. At the end, every remaining part serves a requirement the user kept,
and every approved change is made, checked and easy to undo.

The order is the method. Work spent improving a part is wasted if the part
should not exist, and it makes the part harder to delete later.

## Set the scope

Inspect the target yourself. Name in one sentence what is in and what is out,
then list every part: feature, file, service, setting, document, meeting or
manual step. Pick the route:

```text
Does it already run?
├── Yes          -> steps 1 to 5
├── No, a plan   -> steps 1 to 3, then report. There is nothing to
│                   measure or automate until the first version runs.
└── An addition  -> plan route for the new parts. Include the existing
    to something    parts that already do the same job, because the
    that runs       addition may not be needed.
```

Start at step 1 even if the user asks to speed up or automate something.
Say why in one sentence.

**Done when:** every part inside the scope is on the list.

## Step 1: Question every requirement

A requirement is the reason a part exists. Write down the reason behind each
part, then look for two things:

- **Person:** who asked for it, by name. A department, "best practice" or
  a tool's default is not a person, so nobody can explain or withdraw it.
- **Evidence:** what breaks without it, or when it was last used.

Test the user's own requirements the same way. People rarely challenge
a requirement from someone they trust, so those survive longest.

```text
Law, safety or security requires it?
├── Yes -> keep, name the exact rule and who answers for it.
│          If either is missing, ask. Never drop it on silence.
└── No  -> did you find both the person and the evidence?
    ├── Yes -> keep
    └── No  -> ask the user what it is for. Do they name a use or a reason?
        ├── Yes -> keep, and write the reason down
        └── No, or only "it may be useful one day" -> propose to drop it
```

Ask before you propose, because the reason is often only in the user's head.
The same goes for how things are split: before you suggest merging parts, ask
why they are separate. A split the user made on purpose is a requirement too.

**Stop and ask.** Ask about at most 5 requirements per message, starting with
the ones that hold up the most parts. If there are more, say how many and ask
about them next. For each, say what you found, where you looked and what that
search cannot see, then ask an open question. Do not suggest an answer:

```markdown
`kolbs-reflection`: I found no use in the sessions on this computer. I cannot
see other devices. When did you last use it, and what for?
```

Propose to drop or narrow only what the answers leave without a reason. Give
the count of requirements you kept yourself, and list them if the user asks.

**Done when:** the user has decided on every requirement you questioned.

## Step 2: Delete parts

Link each part to a requirement the user kept:

```text
Serves a kept requirement?
├── No  -> propose to delete it
└── Yes -> does another part serve the same one?
    ├── Yes -> keep one, propose to delete the rest
    └── No  -> keep it
```

For each part you propose to delete, search for whatever uses it and find its
hidden job: something it does that no requirement mentions. Say where that job
moves, or that it disappears.

Musk's test: if you never put back at least 10% of what you deleted, you
deleted too little. So the list must include parts you doubt. Mark those that
may return, at least 10% of the list, rounded up. If you marked fewer, recheck
the kept parts with the weakest evidence. If you still have no doubts, say so
instead of inventing one.

**Stop and ask.** Show this list and let the user decide on each part:

```markdown
| Delete | Why | What you lose or must move | May return? |
| --- | --- | --- | --- |
| `anki-flashcards` | `create-flashcards` does the same job | Its Anki export, used by `create-flashcards`. Move it first. | No |
```

Then make only the approved deletions. Move the hidden job first, delete second:

- **In git:** work on a new branch, one commit per deleted part, so the user
  can bring back one part without the others.
- **Outside git:** switch it off or move it to a dated archive folder.
- **Cannot be undone** (data, a subscription, a message to someone): make
  a backup, or say that none can be made. Then ask again right before you act.
- **Outside your reach** (a meeting, a paper form): give the user the task.

**Done when:** every part is kept for a named requirement, deleted, or handed
to the user as a task, and the existing checks still pass.

## Steps 3 to 5: Improve what is left

Work through these without stopping, then show the results together. "Nothing
to do" is a valid result for each step. If you find another part to delete,
go back to step 2 and ask.

**Step 3: Simplify.** Merge parts, remove settings nobody changes and cut
handoffs. Make changes that keep the result the same. Propose the others.

**Step 4: Speed up.** Measure the time from start to result, using at least
3 real runs. Split it by stage, and waiting from work. Shorten only the longest
stage, because gains elsewhere barely change the total. Measure again the same
way. If you cannot measure, say what to record and change nothing. Dropping
a check is a deletion, so it belongs in step 2.

**Step 5: Automate.** Propose a task only if someone did it by hand at least
3 times and the last run brought no new exception. Otherwise the automation
copies guesses. For each proposal, name the exceptions that stay manual and
how to switch it off. Build it only after the user agrees.

**Done when:** each step has a change, a proposal or a reason for "nothing".

## Check the result

1. Compare the actual changes with the approved list. Undo anything extra.
2. Search for the name of every deleted part. Fix each live reference.
3. Run the existing checks. If there are none, do the main task once from
   start to finish.
4. Fix what fails and repeat from 1. If you cannot fix it, restore the part
   and tell the user.

Then report in this shape, leaving out empty lines:

```markdown
<parts before> -> <parts after>, <main thing the user gains>

- Deleted: <parts>. Undo one with <command or place>.
- May return: <parts, and the sign that you need one back>
- Simplified: <change>
- Slowest stage: <time before> -> <time after>, <number of runs>
- Automate: <proposal>, or not yet because <reason>
- Not checked: <what and why>
```

## Gotchas

- No trace of use does not prove a part is unused. Logs cover one machine and
  one period, and one part can call another without leaving a trace. In one
  run an agent proposed 5 cuts mostly from missing traces, and the user
  rejected all 5.
- A part added in the last 30 days may simply have had no occasion for use.
  Give its age next to the evidence.
- Backups, incident instructions and onboarding are used rarely by design.
  Ask what happens on the day someone needs them and they are gone.
- A mention in a README or changelog is not use. A path in a script is.
