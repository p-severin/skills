---
name: severin-principle-module-encapsulation
description: "Use when deciding which Python modules may depend on each other and which names callers may import."
disable-model-invocation: true
metadata:
  version: "1.0.0"
---

# Make supported imports explicit

## Goal

Let a caller find the supported operation without choosing among private
helpers. A private rename should leave outside callers untouched.

## Scope

Decide who may import what, and from where. API design decides how to
call the operation. Leave private mechanics to deep modules. Import rules
do not authorize users or decide where business rules run.

## Decision rules

1. Start at the consumer. Check documented imports, exports, examples,
   existing uses and repository rules before searching implementations.
   Distinguish promised paths from accidental uses.
2. Check direction first: may this consumer depend on that module?
   If yes, match the consumer, path and name against the import rules.
   A public name may be available to support but not to orders.
3. For each new export, name the outside use that requires it. Keep
   other names private. Prefer one documented path per operation.
   An existing public file works without a package-root re-export.
   Flag exports with no apparent consumer. Check external commitments
   before treating an unused export as private.
4. If the task lacks a supported path, show the missing call and its
   consumer. Revisit the interface or dependency direction before
   exporting a helper, importing internals or copying the logic.
5. Before removing a path, find its consumers. Migrate internal uses
   together. Preserve supported external paths until callers have a
   migration under the project's compatibility policy.

## Avoid: orders depends on the provider layout

```python
# shop/orders.py
from shop.payments._provider import send_refund
```

## Prefer: orders imports only the supported operation

```python
# shop/payments/__init__.py
from ._refunds import refund_payment

__all__ = ["refund_payment"]

# shop/orders.py
from shop.payments import refund_payment
```

Here orders needs to submit a refund. Keep the provider import inside
`_refunds.py`. The result's status and reference are public promises
even though orders does not need to import the result class.

## Gotchas

Python uses `__all__` for wildcard imports. An explicit import can still
reach a bound helper. Leading underscores signal intent, not access
control. A rule against private paths can miss an unlisted name at the
package root. Static checks can miss attribute access or dynamic imports.

## Verify

Run the supported import from a consumer. Rename a private helper in
an isolated copy, update its internal uses and rerun consumer tests.

For each claimed restriction, try a violation in isolation. For example:

- Direction: orders imports a database module it cannot depend on.
- Path: orders imports `send_refund` from `shop.payments._provider`.
- Name: orders imports a bound but unlisted helper from `shop.payments`.
- Consumer: a different module imports an operation reserved for orders.

Confirm the intended check rejects each violation, not just a missing
file. Report which restrictions CI enforces and which remain conventions.
