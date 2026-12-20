---
name: explain
description: "Use when you want to understand a mechanism well enough to predict what happens in a new case."
disable-model-invocation: true
metadata:
  version: "1.5.0"
---

# Explain

## Goal

Teach one mechanism through a concrete problem so the learner can predict
what happens when one condition changes and explain why.

## Workflow

### 1. Write the thesis and pick one example

Identify the learner's question and starting knowledge from the
conversation. Use their language. If different goals would change the
lesson, propose one interpretation for confirmation. Otherwise proceed.

Write the thesis first: one to three sentences that say what the
mechanism is and what it gives. The learner then knows the destination
before each step.

Pick one example and keep it for the whole lesson:

- For a concept, use a textbook case that every learner of the topic
  knows, for example an SQL query for a builder. A case from the
  learner's project needs backstory, and the backstory competes with
  the mechanism.
- For a task, use the learner's real action and the unexpected result.

For a first encounter or a failed explanation, use
[the teaching guide](references/teaching.md) to find the first missing link.

**Ready when:** the thesis fits in three sentences, and a reader who
knows only the example's domain can follow it without backstory.

### 2. Establish what really happens

Follow one case from the person's action to its consequence. Inspect the
source, run a safe example or check first-party documentation. Track who
holds what information at the decisive moment. For design motives, distinguish
recorded reasons from your inference. Mark invented data as illustrative.

**Ready when:** you can explain each transition and name an assumption
under which the result would change.

### 3. Let the learner see the cause

Lead the learner through this sequence, one short section each:

1. **Problem:** the same input solved the way the learner already knows,
   then with the mechanism. Show where the known way stops.
2. **Inside:** the smallest implementation of the mechanism and the role
   of each part.
3. **Demo:** the learner triggers the steps. Input, state and output stay
   in view, so the cause is visible without prose.
4. **Try:** one changed action with a hidden answer (step 4).
5. **Boundary:** a case where the mechanism adds nothing (step 4).

Each section answers a question that the previous one raised. Keep
prose to three sentences per section. The page carries the reasoning.

Build the lesson in Lavish by default, even when the prompt only names
a topic. Follow [the presentation guide](references/simulation.md).
Honor an explicit format request. If Lavish is unavailable, state the
limitation and give the same sequence in chat. For two scenarios on the
same inputs, replace the code sections with
[the comparison guide](references/comparison-lessons.md) and its
[reference lesson](assets/comparison-lesson.html).

**Ready when:** each new term answers a question raised by the example.
If a step only names the mechanism the learner asked about, open that
step and show how its input produces its output.

### 4. Check transfer without a quiz

Keep the mechanism but change one condition. Work out the new outcome
independently from the source or rule before checking the presentation.
Prefer a boundary where the original conclusion stops applying.

Make two checks:

- **Try:** one changed action inside the demo. Point at the state that
  predicts the result. Let the learner reveal the answer and its cause.
- **Boundary:** a case where the original conclusion stops applying,
  for example all values known at once. Show the simple way and the
  mechanism side by side.

Keep the main lesson complete without a reply.

For Lavish, verify the shared page before sending its link. Keep the
chat reply to the link, one thing to try, and what you did not verify.
The learner then has one place to read the lesson.

**Done when:** both outcomes match the evidence and the answer shows why
the changed condition did or did not affect the result. Treat understanding
as unverified until the learner confirms it or explains a new outcome.
If they are lost, use
[the repair checks](references/teaching.md#repair-the-first-break) before
changing the example or format. If they reject the lesson without a
reason, ask which part failed: length, example, thesis or look. Then
ask which format they prefer.

## Gotchas

- A faithful picture can hide the operation. Replace raw values or colored
  marks with the comparison they support. Keep raw data available on request.
- Your previous example is not a learner preference. If the learner
  rejects its premise, discard it. Check the revision against their
  objections before showing it, including earlier ones that still apply.
- In chat, say what a thing does before you name it. Leave out tools,
  modes and terms that the question does not need. Each extra name is
  one more thing the learner must place.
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
