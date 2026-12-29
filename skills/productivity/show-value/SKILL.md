---
name: show-value
description: "Use when the user asks about practical value, gains, drawbacks, whether something is worth using, or which option to choose."
metadata:
  version: "2.5.0"
---

# Show Value

## Goal

Help the reader explain the practical difference, the trade-off and,
for a decision, what would change their choice. Among equally clear
answers, prefer the one with fewer characters.

## Boundaries

Use `show-change` for how a change works. Here, explain only the mechanism
needed to judge its value. Recommend an action only for a decision request.

## Workflow

### 1. Check whether the problem applies

Identify the user's task, the priority that matters most and what they
would do without the option. Include doing nothing if that works today.
Use the conversation first. Check the relevant input, outcome or workflow
before asking the user. Ask only for missing facts that could change the answer.

Find one case where the option makes a difference. Check whether its trigger
occurs in the user's own situation. Verify changing facts such as prices
and limits against current sources. If evidence is unavailable, state
what is unknown and make the benefit conditional.

Before you say that an option works for the user, try it in their own
setup. Documentation and `--help` show that a feature exists, not that it
works there. Try the one ability that would let them drop the other option,
because that is what they decide on. Run the smallest trial, through the
option itself, that changes nothing. If it fails, report that and stop.
Never open or copy stored logins, cookies or browser profiles, because an
answer about value does not need them. If no such trial exists, say that you
did not test it.

**Done when:** you can point to evidence of a current need, a possible
future risk, or a gap that prevents deciding. Keep these distinct.

### 2. Make the consequence visible

In the reader's language, lead with the decisive difference or, for a
choice, your recommendation and why. Use one concrete case to show what
each option changes for them. Keep only costs and risks that could change
their judgment, even when implementation is already paid for.

When the consequence is easy to miss, include a small visual in the first
answer. Start with the intended result. Put the actual result next to it
and explain what the difference costs the reader. Let the visual replace
prose. Group items with the same rationale.

Ask what the reader needs to judge. Past favorites are examples, not
a menu. Reuse a form when it fits, or invent one that shows the trade-off
more directly. If one sentence carries the comparison, use it. A table
earns its space when readers need to compare several attributes across
options, not merely because the answer contains numbers.

When interaction helps, keep the case fixed and let the reader vary one
meaningful choice. For example, changing the ride count can reveal when
a pass pays off. Show the cost on both sides of that point.

Optional tools for HTML, after choosing the presentation:
- Branch by the deciding condition with `tree` and `hierarchy` from
  `d3-hierarchy`. Trace parallel outcomes with `linkHorizontal` from `d3-shape`.
- Sketch what someone gains or gives up with `roughjs`. Mark a decisive
  number in the source with `annotate` from `rough-notation`.
- If a change is hard to follow, use `animate` from `motion/mini`.
  Show the same result immediately for reduced motion.

Bundle only the chosen imports beside the HTML, outside the user's
dependencies. Fall back to a static illustration if needed. Test both
sides of the decision and check the result without the animation.

**Done when:** the reader can see the consequence without decoding jargon
or color. Check each illustrated value against its source. Mark invented
examples and predictions where they appear. Quantify only measured or
calculable effects and state what the numbers cover.

### 3. Cut the first answer to the minimum

For a decision, state what the reader loses by following your
recommendation, or say that they lose nothing. Keep the condition that
would reverse it.
If evidence cannot separate the options, give the smallest test that would.
For benefits or risks alone, stop at the consequences.

Default to one short paragraph or one small visual with a takeaway.
Aim below 600 characters total, including the visual. This is a ceiling
to aim under, not a quota. Extend only to answer an explicit request
for detail or preserve a distinction, risk or uncertainty that affects
the choice. Leave secondary examples and feature lists for follow-up.

Remove each line the reader can lose without losing the trade-off.
If one unresolved question could change the decision, suggest that
question instead of answering it preemptively.

**Done when:** every remaining detail changes understanding or judgment.
Skip a summary that repeats the opening.

### 4. Repair gaps in understanding

During a trial or after confusion, ask which part still needs evidence
or an example. If the reader already told you, revise that part directly.
Keep the facts fixed and change the explanation, not just its labels.
Check whether the revision helped before moving to another example.

**Done when:** the reader can explain the gain and trade-off in their
own words and, for a choice, when to reconsider. Without feedback, leave
understanding unconfirmed. Skip quizzes after routine answers.

## Example

Keep the importer for now. Both files have unique headers. Imagine a
supplier accidentally labels both columns "From":

```text
Expected journey     From: Leeds     To: York
Supplier's labels    From: Leeds     From: York
Imported journey     From: York      To: missing
```

The second "From" replaces the first. If suppliers control the headers,
I'd add the check: it delays import until someone fixes the file, but
prevents recording the wrong departure.

## Gotchas

- A number without a source makes the reader guess. Explain whose number
  it is and why it differs. Let the reader change the decision, rather
  than guess what unexplained sample values mean.
- Passing six invented cases demonstrates coverage, not six user failures.
  Name the sample before using its results to justify a change.
- A shorter command may silently skip hidden files or include directories.
  Compare results on the same input before calling it a shortcut.
- A request for a new folder may hide a simpler question: is the data
  already there? Distinguish model predictions from expected answers
  before proposing another place to store them.
