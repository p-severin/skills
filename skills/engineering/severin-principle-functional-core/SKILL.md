---
name: severin-principle-functional-core
description: "Use when testing a Python business calculation requires a clock, database or external service."
disable-model-invocation: true
metadata:
  version: "1.0.0"
---

# Compute the decision before performing the effect

## Goal

Test a Python business decision with ordinary values and assertions.
The same inputs must give the same result without I/O or hidden mutation.

## Scope

Separate calculation from effects inside an operation. Dependency
management decides who supplies a sender. This principle decides whether
the calculation needs a sender at all.

## Decision rules

1. Mark reads of time, randomness and external state. Mark writes and
   mutations. Identify the decision between those effects.
2. Read the facts outside the calculation. Pass a timestamp rather than
   a clock when the rule needs one instant.
3. Return the decision as data. Let the caller perform the effect.
   Keep a simple expression inline if no independent decision remains.
4. Preserve order and timing. If a later decision needs a write's result,
   compute the next decision after that write.

## Avoid: checking the deadline sends a reminder

```python
from datetime import datetime, timezone


def remind(invoice, send):
    if not invoice.paid and invoice.due_at <= datetime.now(timezone.utc):
        send(invoice.number)
```

Testing the exact deadline requires controlling the clock and observing
a sender. Passing in the sender alone does not solve the clock problem.

## Prefer: test the deadline without a clock or sender

```python
from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime, timezone


@dataclass(frozen=True)
class Invoice:
    number: str
    paid: bool
    due_at: datetime


def needs_reminder(invoice: Invoice, now: datetime) -> bool:
    return not invoice.paid and invoice.due_at <= now


def remind(invoice: Invoice, send: Callable[[str], None]) -> None:
    if needs_reminder(invoice, datetime.now(timezone.utc)):
        send(invoice.number)
```

## Gotchas

Use timezone-aware datetimes on both sides. A function that reads a
lazy database property still performs I/O. Pass the loaded facts instead.

## Verify

Call the decision just before, at and after the deadline, both paid and
unpaid. Repeat each case with the same inputs. Check the returned value
and unchanged inputs without patches. Test delivery separately.
