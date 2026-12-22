---
name: web-scraping-ops
description: "Use when auditing a scraper run, diagnosing an unexplained failure or restoring previously working scraper behavior."
metadata:
  version: "1.2.1"
---

# Web Scraping Ops

## Goal

Assess one run or restore agreed behavior. Prove a repair by replaying
the same input that exposed the regression.

## When to use

For a trust question, audit only. Stop after the report. For a failure,
diagnose first. Change code only within the requested repair scope.

## Inputs

For an audit, collect the run ID, schema version, manifest, output,
stats and available raw samples. Use the runbook to locate them.
For a regression, establish expected behavior from a passing fixture,
previous run or agreed field definition. Ask when these disagree.

## Workflow

### Audit a run

1. Match the manifest, stats, output and raw evidence by run ID and
   schema version. Mixing stages changes record counts.
2. Read `../web-scraping-references/references/quality-gates.md`.
   Use the project's QUALITY_REQUIRED_FIELDS. Run `scripts/run_metrics.py`
   relative to this skill. Replace the sample paths and fields.

   ```sh
   python3 <skill-dir>/scripts/run_metrics.py records.jsonl --stats stats.json --required '{"name":null}' --id-field url
   ```

3. Compare stage totals, missing fields, duplicates, constants, status
   counts and validation errors. Inspect representative good and bad records.
   For web-poet, check the project’s attrs validators.
4. If a previous good run exists, use `--previous` to explain deltas.
   Keep the verdict independent of history. If evidence is missing, name
   it and withhold the verdict until the inputs match.
   The script returns a null `verdict` with `count_mismatch` when the stats
   and the records differ in count. Find the cause before you judge the run.

### Diagnose a failure

1. Reproduce the problem with the smallest saved input. Compare expected
   and actual values from the response through parsed and curated records.
   Locate the first stage where they differ.
2. Check the evidence before selecting a repair.
   - For a request failure, inspect status, DNS, credentials, TLS, retries,
     rate limits and [block evidence](../web-scraping-references/references/anti-bot.md).
     Reproduce the configured request. Send an unverified replacement
     transport to Scout.
   - For a missing field, check the [source](../web-scraping-references/references/data-sources.md)
     in the original response. If the same source still exposes the field,
     repair its selector. If the source disappeared, follow Boundaries.
   - For pagination or authentication failures, compare the current
     request with the verified handoff. Preserve the agreed endpoint.
   - For validation failures, compare the record with the agreed schema.
     A lower threshold would hide the regression.
   - For missing files, check the [storage policy](../web-scraping-references/references/storage-policy.md)
     and the runbook before attributing the failure to extraction.
3. For diagnosis alone, report the cause or missing evidence and stop.
   For a requested repair, change only the failing component. Use the
   steps below for a scrapy-poet page object.

### Repair a scrapy-poet page object

Read `../web-scraping-build/references/fixtures.md` and
`../web-scraping-build/references/page-objects.md`. Keep the old fixture intact.

1. Run `scrapy savefixture` for the failing URL to capture a separate case.
   If a processor raises on missing input, temporarily return null for
   that field. Capture again. A failed extraction can prevent fixture creation.
2. Check the raw response. Change only the affected selector and restore
   the processor. A cleaned response can omit attributes used by selectors.
3. Compare actual field values with the raw response and the old case.
   Save verified values in `output.json`. Replay all variants per field.
4. When both cases cover the same non-empty fields and parity passes,
   remove the superseded fixture in the same PR. Keep distinct variants.
   If a required field is missing, preserve both cases and report the gap.

### Verify the repair

Run the project's lint, type and fixture checks. Replay the failing case.
If replay cannot prove access, check [access rules](../web-scraping-references/references/legal-ethics.md)
before a bounded live sample.

## Outputs

Report the run ID, verdict or missing evidence, supporting counts,
affected fields and one next action. For repairs, include the failing
case, the change and the replay command with its result.

## Done when

An audit ties the verdict to matching inputs or names the evidence
needed to issue it. A diagnosis identifies the first failing stage or
a concrete blocker. The regression test fails before the repair and
passes afterwards. Audit the new output before trusting it.

## Boundaries

- If the source disappeared, append dated evidence under Open decisions
  in `recon/<target>/handoff.md` using the [contract](../web-scraping-references/references/handoff.md).
  Ask `web-scraping-scout` to verify a replacement.
- Give new fields, schema changes and verified replacement sources to
  `web-scraping-build`. Restore existing behavior only.
- Send image, schedule, runtime secret and alert faults to
  `web-scraping-deploy` with redacted logs and a reproduction command.

## Gotchas

- Never start a full recrawl to diagnose a single failure. Replay first.
- Keep raw samples unchanged. Edits destroy the evidence of a layout change.
- Zero errors can accompany an empty run. Apply the gates in order.
- Use `scripts/run_metrics.py` for fill rates. Manual counts can treat
  zero and false as missing.
- Hand-written fixtures hide transport changes. Capture through Scrapy.

## References

- Choose diagnostic tools from `../web-scraping-references/references/toolbox.md`.
- Use the [glossary](../web-scraping-references/references/glossary.md)
  to distinguish source coverage from output fill rate.
