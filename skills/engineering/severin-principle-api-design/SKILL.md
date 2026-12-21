---
name: severin-principle-api-design
description: "Use when deciding how Python callers express a task and use the result of a function, class or module."
disable-model-invocation: true
metadata:
  version: "1.1.0"
---

# Write the call and the next line first

## Goal

Let callers express their intent with facts they have. Give them enough
information to take the next action without guessing what happened.

## Scope

Choose the Python call, its result and observable effects. Leave private
mechanics to deep modules and import paths to module encapsulation.
HTTP routes are out of scope.

## Agree on the purpose with the owner

Code shows what a module does today. Only its owner knows what it should
own. Without that answer, every export with a caller looks justified.
Finish these steps before judging any function.

1. Read the module and its callers first. Ask the owner only about
   intent, never about facts the code already answers.
2. Ask one question per message, in the owner's words. Name the
   commands and tasks they run, never internal module names, because
   the owner cannot judge code they do not know. First ask which entry
   points they use. Code nobody runs proves no need.
3. Ask which task an agent must complete in this module without help.
   Then ask what it must not decide. If the owner does not know,
   propose a purpose with evidence from the code and wait for
   confirmation. A question without a candidate stalls the design.
4. Ask which guarantees around the module must survive. For example,
   each command saves its result and each stage can be evaluated alone.
5. Restate the purpose in one sentence. Test it on one input that two
   modules could both claim. For refunds, ask whether the refund module
   or the caller decides when to send a receipt. Continue after the
   owner confirms the purpose.
6. For each entry point, write the caller's ideal code before any
   signature, and ask the owner to confirm it. A signature written
   first pushes leftover work onto callers. Derive operations from
   these calls, not from current exports. If a caller's code is longer
   than today, the design moved complexity instead of hiding it.
   Audit each current input before keeping it. Name the result it
   changes and who needs that change. Drop an input without one. Give
   an input an internal default when only the module can choose it
   well, such as concurrency. Ask the owner only about the rest.
7. Classify each export as inside, outside or duplicate. A caller
   proves a need, not that this module must meet it.
8. For each design, name the saved results it changes and who reads
   them. Reject a design that forces a rerun of an earlier command.
   When this rejects the owner's answer, show the rerun on one example:
   what changes, which saved file goes stale and which command must run
   again. Present the rest as candidates the owner can reject. Keep the
   purpose fixed, so that options differ in design, not in goals.

If the owner is unavailable, write the purpose as an assumption. Mark
each conclusion that depends on it.

## Decision rules

1. Before choosing a class or signature, name the caller's goal, inputs
   and next decision. For an existing API, treat supported calls as
   evidence of needs, not as the design.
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

Quote the confirmed purpose and guarantees. Show the target public API
as code: signatures and one comment line per behavior. For each removed
export, show one caller's code today and after. The owner cannot accept
a verdict they cannot picture.

For each caller, compare today and after in a table: arguments, setup
objects, calls in a required order, cleanup and result checks. Each one
is something the caller must know. Reject a design that adds any of
them without a reason the owner confirmed.

Define every name an example uses, or show where its value comes from.
An undefined variable turns the example into a guess.

Run each sketch and assert the next action, not just the return value.
For refunds, use a fake provider. Check one submission per call, the
exact amount and the reference. Only completion sends a receipt.

For an existing API, replay supported positional and keyword calls.
Compare results, exceptions and effects, including mutation. Report any
incompatible call with its migration rather than silently changing it.
