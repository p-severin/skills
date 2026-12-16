---
name: show-change
description: "Use when proposing a change in code, UI, configuration, architecture, data, or process, or when a result is hard to picture."
metadata:
  version: "3.2.0"
---

# Show Change

## Goal

Help the reader explain in their own words what went wrong in a concrete case,
what would change and how they could tell whether it worked.

## Boundaries

Use `show-value` for whether an option is worth adopting. Use this skill to
explain what it would do differently. Skip simple factual answers.

## Workflow

### 1. Reconstruct one real case

Start with what someone was trying to do and the consequence of the actual
result. Inspect the source: a screen, saved input and output, log, or code.
If evidence is missing, name the gap. Label any invented example illustrative.

Trace the decision, not just its outcome. Who knew what, at which step?
Compare what the system had with what the decision maker actually received.
Check the instruction or rule they followed. If a later choice starts with
bad candidates, check how those candidates got in.

**Done when:** you can point to the first observable mismatch. If a log
lists several possible causes, preserve those alternatives until evidence
rules them out.

### 2. Explain the change on that same case

Write in the reader's language. Assume they haven't seen the system.
Introduce each actor by its job. Show the few real values or excerpts that
explain the decision, beside the claim they support. Translate technical
fields into ordinary words. Label reconstructions separately from recordings.

Replace a vague action like "compare both" with the actual comparison:
which values, whose values, what counts as a match, and what to do if they
disagree. Say which step changes, which stays, and what result to look for.
If it matters, include a case where the proposed rule would be wrong.

**Done when:** the reader can follow the same input through today's decision
and the proposed one, and distinguish an expected result from a measured one.

### 3. Choose the simplest presentation that preserves the explanation

Default to chat. For several issues lead with the most consequential one,
then cover each. Ask what the reader needs to notice. Start from the
evidence itself: could the reader spot the mistake in the original message,
screen or record if you pointed to the right place? Add structure only for
what is still hard to follow. Use a table for repeated field comparisons,
not as a default for every change.

Past favorites are examples, not a menu. Reuse a form when it fits or
invent a new one. If every issue gets the same layout, check what each
layout explains that a simpler one would miss.

Use HTML on request or when it adds something specific, such as revealing
missing information at the decision point. For Lavish, start with
[the optional shell](assets/lavish-template.html) and its
[Soft Slate theme](assets/lavish-theme.css). Keep related evidence together.
Use tabs only for independently useful views; an overview must cover them all.

When interaction helps, keep the input fixed and let the reader change
one rule or action. Show the consequence next to the evidence it affects.

Choose tools only after choosing the presentation. Optional HTML examples:
- Lay out a branching rule with `hierarchy` and `tree` from `d3-hierarchy`.
  Label outcomes and the condition on each path.
- Trace a value across steps with `linkHorizontal` from `d3-shape`.
  End its track where it disappears. Show which step lost it.
- Sketch physical relationships with `roughjs`. For an actual screen or
  excerpt, use `annotate` from `rough-notation` to mark the decisive detail.
- Use `animate` from `motion/mini` only if following a change helps.
  Keep the end state understandable with reduced motion and without color.

Bundle just the imports used into a local asset beside the HTML. Keep
dependencies out of the user's project. If unavailable, use static SVG.

**Done when:** the explanation stands alone without the chat history, color,
or a glossary. Verify quoted values against the source. In HTML, try every
interaction and check that long labels, addresses and the conclusion remain readable.

### 4. Use feedback to repair the explanation

During a skill trial or after "I don't understand", identify the first
unexplained step. If the reader already named it, address it directly.
Change how you explain that step, not just its labels. When exploring
alternatives, hold the facts constant and vary what the reader can do or see.
Show the revision first, not the failed version.

If the reader feels lost or overwhelmed, guide them through one decision
at a time. Start with their task. Show only the evidence needed now, then
the actual choice and its consequence. Keep raw records optional. In HTML,
name the next action on the button and let the reader go back.

First check whether the revised explanation helped. Only then offer a new
case, with enough context to reason independently. Ask what the reader
would do and why. If evidence is insufficient, "we can't tell" may be right.
Don't quiz readers after routine answers.

**Done when:** the reader can explain the decision, proposed change and
check. If a gap remains, revise that step. Without feedback, leave
comprehension unconfirmed.

## Example

A customer requested delivery to flat 8. The saved order says "12 Park St,
flat 8". The courier label says "12 Park St". The label printer only received
the first address line. Reprinting the label would repeat the omission.

I'd send the second line to the printer too. Print the same order again
and look for "flat 8" on the label. Also try an order without a flat number:
the street should still print once. Neither test has run yet.

## Gotchas

- If a request for 2 becomes an order for 20, explain who copied the
  number, where the extra zero appeared and whether that mistake was
  observed or hypothetical. A circle around 2 cannot explain the error.
- Repeating the same boxes can make unrelated issues look like the same
  process. If swapping the labels still works, show the evidence instead.
- A green "After" can turn a hypothesis into an apparent test result.
  Put the status next to the claim, not in a footnote.
- Lavish reloads on HTML writes. Copy the stylesheet beside the file first.
  Use `lavish-axi` if available. Reserve `.mermaid` for requested editable
  whiteboards; Lavish converts it automatically.
