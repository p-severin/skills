---
name: severin-principle-api-design
description: "Use when deciding how Python callers express a task and use the result of a function, class or module."
disable-model-invocation: true
metadata:
  version: "1.0.0"
---

# Write the call and the next line first

## Goal

Let callers express their intent with facts they have. Give them enough
information to take the next action without guessing what happened.

## Scope

Choose the Python call, its result and observable effects. Leave private
mechanics to deep modules and import paths to module encapsulation.
HTTP routes are out of scope.

## Decision rules

1. Before choosing a class or signature, name the caller's goal, inputs
   and next decision. For an existing API, start with supported calls.
2. Write the ideal call and its next use. Try a real variation and a
   failure. Mark assumptions if no callers exist yet. A hypothetical
   variation is a test of the design, not a reason to add an option.
3. Compare two ways to write those examples. Reject a design if a caller
   must invent an input, guess a unit or make another request to learn
   something the operation already knows.
4. Require choices only the caller can make. Name ambiguous options with
   keywords. Default an option only when omission has a safe meaning.
   Keep extra work with the caller that needs the variation.
5. Match Python syntax to the effect. Use attributes for cheap facts and
   explicit calls for I/O. For collections, show whether the caller can
   reuse the input and iterate the result twice. If order or duplicates
   affect the next step, test an input that exposes the difference.
   For caller-owned resources, show cleanup on early exit.

## Avoid: a successful submission looks like a completed refund

```python
if refund_payment("p1", 500):
    send_receipt("p1")
```

A boolean cannot distinguish pending from completed. Support also needs
the reference. Neither caller should have to look up the refund again.

## Prefer: both callers can act on the same result

```python
refund = refund_payment("p1", amount_cents=500)
show_status(refund.status)
if refund.status == "completed":
    send_receipt("p1")

refund = refund_payment("p2", amount_cents=700)
reply_to_customer(refund.status, refund.reference)
```

Both callers know the amount. Neither needs a flag to request a reference.
Here each submission has a reference, even if the provider rejects it.
Follow the project's error contract for how callers receive a rejection.

## Gotchas

A default of zero loses information when zero and omission mean different
things. For example, a preview with `limit=0` needs no rows, not all rows.
Adding `*` to require keywords can break existing positional calls.

## Verify

Run each sketch and assert the next action, not just the return value.
For refunds, use a fake provider. Check one submission per call, the
exact amount and the reference. Only completion sends a receipt.

For an existing API, replay supported positional and keyword calls.
Compare results, exceptions and effects, including mutation. Report any
incompatible call with its migration rather than silently changing it.
