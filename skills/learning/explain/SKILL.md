---
name: explain
description: "Use when you want to understand a topic, documentation, code or a change."
disable-model-invocation: true
metadata:
  version: "2.0.1"
---

# Explain

## Goal

Give the learner the one thing they were missing, so that they can predict what
happens in a new case or decide what to do next.

## Workflow

### 1. Find the gap

Before choosing an example, write down the question in the learner's words.
Use it to answer these four questions:

1. **Problem:** which bigger problem is this question a case of, and what does
   it cost the learner? "An ad slips between two pages" is a case. "A scraper
   can never be sure it got everything" is the problem.
2. **Purpose:** what does the learner want to do or decide after this?
3. **Gap:** what do they already have, and which one missing fact makes the rest
   clear? They may not know a repository that an agent wrote for them.
4. **Form:** what shows that fact with the least work for the reader?

If two answers to one of the first three questions lead to different explanations,
ask one short question. Otherwise proceed. For a first encounter or a failed
explanation, use [the teaching guide](references/teaching.md).

**Ready when:** the gap is one sentence that could be false. "It is a tool that
manages X" cannot be false, so it teaches nothing.

### 2. Establish what really happens

Follow one case from the person's action to its consequence. Inspect the
source, run a safe example or check first-party documentation. For design
motives, distinguish recorded reasons from your inference. Read every number,
price and limit in the source now, because remembered ones are out of date.

In code, search for every place that handles this case, also in other modes. One
mode may solve what another ignores, and the learner then hears "the program
does not notice" about a problem that is already solved.

For a topic outside the learner's own code, link the source next to the claim it
supports. Link only pages you opened in this session, because remembered links
are often dead or say something else. End with the one source most worth
reading and say what it adds. If you could not open any, say so.

**Ready when:** you can explain each transition and name an assumption
under which the result would change.

### 3. Choose the form

```text
What closes the gap?
├── One fact                                    → chat, at most 60 words
├── Two scenarios on the same inputs            → references/comparison-lessons.md
├── How a piece of code is built                → references/simulation.md
└── Something that moves, changes or grows,
    or an idea that needs 2 or more steps       → references/visual-story.md
```

Read [the comparison guide](references/comparison-lessons.md),
[the code lesson guide](references/simulation.md) or
[the visual story guide](references/visual-story.md) only for its branch, and
open the page in Lavish. Honor an explicit format request. If Lavish is
unavailable, say so and give the same sequence in chat.

**Keep the learner's question in the title.** If they name a topic, name it
in the title and opening. In chat, start with the answer. Explain the problem,
why it matters and which part you will show. Only then introduce your example
and say what it illustrates. Keep details you invented out of headings.

For "How does caching work?", keep that title. "Why did the menu load faster
the second time?" fits only if the learner asked about the menu.

In chat, these orders worked for this learner. They show taste and do not cover
every question, so leave them when the gap from step 1 calls for another order:

| Question | Order that worked |
| --- | --- |
| A new topic | Main use, then what it resembles |
| Their own code | General cause, effect on them, fix |
| A commit or PR | How it was, how it is now |
| A sentence from documentation | What is easy to assume, what is true, what happens then |

Explain new concepts before naming them. Give a large topic one part at a time Give a large topic one part at a time
and wait for the learner before the next.

### 4. Check before sending

1. Compare the title and opening with the original question. Imagine swapping
   your example for another. If the title no longer fits or the opening no
   longer explains why the topic matters, rewrite them.
2. Find one case that makes a sentence false, and rewrite that sentence.
3. Change one condition and work out the new outcome from the source. The
   explanation must let the learner predict it.
4. Delete every sentence that leaves the gap equally closed without it.

Open a page through the link the learner will receive. In chat, send the link,
one thing to try and what you did not verify.

**Done when:** the explanation passes the four checks. Understanding stays
unverified until the learner confirms it or explains a new outcome. After
"I don't understand", say it more simply, then draw it or change the example,
then ask where they got lost. For the cause, use
[the repair checks](references/teaching.md#repair-the-first-break).

## Gotchas

- A faithful picture can hide the operation. Replace raw values or colored
  marks with the comparison they support. Keep raw data available on request.
- Your previous example is not a learner preference. If the learner
  rejects its premise, discard it. Check the revision against their
  objections before showing it, including earlier ones that still apply.
- Leave out tools, files and past cases that the learner did not name. Each
  extra name is one more thing to place.
- When you refer to an earlier conversation, show the text again. The learner
  does not remember which example you mean.
- Every comment from the learner stays valid in later versions. Check
  each revision against all earlier comments, not only the last one.
- Do not turn a comparison into a recommendation unless asked. Teach when
  each outcome occurs, including the assumptions that make it possible.
- A recovery policy is not a property of a tool. Separate what the tool
  does automatically from what the operator chooses to do next.
- Lavish annotation mode captures clicks on plain elements. Make every
  control a `button`, `input` or `select`.
- Programming fonts merge `>=` into `≥`. The template turns ligatures
  off. Keep that rule, or the code on the page differs from the code
  the learner types.
