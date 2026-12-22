# Delegating analysis

## Decide what runs in parallel

Keep the first pass on the highest-ranked decision with the primary
agent. Its result often changes what the other investigations ask.

Run two investigations in parallel only when neither needs the other's
conclusion. Group principles that inspect the same operation or contract
into one investigation. Split investigations by independent
responsibility, not by principle: one agent per principle produces
competing refactors of the same code.

Skip delegation when the scope is one local decision.

## Investigation brief

Each investigator starts cold. Give it:

- the operation or boundary to inspect, with paths;
- the behavior that must survive;
- the relevant parts of `evidence.json` and the principle files;
- the one question the primary agent needs answered.

Ask for this result:

```text
Decision examined:
Observations (with file:line):
Interpretation:
Counterexample or confirming case:
Remaining uncertainty:
```

Investigators return evidence and alternatives. The primary agent owns
the target design.

## Independent criticism

Use a reviewer who did not write the proposal. Give it the requirements,
evidence, current design, proposal and strongest rejected alternative.

Ask it to establish whether:

1. a smaller change removes the same cause;
2. the proposal moves complexity into callers;
3. a required behavior becomes impossible;
4. the migration introduces a new failure mode;
5. keeping the current design costs less overall.

Require a concrete objection, or a list of the counterexamples it tried.
A bare approval does not count.

Record the reviewer, objection and response in `review.json`. If the
reviewer exposes a missing requirement, return to scope before comparing
alternatives again.
