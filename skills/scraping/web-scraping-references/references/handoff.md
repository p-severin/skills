# Scout handoff

Write `recon/<target>/handoff.md`. Use each heading below exactly once.
Replace the prompts with evidence. Mark unknowns and add the next decision.
Save sanitized samples, HAR and probe output beside the report. Link them
by relative path. Remove secrets from payloads, headers and URLs.

```markdown
## Target
Scope, starting URLs, expected volume and freshness.
## Required fields
Names, meanings, types and required coverage.
## Source route per field
Source location, selector or payload path and verified coverage.
## Endpoints
Methods, URLs, payloads, headers and authorization requirements.
## Verified transport
Per domain, record client, profile, proxy type and probe evidence.
## Anti-bot vendor
Record observed signals or none observed.
## Pagination
Next links, cursors, caps and stopping condition.
## Conditional requests
ETag and Last-Modified availability per endpoint, yes or no.
## Sample URLs per page type
Include each layout and variant needed by fixture tests.
## Sample records
Relative paths to responses and example records.
## Legal notes
Robots and terms observations, data risks and approvals.
## Cost
Requests, bytes, estimated runtime and paid costs.
## Open decisions
Unresolved fields, constraints and next actions.
```

Append dated failures under Open decisions. Include the failing URL,
expected versus actual value, method tried and a link to redacted evidence.
Preserve the previous findings.
