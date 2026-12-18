---
name: severin-principle-control-flow
description: "Use when simplifying Python branches and loops without changing which operations run or in what order."
disable-model-invocation: true
metadata:
  version: "1.0.0"
---

# Keep the main path straight

## Goal

Make a Python operation readable in execution order. Preserve its return
values, exceptions and the order of observable effects.

## Scope

Change the order in which the reader encounters branches, not the
business rules or their evaluation order. Keep the existing results,
exceptions and retry behavior.

## Decision rules

1. Trace one normal input and each path that skips work. Mark which
   checks protect a write, notification or expensive call.
2. If a condition ends the function, return early. If it only skips one
   item, use `continue`. Drop an `else` after a terminating branch.
3. Keep the remaining steps together in execution order. Name a compound
   predicate when it expresses a business rule. Leave a simple check inline.
4. Keep an `if/else` when both branches produce a value used later.
   Flattening a genuine choice can duplicate the shared work.

## Avoid: the main work sits inside three branches

```python
def send_updates(addresses, enabled, blocked, send):
    sent = 0
    if enabled:
        for address in addresses:
            if address.strip():
                if address.strip() not in blocked:
                    send(address.strip())
                    sent += 1
        return sent
    else:
        return 0
```

## Prefer: each guard says how much work to skip

```python
from collections.abc import Callable, Iterable


def send_updates(
    addresses: Iterable[str],
    enabled: bool,
    blocked: set[str],
    send: Callable[[str], None],
) -> int:
    if not enabled:
        return 0

    sent = 0
    for raw in addresses:
        address = raw.strip()
        if not address or address in blocked:
            continue

        send(address)
        sent += 1

    return sent
```

Disabling delivery skips the whole batch. A blocked address skips only
that recipient. Counting happens after the send succeeds.

## Gotchas

A guard can change behavior if it moves a call ahead of a permission
check or consumes a generator early. Preserve short-circuit evaluation.
Keep cleanup in a context manager or `finally` across early exits.

## Verify

Run both versions against the same cases. Compare results and the order
of calls. Include a skipped item followed by a valid item, an empty
batch, disabled delivery and a send that raises. Check that the disabled
path never reads the iterable and a failed send stops the batch.
