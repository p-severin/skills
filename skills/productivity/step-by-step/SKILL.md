---
name: step-by-step
description: "Use when a task has two or more open decisions, trade-offs, or recommendations to walk through with the user, or when the user asks to go step by step."
metadata:
  version: "2.1.0"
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

### 3. Show one decision per turn

Stay in chat by default. Choose again for each decision:

1. If the user says "show me" ("pokaż"), or the difference depends on what they
   see, open a page. For example, compare two pin placements on the same map.
   If a page is unavailable, explain the difference in chat.
2. If the options change the order of steps or what connects to what, draw a
   plain-text diagram in chat. Show only the difference, in at most 8 lines.
3. Otherwise use text. A question about a map can still be simple: "How often
   should we refresh the map?"

Both forms go in the same order, because a user who sees options before the problem
has to guess what they solve:

1. **Problem.** Say what goes wrong, in one real case: who wants what, and what is
   missing.
2. **Question.** Ask about the result for a person: "What should someone looking for a
   Mass see on the map?"
3. **Options.** Offer 2 or 3, the recommended one first.
4. **Gain and loss.** Say what happens to the person. "You look up the address
   yourself" as a gain left a user unsure whether that was good or bad. Every option
   needs both, also the recommended one.

Everything you show is real: from the data, a log or the product. Leave out a number or
place you would have to invent, because "this is only an example" is one more thing to
read. Write "about" next to an estimate. Name a field, file or tool only if the user
used the name first.

#### In chat

Keep the whole decision within 60 words, including any diagram. Count before
sending. Leave about 20 words for the problem and question. Cut background
before cutting a gain or loss.

If an interactive question tool is available, ask one question per call. Put
the problem, question and any diagram in the question field. Put the gain and
loss in each option's description, labeled "Gain" and "Loss" in the user's
language. Do not repeat the prompt in chat.

Otherwise send one `text` code block, with lines under 70 characters. Put any
diagram above the options. Outside the block, chat can turn both `+` and `-`
into the same bullet:

```text
Decision 2/4: Friday and Sunday Masses at 10:00 appear
as one entry. How should we list them?

1. Separate entries (recommended)
   + each day is easy to spot
   - the list gets longer
2. Both days next to one time
   + the list stays short
   - readers can miss a day
```

#### On a page

Copy [assets/decision.html](assets/decision.html) to a temporary folder and replace its
content. The drawing of the problem shows the real case with the gap marked. Each option
shows what the person sees after the choice. Keep the scene the same in every option, so
the difference stands out. If two drawings look alike, the user cannot tell the options
apart. Write gains and losses as full sentences.

```bash
python3 scripts/show_decision.py <copy>.html
```

The path is relative to this skill. Fix what the script reports, then open the preview
image and look for text that leaves its box or covers something. Read only the page:
can you say what the problem is and how the options differ? Then run it again with
`--open`. Ask one question with the interactive tool, or in chat if unavailable.
Use at most 30 words. Do not repeat the page:

```text
Decision 2/5: <question>

1. <option> (recommended)
2. ...

I recommend 1, because <reason, at most 10 words>.
```

**Done when:** the user has chosen, answered in their own words or skipped it.

### 4. Follow the user

- **They ask what something means:** the explanation failed. Show a simpler case and
  ask again under the same number.
- **They say "pokaż":** keep the same number, case and options. Show them on a
  page without recording a choice. If you cannot open it, stay in chat.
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
