---
name: system-design-review
description: "Use when evaluating a Python system's architecture and deciding what to keep, restructure or redesign."
disable-model-invocation: true
metadata:
  version: "1.1.0"
---

# Review the system design

## Goal

Determine whether an existing Python system's design fits its
requirements. Use reproducible evidence to identify root causes, compare
alternatives and recommend a target design with a verifiable migration
plan.

## Ground rules

Stop at the recommendation. Do not change the reviewed code, its
configuration or its dependencies, and do not create tickets. Keep every
review artifact in a workspace outside the reviewed repository, so the
review cannot alter what it measures.

Set these variables before the first command:

```bash
SKILL_DIR=<directory containing this SKILL.md>
REPO=<root of the reviewed repository>
WORKSPACE=$(mktemp -d)
```

## 1. Establish scope

| Input | Starting point |
|---|---|
| Repository | Entry points and module dependencies |
| Module | Public operations, callers and dependencies |
| Business capability | One complete execution path |
| Pull request | Merge-base diff and the contracts it touches |

Follow dependencies beyond the starting point whenever a proposed change
would affect their behavior or ownership. A design that is locally clean
can still make the whole system worse.

Read requirements, tests, documentation and relevant Git history before
asking the user anything. Ask only when two plausible answers lead to
different designs. State your recommended answer and its consequence.

Done when you can name the behavior to preserve, its consumers, the
external constraints and the assumptions you could not resolve.

## 2. Establish the baseline

Run the bundled analyzer against the import roots of the repository:

```bash
uv run --script "$SKILL_DIR/scripts/analyze.py" \
  --repo "$REPO" --source src > "$WORKSPACE/evidence.json"
```

Pass `--source .` for a flat layout and repeat `--source` for several
roots. Exit code 1 means the evidence is incomplete; read `errors` and
carry them into the review instead of discarding the run.

Read `references/evidence.md` before running additional tools or turning
a measurement into a finding.

Trace one representative operation through its callers, decisions, state
changes, side effects and failure paths. Compare the runtime path with
the static dependency graph; the graph alone hides who decides what.

Done when every measurement has a source and every missing check has a
reason.

## 3. Reconstruct the current design

For each operation in scope, answer:

- Which module decides whether the operation is allowed?
- Which module owns the state transition?
- What must the caller know about the implementation?
- What else changes when this behavior changes?

Draw the current design before proposing a replacement. Separate external
requirements from implementation choices: preserve the first, question
the second.

Done when you can explain why each boundary exists, or name the
boundaries whose purpose stays unknown.

## 4. Apply principles in priority order

`evidence.json` lists every discovered `severin-principle-*` skill. Read
each one's Goal and Scope before ranking them.

Read `references/principles.md` for ranking, conflicts and coverage.
Read `references/delegation.md` before starting parallel investigations
or asking for criticism.

Apply first the principle that addresses the earliest design decision
behind the observed problems. Reassess the rest after every finding that
changes your picture of the system, because a fixed order reviews
symptoms of a cause you already found.

Done when every discovered principle is applied or excluded with a
concrete reason.

## 5. Challenge the design

Describe the design you would choose today if the existing code did not
exist. Then compare it with the current system.

```text
Does the current design satisfy its requirements?
├── Yes, and no recurring cost is demonstrated → keep
└── No, or a recurring cost is demonstrated
    ├── Ownership and model are right      → refine
    ├── Model is right, ownership is wrong → restructure
    └── Model prevents required behavior   → redesign
```

Read `references/design-decisions.md` before recommending a change to
ownership, contracts or the domain model.

Group symptoms by the decision that produced them. Diff size is not an
argument against a design: recommend a large redesign when a smaller
change only hides the cause.

Done when each recommendation explains why keeping the current design or
making a smaller change is not enough.

## 6. Challenge the recommendation

Give a reviewer who did not write the proposal the requirements, the
evidence, the current design, the proposal and the strongest rejected
alternative. Ask for a counterexample, a simpler solution or a new cost.

Reapply the affected principles to the proposed design. Record each
objection and your response, including objections that changed the
recommendation.

If no independent reviewer is available, mark the review incomplete.
Your own second pass is not independent criticism.

Done when every recommendation has faced an independent challenge and
every unresolved objection is visible.

## 7. Plan the migration

For each change, name:

- the behavior that must survive;
- the smallest step that can be verified on its own;
- its prerequisites;
- the test or measurement that would reveal a regression.

Order steps by dependency, not by file location. Prefer reversible steps
and name irreversible decisions before their prerequisites.

Done when the migration graph has no cycles and every step has a
verification method.

## 8. Validate and present

Write `$WORKSPACE/review.json` using the contract in
`references/evidence.md`, then run:

```bash
python3 "$SKILL_DIR/scripts/validate_review.py" \
  --evidence "$WORKSPACE/evidence.json" \
  --review "$WORKSPACE/review.json"
```

Fix every reported error and run it again until it prints no errors.

Read `references/visualization.md` and build the report. Lead with the
problems, not the redesign: a reader who does not yet see the problem
cannot judge the solution.

Give the report's visible text, without the code or `review.json`, to a
reader who has not seen the review. Ask what goes wrong, when, what it
costs and whether to fix it now. Rewrite every part the reader gets wrong
or cannot answer. You already know the code, so you cannot see which
sentence depends on it. If no such reader is available, tell the user
that the wording is untested.

Close with a chat message that gives the same four answers for each
problem, then the report link. Leave decision IDs, principle names and
validator results in the report.

Done when the reader answers all four questions correctly for every
non-`keep` decision.

## Bundled scripts

- `scripts/analyze.py` is the entry point. It combines
  `scripts/structure.py` (modules, public definitions, complexity),
  `scripts/dependencies.py` (import graph, cycles, fan-in and fan-out)
  and `scripts/history.py` (churn and co-change).
- `scripts/validate_review.py` checks `review.json`. It needs only the
  standard library.
- If you change any script or the contract in `references/evidence.md`,
  run `uv run --script scripts/test_system_design_review.py`.

## Gotchas

- A dependency cycle is a structural fact. Its business cost needs its
  own explanation.
- A public Python name is not necessarily a supported API. Check
  `__all__`, re-exports and real callers.
- A smaller module is not necessarily a deeper one. Compare what callers
  must know.
- A proposed design has no measured improvement until it exists. Label
  expected outcomes as predictions.
- A missing architecture contract is unavailable, never passed.
- A clean validator proves the review artifact is complete, not that the
  recommendation is right.
