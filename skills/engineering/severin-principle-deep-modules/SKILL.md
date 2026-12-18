---
name: severin-principle-deep-modules
description: "Use when Python callers must know file layouts, internal steps or call order to use a module."
disable-model-invocation: true
metadata:
  version: "1.0.0"
---

# Hide the details callers should not have to learn

## Goal

Give Python callers an operation they can use without knowing how the
module implements it. A change to a private detail should stay local.

## Scope

Choose what callers must know. Leave dependency construction to
dependency management. Simplicity decides whether a layer earns its
place at all.

## Decision rules

1. Read two call sites. Mark the details they repeat, such as a file
   layout or a required sequence of calls. Name one likely change.
2. Separate decisions callers own from mechanics they must get right.
   Keep the decisions visible. Move the mechanics behind one operation.
3. Return values callers can use directly. Returning a raw reader still
   makes every caller learn its column names and manage its lifetime.
4. Try the change you named. If callers still need edits, identify which
   detail escaped through an argument, result or exception.

## Avoid: each report knows the supplier's CSV format

```python
import csv


def total(path):
    with open(path, encoding="utf-8", newline="") as file:
        rows = csv.DictReader(file, delimiter=";")
        return sum(int(row["amount_cents"]) for row in rows)


def largest(path):
    with open(path, encoding="utf-8", newline="") as file:
        rows = csv.DictReader(file, delimiter=";")
        return max(int(row["amount_cents"]) for row in rows)
```

## Prefer: callers choose the calculation, the reader owns the format

```python
import csv
from pathlib import Path


def read_amounts_cents(path: Path) -> list[int]:
    with path.open(encoding="utf-8", newline="") as file:
        rows = csv.DictReader(file, delimiter=";")
        return [int(row["amount_cents"]) for row in rows]


def total(path: Path) -> int:
    return sum(read_amounts_cents(path))


def largest(path: Path) -> int:
    return max(read_amounts_cents(path))
```

## Gotchas

This reader assumes a bounded file. For large feeds, preserve streaming
and give the caller a way to close the stream early. Keep units visible:
the delimiter can change privately, but cents and dollars are different
contracts.

## Verify

Compare both reports on the same input. Change the delimiter and header
in a fixture. Update only the reader and rerun both reports unchanged.
Check empty input and malformed amounts against the existing contract.
