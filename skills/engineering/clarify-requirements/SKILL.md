---
name: clarify-requirements
description: "Use when the same requirement still allows different observable outcomes after checking the available sources."
metadata:
  version: "1.0.1"
---

# Clarify requirements

## Goal

Resolve competing interpretations before implementation. Return a short
contract in chat that ties each rule to its source and shows the expected
result for each example, or names the decision that blocks it.

## 1. State the intent

Read the request, corrections and agreed decisions. Check relevant project
constraints yourself. Code shows what happens today, not what the user wants.

In one sentence, say who wants what result and how they will recognize it.
Use their words for the purpose. Leave an unstated motive unknown. Put this
sentence in the first question or the summary so the user can correct it.

**Done when:** you can state the intended result or point to a gap that
changes it. If the sources already settle it, return to the original task
unless the user requested a contract.

## 2. Decide whether to ask

For each actual ambiguity, compare two possible outcomes for the same
input. Prefer a real example. Check both outcomes against earlier
answers, scope and project constraints.

- If an answer already settles the choice, use it. A correction replaces the
  decisions it contradicts. Recheck affected examples, not the whole plan.
- If the choice changes success, scope, cost, deadline or safety, ask about
  that difference. If a constraint rules out the request, explain it and
  propose the smallest feasible alternative.
- Otherwise, choose a reversible default. Label visible assumptions so the
  user can correct them without having to approve every detail.

**Done when:** you have one unresolved choice that matters now, or none.
Do not generate hypothetical cases just to find another question.

## 3. Check your interpretation

If nothing blocks the result, go straight to the summary. Otherwise ask one
question in the user's language. Use the interactive question tool when
available. For several blocking decisions, follow `/step-by-step`. Start with
the one that could eliminate the others. Recommend an interpretation and
show its consequence. Use a small comparison as in `/show-me` if helpful.

Illustration: "I understand you want a file people can download. Monday's
export succeeded and Tuesday's failed. Should ‘Latest’ open Monday's file
as I suggest, or show Tuesday's failure report?"

Check the answer against the same example. If the user corrects your
interpretation, update the sentence and any affected rules. If they defer
or ask to move on, summarize without another question.

**Done when:** the user can recognize and correct the intended outcome.
Stop once you know what counts as success. Return to step 2 only if a
remaining conflict prevents a safe next step.

## 4. Return the contract in chat

Lead with the intent. Keep rule and example IDs stable for later tickets
and PRs. Cite the request, a specific answer or a named constraint. Omit
empty sections. One example can cover several rules.

```text
Intent: <who wants what observable result>
R1 [<source>]: When <agreed condition>, <expected behavior>
E1 [R1]: <input and action> -> <expected result>
Assumption: <reversible choice the user can correct>
Blocked: <affected part, missing decision or evidence and consequence>
Status: READY | BLOCKED
```

**Done when:** each rule has a source and a checkable example. Compare its
condition with the source. Narrow any rule that covers more than the user
agreed to. Check that the rules give compatible results for each input. Use READY
when the agreed outcome is clear and feasible. Use BLOCKED only for work
that still requires a decision or evidence to define a safe outcome.
Continue unaffected, previously authorized work without a second sign-off.

## Gotchas

- A free-text answer can settle a question without matching an option. If
  the user has said what success means, use it instead of asking for a date.
- A decision about one pair of inputs is not a policy for every pair.
  Keep the original condition even when summarizing several answers.
- An assistant's example or PR description is not a user decision. Keep
  illustrative cases labeled and assumptions separate from accepted rules.
- READY describes requirements, not permission to act. This skill does not
  edit files, publish tickets or start implementation.
