# Applying principles

## Discover

`analyze.py` lists every `severin-principle-*` directory next to this
skill. Read each listed SKILL.md as review criteria. Use the discovered
list, not a fixed one, so a newly installed principle joins the next
review without changing this skill.

## Rank

For each principle, name the design decision it could change, then order
them:

1. Decisions that decide whether required behavior can be expressed at
   all (domain model, state representation).
2. Decisions about ownership or dependency direction across modules.
3. Decisions that change a public contract.
4. Decisions local to one implementation.

Within one level, inspect first the decision with more independent
consumers. Re-rank after any finding that invalidates an earlier
assumption: a wrong model makes most local findings symptoms.

## Combine

When two principles point at the same cause, record one decision and
cite both principles.

When their recommendations conflict, describe the consequence of each.
Choose the one that preserves required behavior while spreading less
knowledge across callers. If the choice depends on an unknown
requirement, ask the user.

## Record coverage

For each discovered principle, record:

- `applied`: the decision it helped assess, even if it found no defect;
- `excluded`: the scope boundary or requirement that makes it
  irrelevant.

Record what the current design gets right. A principle that confirms a
boundary is evidence for a `keep` decision.

Organize the report around decisions, not principles. Fourteen principle
sections hide the one cause behind them.
