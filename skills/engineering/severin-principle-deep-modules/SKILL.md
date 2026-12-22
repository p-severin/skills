---
name: severin-principle-deep-modules
description: "Use when deciding which implementation details a Python module should hide so callers survive a private change."
disable-model-invocation: true
metadata:
  version: "1.1.0"
---

# Keep a private change inside one module

## Goal

Give each changeable implementation decision one owner. Measure depth
by what callers no longer need to know, not by the number of methods.

## Scope

Choose what the module hides. API design supplies the intended calls.
Leave import paths to module encapsulation, shared business rules to
boundaries and provider construction to dependency management.

## Decision rules

1. Compare two callers or sketch their intended uses. With one caller,
   trace it end to end. Name a plausible private change, such as a new
   provider format. List every place that would need an edit and
   every saved result it makes stale. Reject a placement that forces a
   rerun of an earlier command. Show the rerun on one example: what
   changes, which saved file goes stale and which command runs again.
2. Keep caller decisions visible. Group the knowledge needed to handle
   the change, including required setup, call order and cleanup. One
   module can own that knowledge across several operations.
3. Return values callers can use directly. If they still decode fields,
   coordinate steps or catch provider errors, revisit the call and result.
4. Try the change. If it already stays local, keep the design. A wrapper
   that forwards the same arguments and raw result hides nothing.

## Avoid: two callers know the provider's response format

```python
def returns_screen():
    row = send_refund("p1", 500)
    return row["status"]


def support_reply():
    row = send_refund("p2", 700)
    return row["status"], row["id"]
```

## Prefer: payments owns the translation

```python
from dataclasses import dataclass


@dataclass(frozen=True)
class Refund:
    status: str
    reference: str


def refund_payment(payment_id: str, *, amount_cents: int) -> Refund:
    row = send_refund(payment_id, amount_cents)
    return Refund(status=row["status"], reference=row["id"])


def returns_screen():
    return refund_payment("p1", amount_cents=500).status


def support_reply():
    refund = refund_payment("p2", amount_cents=700)
    return refund.status, refund.reference
```

The provider initially uses the application's status vocabulary.
The callers choose the amount and presentation. Payments owns the
provider keys and any future status translation.

## Gotchas

Charging and refunding share a provider, not an intent. Keep both
operations instead of hiding the choice in `process(..., refund=True)`.
Preserve observable costs: replacing a stream with a list can exhaust
memory even if it simplifies the call.

## Verify

Show which files changed and rerun the original callers unchanged.
For refunds, use a fake. Change a pending response from
`{"status": "pending", "id": "r1"}` to `{"queued": True, "ref": "r1"}`.
Update only the translation in payments. Assert the same status,
reference and submissions. Check other statuses separately:
`queued=False` alone does not prove completion. A change to what
pending means requires revisiting the contract.
