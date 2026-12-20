# What does a Python call promise?

Proposed scope for `severin-principle-api-design`: start with the
caller's goal. Write the call and the next line before choosing a
signature or [dividing the work into modules](python-module-design.md).
What can the caller still do with the input? What can they do with the
result? Apply this to a Python function, class or module used by other
code, not to an HTTP endpoint or a private implementation detail.

## One operation, two promises

A report needs the largest amounts first. The audit log still needs the
original order. Python's [`sorted`][sorted] and [`list.sort`][sort] use
the same ordering rules. Only one fits both requirements directly.

```python
amounts = [200, 100, 300]
report = sorted(amounts, reverse=True)
assert report == [300, 200, 100]
assert amounts == [200, 100, 300]  # The audit log can reuse this list.

result = amounts.sort(reverse=True)
assert result is None
assert amounts == [300, 200, 100]  # The original order is gone.
```

For a new API, decide whether to return a new value or change the caller's
object. Follow the [container convention][containers]: a method whose only
job is to rearrange items in place returns `None`. A method like `pop()`
has a specific item to return. Don't add both forms without two needs.
Even `sorted` consumes a one-shot iterator, so test the actual input type.

## Five more talks on Python APIs

These picks each settle a different choice at the call site. The checks
combine the speakers' examples with current Python documentation.

1. **Brett Slatkin, [How to Be More Effective with Functions][slatkin].**
   Make callers name an option when its position hides its meaning.
   In `sorted(iterable, /, *, key=None, reverse=False)`, `reverse=True`
   tells the reader what changes. The [Python tutorial][params] recommends
   `/` when the parameter name shouldn't become part of the API. Keep
   ordinary parameters flexible otherwise. Prefer explicit parameters for
   known options; reserve `**kwargs` for genuinely open sets or forwarding.
2. **Noam Elfanbaum, [Designing Pythonic APIs][elfanbaum].** Expose a
   simple value as `response.status_code`, without a getter. If its
   implementation changes, a property can preserve that syntax.
   [PEP 8][properties] cautions against expensive properties. A fresh
   network request deserves an explicit call such as `fetch_status()`.
3. **Luciano Ramalho, [Pythonic Objects][ramalho].** If one pass suffices,
   accept an iterable instead of forcing callers to build a list. For a
   collection that supports `for`, [return a fresh iterator][iter] from
   `__iter__`. Don't invent a traversal API. [Slatkin's second pass][twice]
   shows the converse: an [iterator][iterator] stays exhausted. For bounded
   results callers reuse, return a collection. For a stream, show one pass.
4. **Leigh Brenecki, [From Futons to Functions][brenecki].** If the caller
   owns a resource, support `with` so [cleanup][cleanup] runs even on
   early exit. If the operation owns it, close it inside. Check the
   [hidden query example][hidden]: reading an attribute in a loop can
   issue one network request per item.
5. **Raymond Hettinger, [API design: Lessons Learned][hettinger].**
   If callers already have two distinct input forms, consider an alternate
   constructor instead of making one signature guess the form.
   Compare `date(2026, 3, 5)` with [`date.fromisoformat("2026-03-05")`][date].
   Both construct the same date. Use a class method when construction
   belongs to the class, not for every external data format.

## Checks for a public API

- **Omission:** [Python evaluates defaults once][defaults]. Don't share
  mutable state between calls by accident. Use `None` for omission only
  if callers don't need to distinguish it from an explicit `None`.
- **Compatibility:** identify supported imports and calls first. [PEP 8][public]
  recommends documenting the public surface, declaring exports in `__all__`
  and marking internals with a leading underscore. As a checklist, borrow
  [PEP 387][compat] from Python itself: replay positional and keyword calls,
  checking results, effects and exceptions. Adding `/` or `*` to existing
  parameters can break working code.

## A second example: omission versus zero

[Deep modules](../skills/engineering/severin-principle-deep-modules/SKILL.md)
uses `read_amounts_cents(path)` to hide a supplier's CSV format. Both
reports need every amount. Now suppose a preview needs at most two.
The preview is hypothetical. The two reports already exist in the example.

```python
read_amounts_cents(path)           # All amounts, as before
read_amounts_cents(path, limit=2)  # First two amounts
read_amounts_cents(path, limit=0)  # No amounts
```

Compare two proposed signatures. Both hide the CSV format. Both accept
an integer limit. Both let the existing reports run unchanged.

```python
def read_amounts_cents(path: Path, *, limit: int = 0) -> list[int]: ...
def read_amounts_cents(path: Path, *, limit: int | None = None) -> list[int]: ...
```

If zero means "all", a preview with zero available rows gets the entire
report. For amounts `[100, 200, 300]`, the three calls should return
`[100, 200, 300]`, `[100, 200]` and `[]`. Only the second design can
express all three intentions with those calls. It treats `None` as no
limit. A truthiness check in the implementation would undo that choice.

No new option belongs in the original example until a caller needs it.

## Original five talks on caller choices

I ranked the talks by how directly their examples help choose between
valid Python calls. The links point to the relevant passages. The checks
below adapt the talks to this repository.

1. **Joshua Bloch, [How To Design A Good API and Why it Matters][bloch].**
   Write client code before implementation and keep using it as the design
   changes. Sketch the ordinary call and a real variation first. Keep both
   as examples that can become tests.
2. **Lynn Root, [The Design of Everyday APIs][root].** A queue user knows
   the message but may have no basis for choosing timeouts or retry counts.
   Give optional tuning a justified default. [Require opt-in][opt-in] when
   silently accepting an existing resource could surprise the caller.
3. **Sam Lazarus, [The craft of SwiftUI API design: Progressive disclosure][apple].**
   A simple text label and a custom view can both label a button. Compare
   the calls side by side. The custom case should add work only for the
   caller that needs it. If each combination needs a new mode, [try
   composing the choices][compose] before adding another mode.
4. **Dave Cheney, [Functional options for friendly APIs][cheney].** If zero
   selects port 8080, the caller cannot ask the OS to choose a free port.
   Check omission against meaningful explicit values. Python can often
   express that distinction with one keyword argument, without Go's
   functional options pattern.
5. **A. Jesse Jiryu Davis, [API Evolution the Right Way][davis].** A new
   parameter's default must preserve the old behavior for a compatible
   extension. [Adding `*` later][star] can break positional calls. Replay
   supported calls unchanged and compare results and effects, not just
   whether Python accepts them.

## How the principles work together

Use the question that remains open. These are user-invoked skills, not
an automatic sequence. The links below use the short form of each name.

| Question | Owner |
| --- | --- |
| Does this abstraction earn its place? | [simplicity][simple] |
| Which mechanics should the module hide? | [deep-modules][deep] |
| Who creates and closes the resource? | [dependency-management][deps] |
| How should a caller express the goal and use the result? | Proposed `api-design` |
| Which imports may other modules rely on? | Proposed `module-encapsulation` |
| Do the words predict the agreed behavior? | [naming][names] (PR #118) |
| Can the checker reject a plausible mix-up? | [type-safety][types] |
| Which states are legal? How do callers handle rejection? | [domain-modeling][domain] and [error-handling][errors], respectively |

For example, dependency management decides who closes a stream.
API design asks whether that caller can write `with` and stop early.
Type safety checks whether the declared return type supports that use.

Stop when the ordinary call and a real variation produce the intended
results and effects. Each required argument should represent a decision
the caller must make. If no safe default exists, require a choice.

[sorted]: https://docs.python.org/3/library/functions.html#sorted
[sort]: https://docs.python.org/3/library/stdtypes.html#list.sort
[containers]: https://docs.python.org/3/library/stdtypes.html
[slatkin]: https://youtu.be/WjJUPxKB164?t=654
[params]: https://docs.python.org/3/tutorial/controlflow.html#recap
[elfanbaum]: https://youtu.be/CrQQCa_AoWI?t=729
[properties]: https://peps.python.org/pep-0008/#designing-for-inheritance
[ramalho]: https://youtu.be/k55d3ZUF3ZQ?t=2075
[iter]: https://docs.python.org/3/reference/datamodel.html#object.__iter__
[twice]: https://youtu.be/WjJUPxKB164?t=1323
[iterator]: https://docs.python.org/3/glossary.html#term-iterator
[brenecki]: https://youtu.be/7uCPLMIyiVM?t=751
[cleanup]: https://docs.python.org/3/library/contextlib.html#contextlib.closing
[hidden]: https://youtu.be/7uCPLMIyiVM?t=1089
[hettinger]: https://youtu.be/heJuQWNdwJI?t=3815
[date]: https://docs.python.org/3/library/datetime.html#datetime.date.fromisoformat
[defaults]: https://docs.python.org/3/tutorial/controlflow.html#default-argument-values
[public]: https://peps.python.org/pep-0008/#public-and-internal-interfaces
[compat]: https://peps.python.org/pep-0387/#backwards-compatibility-rules
[deps]: ../skills/engineering/severin-principle-dependency-management/SKILL.md
[bloch]: https://youtu.be/aAb7hSCtvGw?t=897
[root]: https://youtu.be/GjTjMBrOZ1k?t=896
[opt-in]: https://youtu.be/GjTjMBrOZ1k?t=1589
[apple]: https://youtu.be/mLsZmnW0kTo?t=130
[compose]: https://youtu.be/mLsZmnW0kTo?t=788
[cheney]: https://youtu.be/24lFtGHWxAQ?t=286
[davis]: https://youtu.be/dqDnB6jKzcE?t=1276
[star]: https://youtu.be/dqDnB6jKzcE?t=1410
[simple]: ../skills/engineering/severin-principle-simplicity/SKILL.md
[deep]: ../skills/engineering/severin-principle-deep-modules/SKILL.md
[names]: https://github.com/p-severin/skills/pull/118
[types]: ../skills/engineering/severin-principle-type-safety/SKILL.md
[domain]: ../skills/engineering/severin-principle-domain-modeling/SKILL.md
[errors]: ../skills/engineering/severin-principle-error-handling/SKILL.md
