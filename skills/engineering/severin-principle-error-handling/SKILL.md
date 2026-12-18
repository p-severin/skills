---
name: severin-principle-error-handling
description: "Use when defining Python error contracts, translating exceptions or checking callers with ty."
disable-model-invocation: true
metadata:
  version: "1.0.0"
---

# Return expected outcomes, raise unexpected failures

## Goal

Make the Python signature tell callers which business outcomes to handle.
Preserve unexpected exceptions and their tracebacks.

## Scope

Decide which failures to return, raise or propagate and how callers
distinguish them. Leave placement of shared rules to boundaries and
recovery after partial writes to idempotency.

## Decision rules

1. List the decisions the caller must make. Return distinct values for
   those alternatives. Use an enum for reasons alone and frozen dataclasses
   for details. Keep messages out of the contract so callers never parse text.
2. Declare the smallest union each operation can return. When composing
   steps, include the errors you propagate, not every error in the app.
   Prefer native unions over introducing a Result library.
3. Catch only the exception that proves a known outcome, around only
   the call that can produce it. Let unrelated failures escape.
4. Trace every caller. Handle or return each rejection before the next
   side effect. Match explicit variants at the boundary. A catch-all
   hides future errors; use `typing.assert_never` for a runtime guard.

## Avoid: a database outage looks like a duplicate

```python
def register(name, insert):
    if not name.strip():
        return "Empty name"
    try:
        return insert(name.strip())
    except Exception:
        return "Name taken"
```

## Prefer: the contract names each business outcome

The storage adapter raises `DuplicateName` only for the name constraint,
not for every integrity error. The database enforces uniqueness.

```python
from collections.abc import Callable
from dataclasses import dataclass
from enum import Enum, auto


class DuplicateName(Exception):
    pass


class Rejection(Enum):
    EMPTY_NAME = auto()


@dataclass(frozen=True)
class NameTaken:
    name: str


RegistrationResult = int | Rejection | NameTaken


def register(name: str, insert: Callable[[str], int]) -> RegistrationResult:
    name = name.strip()
    if not name:
        return Rejection.EMPTY_NAME

    try:
        return insert(name)
    except DuplicateName:
        return NameTaken(name)


def report(result: RegistrationResult) -> str:
    match result:
        case int() as user_id:
            return f"Created user {user_id}"
        case Rejection.EMPTY_NAME:
            return "Enter a name"
        case NameTaken(name):
            return f"{name} is already taken"
```

## Gotchas

- `ty` checks matches, not discarded calls. Inspect bare calls and unused
  assignments. When removing a variant, search for stale handlers too.
- Returning a rejection does not undo a write. Validate first or arrange
  rollback before returning if the operation must be atomic.

## Verify

Test success, each rejection and a failing dependency. Check that a
rejection stops later work and an outage still raises. Run the affected
tests and `ty check --error non-exhaustive-match` (ty 1.5.0+).
For a project default, set `non-exhaustive-match = "error"` under
`[tool.ty.rules]` in `pyproject.toml`.

In a scratch copy, add a variant. Confirm that ty flags the missing
case and passes once you handle it.
