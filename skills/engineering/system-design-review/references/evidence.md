# Evidence

## Measurement boundary

Record the revision, source roots, tool versions and whether the working
tree differs from HEAD. `analyze.py` records all four.

Use the directory that contains importable packages as the source root:
`--source src` for a src layout, `--source .` for a flat one.

For a pull request, run the analyzer on the merge base and on the head
revision with the same source roots, each in its own `git worktree`
created outside the reviewed repository. Compare the two outputs.

## Additional checks

The bundled analyzer covers imports, cycles, fan-in, fan-out, public
definitions, complexity and Git co-change. Add a tool only to answer a
question the baseline cannot.

| Question | Tool |
|---|---|
| Do declared module boundaries hold? | Tach |
| Do declared import contracts hold? | Import Linter |
| Which definitions may be unused? | Vulture |
| Which static rules fail? | Ruff |
| Which type contracts fail? | ty |

Prefer the project's own configuration and pinned versions. If the
project has none, run the tool through `uvx` against a copy of the
repository so caches and generated files never land in it. Never install
packages into the project's environment.

Record each check with one status:

- `passed`: it ran and reported nothing.
- `failed`: it ran and reported violations.
- `unavailable`: it could not run or had no configuration. Repeat the
  reason in `limitations`.
- `excluded`: it does not answer a question in scope.

A missing Tach or Import Linter contract is `unavailable`. Absence of a
contract proves nothing about the boundary.

## Interpret measurements

Separate the observation from its interpretation.

| Observation | Question to investigate |
|---|---|
| Cyclic component | Which responsibility creates the reverse edge? |
| High fan-out | Which dependencies must this module understand? |
| High fan-in | Which change would break many consumers? |
| Concentrated complexity | Is the domain complex, or the code? |
| Repeated co-change | Which knowledge is duplicated across files? |
| Unused candidate | Does dynamic registration or reflection explain it? |

Use project thresholds first. Without them, investigate the top decile of
each metric in scope; below ten observations, inspect the maximum and
its nearest peer. A ranking chooses where to look. Read the source before
calling anything a finding.

## Review contract

Write one JSON document with this shape. Every value below is an example;
replace it with evidence from the reviewed system.

```json
{
  "schema_version": 1,
  "revision": "0123456789abcdef0123456789abcdef01234567",
  "scope": "Refund processing",
  "coverage": {
    "severin-principle-boundaries": {
      "status": "applied",
      "reason": "Callers coordinate the refund transition."
    }
  },
  "checks": {
    "tach": {
      "status": "unavailable",
      "reason": "No tach.toml in the repository."
    }
  },
  "limitations": ["No tach.toml in the repository."],
  "decisions": [
    {
      "id": "D1",
      "kind": "restructure",
      "plain": {
        "what_happens": "Three screens each decide on their own whether a refund succeeded.",
        "example": "The provider answers 'pending'. The shop shows 'refunded', the admin panel shows 'failed'.",
        "consequence": "Customers get wrong messages, and each new provider answer needs three fixes.",
        "worth_fixing": "Now. Customers already see contradictory messages."
      },
      "problem": "Three entry points implement the refund protocol.",
      "root_cause": "The payments module exposes provider steps.",
      "evidence": [
        {
          "source": "src/orders/refunds.py:42",
          "observation": "The caller interprets provider status codes."
        }
      ],
      "principles": ["severin-principle-boundaries"],
      "keep_current": "Every caller keeps provider knowledge.",
      "alternative": "Share a provider response parser.",
      "recommendation": "Expose payments.refund_payment().",
      "tradeoff": "Payments owns more state.",
      "critique": {
        "reviewer": "independent reviewer subagent",
        "objection": "A single call may hide pending refunds.",
        "response": "Return an explicit pending outcome."
      },
      "success": ["Only payments interprets provider status codes."]
    }
  ],
  "migration": [
    {
      "id": "M1",
      "decision": "D1",
      "after": [],
      "change": "Characterize current refund behavior with tests.",
      "verify": "Tests cover pending and completed refunds."
    }
  ]
}
```

Rules the validator enforces:

- `coverage` names every principle in `evidence.json`, each `applied` or
  `excluded` with a reason. Every principle a decision cites is
  `applied`.
- `kind` is `keep`, `refine`, `restructure` or `redesign`. Record a
  `keep` decision when the current design wins. A review with only
  `keep` decisions has no migration steps.
- Every non-`keep` decision has a `plain` explanation with all four
  fields. Read `visualization.md` for how to write them.
- Every non-`keep` decision has at least one migration step. Steps form
  a graph without cycles.
- Every analyzer error and every `unavailable` check reason appears in
  `limitations`.

An evidence `source` names a file and line, an analyzer field or a
recorded check.
