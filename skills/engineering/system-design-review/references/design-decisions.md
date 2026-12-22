# Choosing the target design

Start from the behavior the system must preserve. Describe the smallest
interface that lets a caller get that behavior without rebuilding the
protocol itself. Then compare it with the current interface.

## Keep

The current model expresses the required behavior, and every alternative
adds obligations without removing a demonstrated cost. Name the decision
worth preserving so a later review does not undo it.

## Refine

Responsibility sits in the right module and the public contract
expresses the behavior. Change the implementation, not the ownership.

## Restructure

The domain model is valid, but callers coordinate behavior another
module should own. Move the responsibility first; renaming or splitting
the code that implements it comes after.

## Redesign

The model prevents required behavior, or several components rebuild the
same invariant. Describe the replacement without keeping the current
module layout by default. Then list the behavior, data and interfaces
that must survive the transition.

## Compare alternatives

For each credible alternative, state:

- what a caller must know;
- which component enforces each invariant;
- which changes become local and which become more expensive;
- what must migrate, and which decisions are costly to reverse.

Choose the smallest change that removes the cause. A large diff is not
evidence against a design, and a cleaner diagram is not evidence for it.

## Example

Three entry points check refund eligibility, call a provider, interpret
its status and update payment state.

A shared status parser removes duplicated parsing, but each caller still
runs the refund protocol. That is a refinement of a symptom.

A payments-owned operation changes the contract:

```python
outcome = payments.refund_payment(payment_id)
```

It earns its cost when callers handle business outcomes without knowing
provider responses. Verify that a pending refund never produces a
completed receipt, a retry never refunds twice, and a provider change
touches no caller.
