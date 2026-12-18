---
name: severin-principle-domain-modeling
description: "Use when Python models allow contradictory business states or store facts that can drift apart."
disable-model-invocation: true
metadata:
  version: "1.0.0"
---

# Model only valid states

## Goal

Make contradictory business states impossible to construct through the
model's public API. Give each independent fact one source of truth.

## Scope

Decide which facts can coexist and which data each state requires.
Leave call-site type errors to type safety and operation failures to
error handling.

## Decision rules

1. Write down one valid example per state and one forbidden combination.
   Check the business rule first: two independent flags may both be true.
2. For mutually exclusive labels, use an enum. When different states
   require different fields, give each its own frozen dataclass.
3. Derive a fact from its inputs if it must always agree with them.
   Keep a historical snapshot when later changes must not affect it.
4. Keep a plain field when a new class would rule out no invalid state.

## Avoid: the flags and their details can disagree

Here the venue treats admission and cancellation as mutually exclusive.
A used ticket must record a scan time. A cancellation needs a reason.

```python
from dataclasses import dataclass
from datetime import datetime


@dataclass
class Ticket:
    used: bool = False
    cancelled: bool = False
    scanned_at: datetime | None = None
    reason: str | None = None


ticket = Ticket(used=True, cancelled=True)
```

The constructor accepts two terminal states and neither required detail.

## Prefer: one state owns its data

```python
from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class Valid:
    pass


@dataclass(frozen=True)
class Used:
    scanned_at: datetime


@dataclass(frozen=True)
class Cancelled:
    reason: str


@dataclass(frozen=True)
class Ticket:
    state: Valid | Used | Cancelled

    @property
    def can_enter(self) -> bool:
        return isinstance(self.state, Valid)
```

## Gotchas

A type annotation does not validate raw input at runtime. A valid state
also says nothing about whether a transition into it was allowed.
If cancellation after admission is legal, preserve both facts instead
of forcing them into this union.

## Verify

Construct each valid state and check admission. Try constructing a used
ticket without a scan time. Confirm that the constructor rejects it and
that callers no longer maintain parallel flags.
