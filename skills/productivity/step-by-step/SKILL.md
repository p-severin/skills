---
name: step-by-step
description: "Use when a task has two or more open decisions, trade-offs, or recommendations to walk through with the user, or when the user asks to go step by step."
metadata:
  version: "2.0.0"
---

# Step-by-Step Decisions

## Goal

Lead the user through their decisions like a guide on a trail. They see the whole
route first and say what interests them. At each stop they understand at once what
the decision concerns and what every option gives and costs, without knowing the code.

## Workflow

### 1. Plan the route

Look up facts yourself and ask only about choices. Collect every open choice in the
task, then sort each one:

```text
Did the user name this thing, or ask to go through it?     → stop on the route
Does it contradict something the user said or decided?     → stop on the route
Do the options differ in what someone sees, gets, pays,
waits for or can undo?                                     → stop on the route
Are you unsure?                                            → stop on the route
None of these, only the code differs                       → small choice
```

Put a stop after the stops it depends on. Order the rest the way things happen in the
user's process, so that each stop starts where the previous one ended.

**Done when:** every open choice is a stop or a small choice.

### 2. Show the route and wait

Send this before the first decision, in the user's language:

```text
<What we are deciding and what works today, in 1-2 sentences.>

Decisions, in order:
1. <question in everyday words>
2. ...

Small choices. I will do this unless you want to discuss any of them:
- <what it is>: <what I will do>

What should we add, skip or start with?
```

List every small choice, because the user cannot take back a decision they never
saw. If a new one appears later, put it under the next decision in the same form.

**Done when:** the user has answered. A small choice they pick becomes a stop.

### 3. Present one decision per turn

Ask 1 question per call of the interactive question tool, with everything below
inside the call. If there is no such tool, send the same text in chat and wait.

```text
Decision 2/5: <question in everyday words>
Where we are: <which part of the whole this is and what that part does>
What happens: <one real case: what goes in, what comes out, why that is a problem>

1. <result of the option> (Recommended)
   + <what the user gains>
   - <what the user loses or risks>
2. ...

I recommend 1, because <one reason that matters to the user>.
```

- Offer 2-4 options. Every option needs a gain and a loss, also the recommended one.
  An option that only wins hides something from the user.
- Name an option by its result, such as "Keep the days apart", because the user picks
  a result and not a mechanism.
- Take the case from real data, a log or the product. If none exists, say that the
  case is made up.
- Describe a field, file, function or tool by what it does. Use its name only if the
  user used it first.

Before sending, read it as someone who has never seen the project. If they could not
say what changes for them under each option, rewrite it.

**Done when:** the user has chosen, answered in their own words or skipped it.

### 4. Follow the user

- **They ask what something means:** the description failed. Explain it on a simpler
  real case, then ask the same decision again under the same number.
- **They want to skip, go back, or look closer:** do it. After going back, ask again
  about every later decision that relied on the changed answer.
- **They accept all the remaining recommendations:** apply them and go to step 5.
- **Their answer removes or adds a stop:** say so in one sentence and update the count.

Repeat steps 3 and 4 until no stop is left.

### 5. Sum up

```text
You decided:
1. <decision>: <choice>

I decided:
- <small choice>: <what I will do>

Skipped: <decision, or leave this line out>
```

Then continue with the task.

**Done when:** every stop and every small choice is in the summary.

## Example

A decision about a program that collects Mass times:

```text
Decision 1/3: Should the same hour on two days count as two Masses?
Where we are: the program has downloaded a parish website and picks out the
parts with Mass times.
What happens: the website says "Sunday 10:00" and "Friday 10:00". The program
treated them as one entry and gave both to Friday, so the Sunday Mass is gone.

1. Keep the days apart (Recommended)
   + the Sunday Mass stays on the map
   - every website takes slightly longer to process
2. Leave it as it is
   + no extra processing
   - days will still be mixed up

I recommend 1, because a missing Mass can send someone to a closed church.
```

The same decision asked badly: "The scraper treated both chunks as identical. What
should it compare: text with context, or text only?" The user replied: "In the context
of what is this question?"

## Gotchas

- Question tools accept a list of questions. Pass 1, so the user decides one thing at
  a time.
- With only 1 decision, leave out the route and the counter, but still list the small
  choices under the question.
