---
name: severin-principle-api-design
description: "Use when deciding how Python callers express a task and use the result of a function, class or module."
disable-model-invocation: true
metadata:
  version: "1.1.0"
---

# Write the call and the next line first

## Goal

Let each caller write its task with facts it already has and act on
the result without guessing what happened.

## Scope

Choose the Python call, its inputs, its result and observable effects.
Leave private mechanics to deep modules and import paths to module
encapsulation. HTTP routes are out of scope.

## Procedure

Walk these steps in order. Never write a signature before step 5,
because a signature written first pushes leftover work onto callers.

1. Read the module and its callers. Ask the owner only about intent,
   never about facts the code answers. Ask one question per message in
   the owner's words: commands and tasks they run, never internal
   names. The owner cannot judge code they do not know.
2. Agree on the purpose. Ask which entry points the owner uses; code
   nobody runs proves no need. Ask what the module must do without help,
   what it must not decide and which guarantees callers rely on. If the
   owner does not know, propose a purpose with evidence and wait. Test
   it on one input two modules could claim, such as who decides when a
   refund sends a receipt.
3. For each entry point, write three facts: the caller's goal, the
   values it already has and its next action with the result. Treat
   today's calls as evidence of needs, never as the design.
4. Run every current and proposed input through the input tree below.
   An input copied without its result is a guess.
5. Write the ideal call and the lines that use its result. Ideal means
   the caller passes only inputs that survived step 4, acts without a
   second request, and must know the fewest items in the cost table.
   Write a variation and a failure the caller really meets.
6. Write a second design for the same calls. Fill the cost table for
   today and both designs. Pick the design with fewer items. Reject any
   item the design adds unless the owner confirms a reason.
7. Check the result against the next action. If two outcomes need
   different actions, the result must distinguish them.
8. Match Python syntax to the effect, because syntax promises a cost.
   Attributes promise cheap facts; calls signal I/O. Show whether a
   collection can be iterated twice. Show cleanup on early exit for
   resources the caller owns.
9. For each current export, choose one: keep it if an ideal call uses
   it, remove it if none does, merge it if another export does the same
   job. Show one caller's code today and after for each removal.

If the owner is unavailable, write the purpose as an assumption and
mark each conclusion that depends on it.

## Input tree

```text
Does the input change a result some caller needs?
├── No → remove it
└── Yes
    ├── Only the module can pick a good value (e.g. concurrency)
    │   └── internal default
    ├── The caller knows the value and omission has one safe meaning
    │   └── keyword argument with that default
    ├── The caller knows the value, no safe default
    │   └── required argument; keyword if callers could swap it
    └── Unknown who needs it → ask the owner, with the caller as evidence
```

## Cost table

Each row is something the caller must know. Count items per caller.

| Caller must know | Today | Design A | Design B |
|---|---|---|---|
| arguments | | | |
| objects to set up | | | |
| calls in a required order | | | |
| cleanup | | | |
| result checks before the next action | | | |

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

Both callers know the amount. Neither needs a flag to request a
reference. Follow the project's error contract for rejections.

## Gotchas

A default of zero loses information when zero and omission mean
different things: a preview with `limit=0` needs no rows, not all rows.
Adding `*` to require keywords breaks existing positional calls.

## Verify

Quote the confirmed purpose and guarantees. Show the target public API
as code: signatures and one comment line per behavior. Show the filled
cost table. The owner cannot accept a verdict they cannot picture.

Define every name an example uses, or show where its value comes from.
An undefined variable turns the example into a guess.

Run each sketch and assert the next action, not just the return value.
For refunds, use a fake provider. Check one submission per call, the
exact amount and the reference. Only completion sends a receipt.

For an existing API, replay supported positional and keyword calls.
Compare results, exceptions and effects, including mutation. Report any
incompatible call with its migration.
