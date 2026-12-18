---
name: severin-principle-type-safety
description: "Use when Python signatures let callers mix up values or lose type information that ty could check."
disable-model-invocation: true
metadata:
  version: "1.0.0"
---

# Make incorrect calls fail type checking

## Goal

Give Python callers signatures that let `ty` reject plausible mistakes
without changing the behavior of valid calls.

## Scope

Protect the use of already parsed values and interfaces. Leave input
validation to boundaries, valid states to domain modeling and exhaustive
error handling to the error contract.

## Decision rules

1. Start with a wrong call that passes today. If swapping two values
   changes the meaning but not the primitive type, distinguish them
   with `NewType`. If only argument order is confusing, consider
   keyword-only parameters first.
2. For a fixed vocabulary such as export formats, use
   `Literal["csv", "pdf"]` unless an existing schema already defines it.
3. Preserve relationships between inputs and outputs. A function taking
   `Sequence[T]` and returning one item returns `T`, not `Any`.
4. If callers need one behavior from unrelated implementations, describe
   just that behavior with a `Protocol`. Use a `Callable` for one function.

## Avoid: the wrong link still passes ty

```python
def ticket_path(event_id: int, ticket_id: int) -> str:
    return f"/events/{event_id}/tickets/{ticket_id}"


event = 7
ticket = 42
path = ticket_path(ticket, event)
```

The link points to ticket 7 at event 42. Both arguments are legal integers.

## Prefer: distinguish the values before they reach the call

```python
from typing import NewType

EventId = NewType("EventId", int)
TicketId = NewType("TicketId", int)


def ticket_path(event_id: EventId, ticket_id: TicketId) -> str:
    return f"/events/{event_id}/tickets/{ticket_id}"


event = EventId(7)
ticket = TicketId(42)
path = ticket_path(event, ticket)
```

## Gotchas

`NewType` does not validate or wrap the integer at runtime. Assign the
type where the value's identity is known. Rebranding a ticket ID as an
event ID at the call site hides the exact bug the type should expose.
Trace lost type information to its source before adding a cast or ignore.

## Verify

Run `ty check` on the valid call. Confirm the path is
`/events/7/tickets/42`. In a scratch copy, swap the arguments.
Expect `invalid-argument-type` for both. If the swap passes, find where
the distinct types became plain integers or `Any`.
