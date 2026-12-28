---
name: step-by-step
description: "Use when a task has two or more open decisions, trade-offs, or recommendations to walk through with the user, or when the user asks to go step by step."
metadata:
  version: "2.0.0"
---

# Step-by-Step Decisions

## Goal

Lead the user through their decisions like a guide on a trail: show the road, let
them say what interests them, and make each choice clear at a glance. They see what
every option gives and costs in under 15 seconds, without knowing the code.

## Workflow

### 1. Plan the route

Look up facts yourself and ask only about choices. Collect every open choice in the
task, then sort each one:

```text
Did the user name this thing, or ask to go through it?     → decision
Does it contradict something the user said or decided?     → decision
Do the options differ in what someone sees, gets, pays,
waits for or can undo?                                     → decision
Are you unsure?                                            → decision
None of these, only the code differs                       → small choice
```

Join decisions that one principle settles. "Does a parish office count as a church?"
settles the address, the map pin and the route, so it is 1 decision and not 3.

Put a decision after the ones it depends on. Order the rest the way things happen in
the user's process, so that each starts where the previous one ended.

**Done when:** every open choice is a decision or a small choice.

### 2. Show the route and wait

Send at most 80 words, in the user's language:

```text
<What we are deciding, in 1 sentence.>

1. <question, at most 8 words>
2. ...

I will do this myself unless you object:
- <small choice and what I will do, at most 10 words>

What should we skip, add or start with?
```

- Show at most 5 decisions. If there are more, show the first 5 and say how many
  come later.
- Name every small choice, because the user cannot take back a decision they never
  saw. If there are more than 5, write the full list to a file and give the number
  and the path.

**Done when:** the user has answered. A small choice they pick becomes a decision.

### 3. Show one decision per turn as a picture

Draw it with the `draw-diagram` skill, as a `picture`. The user compares two
drawings in seconds, while the same content in sentences takes minutes.

- The title is the question. Each option is one scene, side by side, with the same
  real case in every scene, so the only thing that differs is the result.
- Draw what happens to the person or thing in the case: the pin on the wrong
  house, the Mass that is gone. Do not draw files, fields or tables.
- The scene title is the option, named by its result: "Pin on the church".
- Take the case from real data, a log or the product. If it is made up, say so in
  the `note`.

Open the picture for the user. Then ask with the interactive question tool, or in
chat if there is none. Pass 1 question per call and at most 50 words in total:

```text
Decision 2/5: <question, at most 10 words>

1. <result> (Recommended)
   + <gain, at most 6 words>
   - <loss, at most 6 words>
2. ...
```

Offer 2 or 3 options. Give each one a gain and a loss, also the recommended one. Do
not describe the picture, repeat it or add background. If the user could not choose
from the picture and these lines, the picture is wrong, so redraw it. More text does
not repair it.

If you cannot draw, send the same lines with one sentence above them: the real case
and what goes wrong in it.

Name a field, file or tool only if the user used the name first.

**Done when:** the user has chosen, answered in their own words or skipped it.

### 4. Follow the user

- **They ask what something means:** the picture failed. Draw a simpler case and ask
  again under the same number.
- **They want to skip, go back or look closer:** do it. After going back, ask again
  about every later decision that relied on the changed answer.
- **They accept all the remaining recommendations:** apply them and go to step 5.
- **Their answer removes or adds a decision or a small choice:** say so in one line
  above the next question.

Repeat steps 3 and 4 until no decision is left.

### 5. Sum up

```text
You decided:
1. <decision>: <choice>

I decided:
- <small choice>: <what I will do>
```

One line each. Add "Skipped:" if the user skipped any. Then continue with the task.

**Done when:** every decision and every small choice is in the summary.

## Gotchas

- With only 1 decision, leave out the route and the counter, but still list the small
  choices under the question.
- Details feel necessary to you because you have read the code. The user asks when
  they want one, and an unread wall of text costs them the whole decision.
