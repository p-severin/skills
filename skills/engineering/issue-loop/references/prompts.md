# Worker Rules, Cold Review Schema, and Handoff Template

Load this reference when tuning worker prompts, verifying cold-review JSON output, or adjusting the human-handoff comment format.

## 1. Minimalism and Codebase Discipline Contract

Passed verbatim to every `IMPLEMENT` and `REWORK` fresh session:

- Implement the smallest clean change that satisfies the ticket; avoid speculative abstractions and one-caller wrappers.
- Eliminate duplicated logic; reuse existing helpers or extract one focused helper.
- Respect file and folder boundaries; place code where similar responsibilities live.
- Write behavior tests against observable interfaces (return values, exit codes, persisted state, side effects); reject tests whose only check greps or regexes implementation source.
- Never disable, skip, or weaken lint rules, pre-commit hooks, or tests to get green.
- Touch only files required by the current ticket.

## 2. Two-Axis Cold Review

Two independent read-only sessions run in parallel against `git diff origin/<base>...HEAD` so one axis never masks the other:

- **Axis 1 — Standards**:
  1. Documented repo standards (`AGENTS.md`, `CLAUDE.md`, `GLOSSARY.md`, `STRATEGY.md`, `CODING_STANDARDS.md`, `CONTRIBUTING.md`) — hard blockers.
  2. Minimalism, duplication, and file/folder layout.
  3. Fowler smell baseline (repo standards always override baseline): `Mysterious Name`, `Duplicated Code`, `Feature Envy`, `Data Clumps`, `Primitive Obsession`, `Repeated Switches`, `Shotgun Surgery`, `Divergent Change`, `Speculative Generality`, `Message Chains`, `Middle Man`, `Refused Bequest`.
  4. Behavior-test discipline.
  5. Emit `lint_candidates` for mechanical issues that should become deterministic repo lint/test rules.
- **Axis 2 — Spec**:
  1. Every acceptance criterion, interface symbol, and constraint in the ticket is implemented.
  2. Zero unrequested scope creep or unrelated edits.
  3. Contract conflict or missing product decision -> `NEEDS_HUMAN` with explicit `human_questions`.

### Required JSON Verdict Block

Both reviewers must end their response with one fenced `json` block:

```json
{
  "verdict": "PASS | REWORK | NEEDS_HUMAN",
  "summary": "One-line verdict summary",
  "blocking_findings": [
    {
      "file": "path/to/file.py",
      "rule": "rule-or-smell-name",
      "detail": "Exact defect and required fix"
    }
  ],
  "human_questions": [
    "Exact product or contract question when verdict is NEEDS_HUMAN"
  ],
  "lint_candidates": [
    {
      "category": "short-slug",
      "suggested_rule": "Deterministic lint or check to add to the repository"
    }
  ]
}
```

Malformed or missing JSON is never treated as `PASS`; `parse_review_verdict()` converts it to `REWORK` with a `review-format` finding. A `PASS` from a reviewer that timed out or exited non-zero does not count either: it becomes `REWORK` with a `review-incomplete` finding, because the reviewer may have stopped before checking everything.

## 3. Parked Human-Handoff Comment Format

Posted on the GitHub issue whenever a ticket parks (`FAILED` or `NEEDS_HUMAN`). The HTML marker `<!-- issue-loop:parked -->` lets resume logic ignore bot comments and read only newer human replies.

```markdown
<!-- issue-loop:parked -->
### `issue-loop` paused at `<STATE>` (`<STATUS>`)

- **Branch:** `<branch>`
- **HEAD SHA:** `<sha>`
- **PR:** `<url or (not opened yet)>`
- **Attempts:** rework=<n>/<max>, rebase=<m>/<max>

#### What needs your decision or fix
- <exact human question or failing gate detail>

#### How to resume from this checkpoint
1. Reply in a comment on this issue with your decision (or push a fix commit to `<branch>`).
2. Swap labels: remove `needs-human` and re-add `ready-for-agent`.
3. Resume from checkpoint:
   ```bash
   python3 skills/engineering/issue-loop/scripts/issue_loop.py --repo <owner/repo> --resume --retry <N>
   ```
```
