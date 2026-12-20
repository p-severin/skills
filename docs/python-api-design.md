# Which decisions should a Python call require?

Proposed scope for `severin-principle-api-design`: given an operation,
decide what the caller must supply, what omission means and how the
caller requests a different behavior. Judge the design by writing calls.

## A gap in the current principles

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

## Five talks, ranked for this decision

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
| Which choices must appear in this call? What does omission do? | Proposed `api-design` |
| Do the words predict the agreed behavior? | [naming][names] (PR #118) |
| Can the checker reject a plausible mix-up? | [type-safety][types] |
| Which states are legal? How do callers handle rejection? | [domain-modeling][domain] and [error-handling][errors], respectively |

Stop when each required argument represents a decision the caller must
make, each default has an agreed meaning, and the example calls produce
the intended results and effects. If no safe default exists, require a
choice. A shorter call alone is not evidence of a better API.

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
