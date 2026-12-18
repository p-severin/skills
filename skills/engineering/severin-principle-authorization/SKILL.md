---
name: severin-principle-authorization
description: "Use when deciding whether an actor may perform an action on a specific resource in Python."
disable-model-invocation: true
metadata:
  version: "1.0.0"
---

# Check permission for the action on this resource

## Goal

Make the Python code answer "May this actor do this to this resource?"
A role in one workspace must not grant access to another.

## Scope

Own the rules for granting access. Authentication supplies the actor.
The caller decides how to present a denial.

## Decision rules

1. Write down who can do what, to which records. Include a denied
   case for someone with the right role on the wrong record.
2. Get identity and membership from trusted state. Load the resource
   before checking ownership. A client-supplied owner ID proves nothing.
3. Start with a named predicate per action. If role alone suffices,
   check the role. Add resource facts only when they change the decision.
4. Deny by default. Check the policy on the server before the effect,
   even when the UI hides the action.

## Avoid: an editor can delete any draft

```python
def can_delete(member, draft):
    return member.role in {"admin", "editor"}
```

Here admins manage their own workspace. Editors may delete only their
own drafts there. The role check misses both restrictions.

## Prefer: check the workspace before granting either permission

```python
from dataclasses import dataclass


@dataclass(frozen=True)
class Membership:
    user_id: int
    workspace_id: int
    role: str


@dataclass(frozen=True)
class Draft:
    workspace_id: int
    owner_id: int


def can_delete(member: Membership | None, draft: Draft) -> bool:
    if member is None or member.workspace_id != draft.workspace_id:
        return False

    return member.role == "admin" or (
        member.role == "editor" and member.user_id == draft.owner_id
    )
```

## Gotchas

A correct predicate cannot protect a write that skips it. Trace alternate
paths such as bulk deletion. If ownership can change between the check
and the write, enforce the condition in the write or lock the record.

## Verify

Test an admin in each workspace, an editor on their own and another
person's draft, missing membership and an unknown role. For every
denial, check that the stored draft survives the actual delete request.
