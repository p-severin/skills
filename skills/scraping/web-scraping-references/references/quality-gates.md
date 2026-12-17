# Quality Gates

Use [fill rate](glossary.md#field-metrics) for run output. Source coverage
alone cannot establish a verdict.

## Basic Audit Minimum

Every meaningful run audit should report:

- total records and per-stage counts when available
- required field fill rates
- duplicate rate and key stability
- type/model validation errors
- suspicious constants or all-empty/all-zero values
- sample good and bad records
- fetch/parser failure counts
- status/error distribution when manifest exists
- run duration and approximate throughput
- run-to-run deltas when a previous good run exists

## Verdict

Use [the shared function](../scripts/verdict.py) for audits and monitors.
Evaluate in order. Never use historical deltas to decide trust.

1. Blocked if item count is zero or `finish_reason` differs from `finished`.
2. Suspicious if logged errors exceed 5% of downloader requests, any
   `blocked/<vendor>` count is positive, or any required field falls
   below its minimum. Missing required rates count as zero.
3. Otherwise trusted.

Set `QUALITY_REQUIRED_FIELDS` to a map of field names to minimum fractions.
A null minimum uses 0.95. Empty strings, whitespace, empty containers and
nulls are missing. Zero and false are present. Check the same record stage
and schema in each consumer. Use the actual counts before rounding.

Inspect examples, repeated values and type errors against the item schema.
Use attrs validators for web-poet. Trace failures to the first affected
stage and retain a reproducible raw sample. Report anomalies separately.
