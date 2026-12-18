---
name: severin-principle-dependency-management
description: "Use when Python code constructs a concrete dependency that callers need to replace or share."
disable-model-invocation: true
metadata:
  version: "1.0.0"
---

# Let the caller supply the dependency

## Goal

Replace a Python dependency without editing the operation that uses it
or patching module globals. Make it clear who closes the resource.

## Scope

Choose where to construct, share and release collaborators. Keep the
operation's decisions and the provider's internal API design separate.

## Decision rules

1. Identify a real substitution or lifetime problem. Keep a direct call
   for a stable, local helper that needs no setup.
2. Move construction to the caller that knows the configuration and
   lifetime. The creator closes owned resources, including on failure.
3. Pass the smallest useful capability. One operation usually needs
   a callable. Pass an object when several methods share state.
4. Use the project's existing wiring. A single substitution does not
   justify a registry or a dependency injection container.

## Avoid: a batch job opens its own SMTP connection

```python
from smtplib import SMTP


def deliver(messages):
    with SMTP("localhost") as smtp:
        for message in messages:
            smtp.send_message(message)
```

Even a test of delivery order needs a mail server or a patch.

## Prefer: pass the bound method and keep the connection outside

```python
from collections.abc import Callable, Iterable
from email.message import EmailMessage
from smtplib import SMTP


def deliver(
    messages: Iterable[EmailMessage],
    send: Callable[[EmailMessage], object],
) -> None:
    for message in messages:
        send(message)


def run(messages: Iterable[EmailMessage]) -> None:
    with SMTP("localhost") as smtp:
        deliver(messages, smtp.send_message)
```

Use `deliver(messages, sent.append)` in a test. Only `run` needs SMTP.

## Gotchas

The job still sends messages. Passing in a function changes who chooses
the sender, not whether delivery has side effects. A global service
locator hides that dependency again.

## Verify

Pass a list's `append` method and check the messages and order. Make
the sender raise on the second message. Confirm that the exception
escapes, the third message stays unsent and the owner closes the
connection. Test the real provider separately from the loop.
