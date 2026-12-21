---
name: severin-principle-naming
description: "Use when choosing or changing Python names to express intent and observable behavior."
disable-model-invocation: true
metadata:
  version: "1.0.0"
---

# Name things by intent

## Goal

Choose the shortest honest name that communicates intent in its actual
context. A reader should predict the value's role or the operation's
observable behavior from its use.

## Scope

Name Python variables, parameters, constants, attributes, properties,
enum members, functions, methods, classes, scripts, modules and packages.
Keep behavior and supported public contracts intact. Flag problems with
types, error handling or responsibilities separately from the rename.

## Naming workflow

1. **Understand the behavior.** Trace a real use through the implementation
   and tests. Identify the result, failure paths and effects, including
   what happens on a miss. For new code, use the requested contract.
2. **Establish the vocabulary.** Check the project's glossary and nearby
   names for the same concept. Resolve conflicting terms before editing.
3. **Choose a candidate.** Describe the role or operation in plain words.
   Read each matching reference below. Use the rules to shorten that
   description without losing distinctions that matter to callers.
4. **Read it in context.** Run the word removal test under Verify at
   the definition and each distinct use. Include imports, receivers,
   keyword arguments and conditions. Keep the original on a tie.
5. **Verify the contract.** Before renaming, identify every consumer that
   relies on the spelling. After editing, run the checks under Verify.

Read all matching references, including for mixed changes:

- For functions, methods, commands or predicates (including boolean
  properties), read [operations](references/operations.md).
- For values, parameters, fields, constants, enum members, collections
  or units, read [values](references/values.md).
- For classes, scripts, modules, packages, conflicting terms or a name
  that needs several unrelated verbs, read [design](references/design.md).

## Decision rules

### 1. Name intent, not implementation

If the storage changes, will the name still hold? Prefer
`save_preferences` to `update_config_file` when the caller wants saved
preferences. Keep `PostgresUserRepository` when choosing the backend
is the caller's job.

### 2. Keep names honest and complete

Read the least common path. If a lookup creates the missing record,
`get_user` hides a write. Use `get_or_create_user`. Include effects
a caller would not expect, not every internal step.

### 3. Refine names as understanding improves

When behavior changes or a test reveals a missed case, describe the
whole operation again. Use a long literal name to expose hidden work
before choosing the final name. See the invoice example in the design
reference when the description spans multiple responsibilities.

### 4. Remove redundant context

Read the whole expression. `invoice.number` says as much as
`invoice.invoice_number`. Keep a qualifier when removing it would
hide which number the caller receives, such as `invoice.order_number`.

### 5. Match name length to scope

Read the use farthest from the definition. A loop index can be `i`
when both fit on adjacent lines. A shared limit needs its subject and
unit, such as `DEFAULT_PAYMENT_TIMEOUT_SECONDS`.

### 6. Name values by their role

What does the annotation leave out? Two `User` parameters named
`sender` and `recipient` explain direction. `user1` and `user2` do not.
Use `users` if no narrower role applies.

### 7. Make verbs predict behavior

Compare the verb with the return type, absence policy and side effects.
If the function only queues work, choose `enqueue_notification` over
`send_notification`. Rename the operation, not its error policy.

### 8. Write predicates as natural sentences

Read the condition aloud. Use `is_` for state, `has_` for possession,
`can_` for capability or permission and `should_` for a decision.
Check both truth values before removing a double negative.

### 9. Make units and time semantics explicit

Trace a raw number to its producer or consumer. Use `timeout_ms` only
after confirming milliseconds. If `timedelta` carries the unit, use
`timeout`. Distinguish an instant, a calendar date and a duration.

### 10. Use one term per domain concept

If the product calls it a booking, prefer `cancel_booking` alongside
`create_booking`. Preserve `Reservation` if it denotes a different
commitment. If evidence conflicts, propose a distinction and ask the
user to confirm it before merging terms.

### 11. Preserve natural counterparts

Can a reader predict the other operation? Pair `open` with `close`
when they control the same resource. Keep `release` if it returns
a resource to a pool without closing it.

### 12. Treat naming difficulty as a design signal

If `PaymentManager` resists a precise name, list its responsibilities.
If they are unrelated, report them. Replacing `Manager` with `Service`
leaves the reader with the same problem. Keep the structure unchanged.

## Resolving conflicting conventions

Preserve public contracts first. Then prioritize truthful behavior,
established domain terms, consistent project usage and finally brevity.
If the public name misleads, report the mismatch and propose a migration
instead of breaking existing callers.

| Choice | Default |
| --- | --- |
| Short or long | Keep the shortest name that preserves meaning. |
| Abbreviation or full word | Use full words except for familiar abbreviations. |
| `id` or `identifier` | Use `id`. |
| `i` or `index` | Use `i` in an obvious short loop. |
| Technical type | Omit what the annotation already says. |
| Unit | Include it unless the type conveys it. |
| Domain or mechanism | Name the domain unless the mechanism is the subject. |
| Clarity or brevity | Keep the word that prevents a wrong reading. |
| Local or proposed convention | Keep a consistent local meaning. |

## Avoid: the reader must inspect the loop

This internal helper serves a reminder job. The job defines inactive
users as unblocked users whose last login exceeds the given age.

```python
from datetime import datetime, timedelta


def process(data: list[User], dt: datetime, timeout: int) -> list[User]:
    result = []
    for u in data:
        if not u.is_blocked:
            if dt - u.last_login_at > timedelta(days=timeout):
                result.append(u)
    return result
```

## Prefer: name the selection and its unit

```python
from datetime import datetime, timedelta


def list_inactive_users(
    users: list[User],
    now: datetime,
    inactivity_days: int,
) -> list[User]:
    inactive_users = []
    for user in users:
        if not user.is_blocked:
            if now - user.last_login_at > timedelta(days=inactivity_days):
                inactive_users.append(user)
    return inactive_users
```

Here `list_` promises a collection. In a project where `find_` means
one optional result, `find_inactive_users` would break that convention.
If blocked users also count as inactive, use a name that conveys the
narrower selection, such as `list_inactive_reminder_candidates`.

## Gotchas

- Python callers can depend on parameter names through keyword arguments.
  Search beyond direct calls for `**kwargs`, imports, overrides, mock
  targets, string lookups and serialized field names.
- A negative name can encode a real state. Renaming `is_blocked` to
  `is_active` assumes two states are exact opposites. Check the model.
- A number alone cannot establish its unit. If producers and consumers
  disagree, show the conflict and ask before choosing a suffix.

## Verify

### Before editing: word removal test

Read the proposed name in context without the body. Predict the value's
role and units or the operation's result, missing case and effects.
Check those predictions against the implementation. Fix any mismatch first.

1. Remove one word. Read the shorter expression at every distinct use.
2. If any reading becomes ambiguous, misleading or unnatural, restore
   the word and test the next one. Keep established domain terms intact.
3. If all readings preserve the same meaning, keep the shorter name
   and restart the test. Stop when no word can go without a loss.

For an integer amount in cents, remove the repeated owner first:

```text
order.order_total_cents   The receiver already says "order".
order.total_cents         Keep the unit. An integer alone cannot show it.
order.total               Too short: a caller could assume dollars.
```

Now check another use. A function that compares `order_total_cents`
with `refund_total_cents` needs both qualifiers. Without the receiver,
`total_cents` no longer tells the reader which amount it represents.

### After editing: check behavior

Search for old spellings and account for every remaining use. Check the
diff for changes beyond names. Run affected tests and the project's type
checker. Compare success, failure and side effects before and after.
For the reminder job, test blocked users and logins just below, exactly
at and just above the threshold. Preserve order and the strict comparison.
