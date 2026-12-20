# Design a Python module from the caller's side

Proposal: add `severin-principle-api-design` and
`severin-principle-module-encapsulation`. Refine the existing
[deep-modules][deep] skill. Keep all three user-invoked.

```text
1. api-design            Write the call and its next use.
           ↕             Revise if a caller still coordinates private steps.
2. deep-modules          Decide what can change behind the call.
           ↓
3. module-encapsulation  Declare and check the supported imports.
```

This is a design sequence for new work, not a required pipeline.
For existing code, inspect actual consumers and supported imports first.
If a caller bypasses a good interface, start at step 3. If the interface
cannot express the caller's task, return to step 1 before banning the import.

Each section ranks five sources by how directly they inform the decision.
The proposed rules and refund examples are our synthesis. The talks link
to relevant passages in their English captions.

## 1. API design: what should a caller be able to write?

Start before choosing packages, classes or even a signature. Write the
caller's goal, the facts they have and the decision they make next.
For example, a returns screen needs a status. Support also needs a
reference for a partial refund. Both know the amount in cents.

```python
refund = refund_payment("p1", amount_cents=500)
show_status(refund.status)

refund = refund_payment("p2", amount_cents=700)
reply_to_customer(refund.status, refund.reference)
```

These calls are hypotheses, not a complete payment contract. In this
example, submitting a refund can leave it pending. Don't show "refunded"
just because the function returned. Sketch a rejection too: a caller
must not send a success receipt. [Error handling][errors] decides how to
represent the rejection. [Idempotency][retry] decides what identifies
a retry, not the argument list above.

**Stop** when the examples distinguish required choices from defaults
and show how callers consume results and observe effects. Use the
[Python API notes](python-api-design.md) for choices like keyword-only
options, properties, mutation and one-shot iterators.

1. Joshua Bloch, [How to Design a Good API][bloch]: write clients even
   before a detailed specification. Keep running them as the design evolves.
2. John DeNero, [Composing Programs][denero]: use rational numbers before
   choosing their representation. The examples reveal the operations needed.
3. Harry Percival and Bob Gregory, [Architecture Patterns with Python][cosmic]:
   the tests for `allocate` specify the changed quantity and the returned
   reference. No service class is required to express that operation.
4. Lynn Root, [The Design of Everyday APIs][root]: a queue user may know
   the message but have no basis for choosing retry and timeout settings.
5. Brett Slatkin, [How to Be More Effective with Functions][slatkin]:
   when a position obscures a number's role, a keyword can make it explicit.

## 2. Deep modules: which change should stay local?

Keep the existing skill's comparison of two callers and its private
change test. For a new design, use the client sketches above. Replace
"move the mechanics behind one operation" with "give each hidden
decision one owner." A single module can support several operations.

The refund amount belongs to the caller. Translating provider fields
belongs inside payments. If both callers have to translate a provider's
status, revise the result in step 1. If both callers can already use the
result, do not add a wrapper just to reduce the number of functions.

**Counterexample:** charging and refunding may share a gateway. Keep
them separate when callers intend different effects. A single
`process(..., refund=True)` exposes fewer names but adds a mode.
[Boundaries][boundaries] decides where shared eligibility rules run.
This step hides the mechanics, not the choice of business action.

**Stop** when a plausible private change leaves both callers unchanged.
In a small Python experiment, I changed a fake provider response from
`{"status": "pending", "id": ...}` to `{"queued": True, "ref": ...}`.
Only the fake and its translation changed. The same two caller functions
still returned `"pending"` and `("pending", "p2:700")`. This checked
the pending path, not rejection, retries or real money movement.
Changing what "pending" means would be a contract change.

1. David Parnas, [On the Criteria To Be Used in Decomposing Systems into Modules][parnas]:
   group code by the decisions that may change, not the processing stages.
2. John Ousterhout, [A Philosophy of Software Design, §6.5][ousterhout]:
   deleting a range saves callers a loop. Count the knowledge required,
   not the methods. More parameters can undo the benefit of fewer methods.
3. Joshua Bloch, [How to Design a Good API][split]: split an overloaded
   module, or combine modules when their separation leaks private details.
4. Noam Elfanbaum, [Designing Pythonic APIs][noam]: explicit HTTP verbs
   can share machinery without making callers infer the verb from the data.
5. Slava Pestov, [Design protocol interfaces in Swift][pestov]: callers
   need the element type, not the concrete lazy filter. Apply the distinction
   to Python results, not Swift's type system.

## 3. Module encapsulation: what may other modules depend on?

For each cross-module dependency, answer two questions. May `orders`
depend on `payments`? If so, which names may it import and from where?
Keep one documented route for each operation. Follow existing paths
where possible. A package root is an option, not a mandatory extra layer.

```python
# shop/payments/__init__.py
from ._refunds import refund_payment

__all__ = ["refund_payment"]

# shop/orders.py
from shop.payments import refund_payment
```

A helper found by search is not an invitation to import it. When the
public route lacks a capability, show the missing use case. Don't
automatically expand the exports or accept a new dependency.

**Stop** when a supported import works, a deliberate violation fails the
intended check and a private rename leaves consumers alone. If CI has no
such check, report the convention as unenforced.

1. Jan Bielecki, [Consistent importing][bielecki]: a public re-export
   can hide which platform-specific implementation runs.
2. [PEP 8][pep8]: distinguish supported imports from incidental names.
   Use leading underscores for internals and declare public names.
3. [Python's import statement][imports]: `__all__` controls wildcard
   imports. Explicit imports can still resolve other names.
4. Import Linter, [protected modules][protected] and [forbidden imports][forbidden]:
   restrict importers of a module and unwanted dependencies between modules.
5. Tach, [interfaces][tach]: restrict imported names even when the
   dependency itself is allowed. Check the [limits on dynamic references][faq].

### What the checks actually caught

I ran six isolated variants of `shop.orders` against the same toy package.
For this experiment only, `shop.payments` accidentally bound `send_refund`
at its root, but omitted it from `__all__`. Python ran all six variants.

- Import Linter 2.18: protect `shop.payments._provider` except for
  `shop.payments`; forbid direct imports of `shop.database` by `shop.orders`.
- Tach 0.35.3: allow `shop.orders` to depend only on `shop.payments`;
  expose only `refund_payment` from that module.

| Code in orders | Import Linter | Tach |
| --- | --- | --- |
| `from shop.payments import refund_payment` | Pass | Pass |
| `from shop.payments._provider import send_refund` | Fail | Fail |
| `from shop.payments import send_refund` | Pass | Fail |
| `from shop.database import save_payment` | Fail | Fail |
| `import shop.payments` then `shop.payments.send_refund` | Pass | Pass |
| `importlib.import_module("shop.payments._provider").send_refund` | Pass | Pass |

I then moved the helper import into `_refunds.py`, as in the proposed
layout. The public import still worked. Python now raised `ImportError`
for the accidental root import and `AttributeError` for the attribute
lookup. Direct and dynamic imports of the private file still worked.

Neither configuration enforces runtime access control. For recurring
violations, choose one check that catches the observed mistake and run
it in CI. If the tool has a separate export list, check it against the
supported imports.

[deep]: ../skills/engineering/severin-principle-deep-modules/SKILL.md
[errors]: ../skills/engineering/severin-principle-error-handling/SKILL.md
[retry]: ../skills/engineering/severin-principle-idempotency/SKILL.md
[bloch]: https://youtu.be/aAb7hSCtvGw?t=903
[denero]: https://www.composingprograms.com/pages/22-data-abstraction.html#example-rational-numbers
[cosmic]: https://www.cosmicpython.com/book/chapter_01_domain_model.html#_not_everything_has_to_be_an_object_a_domain_service_function
[root]: https://youtu.be/GjTjMBrOZ1k?t=896
[slatkin]: https://youtu.be/WjJUPxKB164?t=613
[bielecki]: https://youtu.be/POQC_F4wzSI?t=902
[pep8]: https://peps.python.org/pep-0008/#public-and-internal-interfaces
[imports]: https://docs.python.org/3/reference/simple_stmts.html#the-import-statement
[protected]: https://import-linter.readthedocs.io/en/stable/contract_types/protected/#protected-modules
[forbidden]: https://import-linter.readthedocs.io/en/stable/contract_types/forbidden/
[tach]: https://docs.gauge.sh/usage/interfaces/#how-does-it-work
[faq]: https://docs.gauge.sh/usage/faq/#can-you-catch-dynamic-references
[boundaries]: ../skills/engineering/severin-principle-boundaries/SKILL.md
[parnas]: https://www.cs.tufts.edu/comp/150FP/archive/david-parnas/criteria.pdf#page=3
[ousterhout]: https://web.stanford.edu/~ouster/cgi-bin/aposd2ndEdExtract.pdf#page=8
[split]: https://youtu.be/aAb7hSCtvGw?t=1443
[noam]: https://youtu.be/CrQQCa_AoWI?t=519
[pestov]: https://developer.apple.com/videos/play/wwdc2022/110353/?time=595
