---
name: severin-principle-boundaries
description: "Use when sharing Python business rules across HTTP, CLI or worker entry points."
disable-model-invocation: true
metadata:
  version: "1.0.0"
---

# Give each business decision one owner

## Goal

Changing one Python business rule should change every entry point.
The operation should run in a test without a request, terminal or worker.

## Scope

Decide where shared policy runs and where external formats enter or
leave the application. Leave state design to domain modeling and the
choice between returning and raising to error handling.

## Decision rules

1. Trace the same request through two entry points. Find the checks that
   must agree, such as who may publish. Put them in one operation.
2. Parse external input and authenticate at the edge. Pass the trusted
   identity and typed data to the operation, not a request or CLI context.
3. Return a domain outcome. Let each caller choose its own status,
   redirect, message or exit code. Keep one function if that suffices.

## Avoid: two copies of the publishing rule

```python
def post_publish(actor, draft):
    if not actor.is_editor or not draft.title.strip():
        return 403
    draft.published = True
    return 200


def cli_publish(actor, draft):
    if not actor.is_editor:
        return "Not allowed"
    draft.published = True
    return "Published"
```

An editor can publish a blank title through the CLI. The HTTP handler
also calls a missing title a permissions problem.

## Prefer: one decision, two presentations

```python
from dataclasses import dataclass
from enum import Enum, auto


@dataclass(frozen=True)
class Actor:
    is_editor: bool


@dataclass
class Draft:
    title: str
    published: bool = False


class Outcome(Enum):
    FORBIDDEN = auto()
    TITLE_REQUIRED = auto()
    PUBLISHED = auto()


def publish(actor: Actor, draft: Draft) -> Outcome:
    if not actor.is_editor:
        return Outcome.FORBIDDEN
    if not draft.title.strip():
        return Outcome.TITLE_REQUIRED

    draft.published = True
    return Outcome.PUBLISHED


def post_publish(actor: Actor, draft: Draft) -> int:
    match publish(actor, draft):
        case Outcome.FORBIDDEN:
            return 403
        case Outcome.TITLE_REQUIRED:
            return 422
        case Outcome.PUBLISHED:
            return 200


def cli_publish(actor: Actor, draft: Draft) -> str:
    match publish(actor, draft):
        case Outcome.FORBIDDEN:
            return "Not allowed"
        case Outcome.TITLE_REQUIRED:
            return "Enter a title"
        case Outcome.PUBLISHED:
            return "Published"
```

## Gotchas

An authenticated user can still lack permission. Derive the actor from
trusted state, not a client-supplied flag. Let the application's outer
exception handler record unexpected failures with their traceback.
Return a safe message rather than exposing internal exception text.

## Verify

Test the operation directly. Then run the same inputs through each
adapter with fresh state. Check both the response and the resulting
state. Only presentation may differ; a rejected draft stays unpublished.
