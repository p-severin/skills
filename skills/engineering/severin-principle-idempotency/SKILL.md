---
name: severin-principle-idempotency
description: "Use when a Python operation can repeat after a timeout, restart or partial write."
disable-model-invocation: true
metadata:
  version: "1.0.0"
---

# Make retries converge on one result

## Goal

Repeating one logical Python operation after an interruption must leave
one intended effect. A different operation must still be able to succeed.

## Scope

Own the identity of an operation and how it recovers from partial work.
Leave retry schedules, error representation and response formats outside
this principle.

## Decision rules

1. Identify what makes two attempts the same operation. Use a stable key
   across attempts. Reject reuse with different inputs if the key alone
   does not identify the intended effect.
2. List the durable effects. At each interruption point, ask what the
   next attempt can observe. Resume missing work from durable state.
3. Enforce uniqueness at the write. Two workers can both pass a separate
   existence check. Return the original result when the write already won.
4. Commit related writes together. For external delivery, persist the
   delivery intent with the write and deduplicate again at the receiver.

## Avoid: every attempt issues another ticket

```python
import sqlite3


def issue_ticket(db: sqlite3.Connection, registration_id: int) -> int:
    with db:
        cursor = db.execute(
            "INSERT INTO tickets (registration_id) VALUES (?)",
            (registration_id,),
        )
        return cursor.lastrowid
```

Without a unique constraint, losing the first response creates a second
ticket on retry. Adding the constraint alone makes the retry fail.

## Prefer: return the same ticket after a lost response

Here one registration grants exactly one ticket. The function owns the
transaction on a SQLite connection with default transaction settings.

```sql
CREATE TABLE tickets (
    id INTEGER PRIMARY KEY,
    registration_id INTEGER NOT NULL UNIQUE
);
```

```python
import sqlite3


def issue_ticket(db: sqlite3.Connection, registration_id: int) -> int:
    with db:
        db.execute(
            """INSERT INTO tickets (registration_id) VALUES (?)
               ON CONFLICT (registration_id) DO NOTHING""",
            (registration_id,),
        )
        row = db.execute(
            "SELECT id FROM tickets WHERE registration_id = ?",
            (registration_id,),
        ).fetchone()
        return row[0]
```

## Gotchas

A ticket row proves issuance, not email delivery. Returning immediately
when the ticket exists can strand an unsent email. A database transaction
alone cannot guarantee exactly one delivery to an external service.

## Verify

Commit once, discard the response and reconnect. Repeat the same key.
Check the returned ID and count rows. Repeat with a different key and
expect a different ID. Where workers compete, test concurrent attempts.
For multi-step writes, interrupt after each step and retry.
