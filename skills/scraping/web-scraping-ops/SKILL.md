---
name: web-scraping-ops
description: "Use when a scraper already exists and the user wants a failing run diagnosed or a run audited before the data is trusted."
metadata:
  version: "1.1.1"
---
# Web Scraping Ops

## Goal

Judge one run from its evidence. For an existing scraper, repair only
the failed component and prove the repair on the same input.

Choose tools only from `../web-scraping-references/references/toolbox.md`
so diagnostics use the same tools as the crawl.

## Choose Path

- If the user asks whether to trust output, audit only. Report the verdict
  before proposing changes. A failed gate does not identify its cause.
- If the scraper fails or the user requests a repair, reproduce the
  failure and follow Diagnose and Fix.
- If the original source no longer carries the required data, append the
  failure to the handoff and route to scout. A selector cannot restore it.

## Audit a Run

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

**Done when** the report names the run, verdict, supporting counts,
affected fields and one next action.

## Diagnose and Fix

1. Reproduce on the smallest saved raw sample, failure payload, fixture, URL, or page that fails.
2. Compare expected vs actual: status, response body, rendered DOM, network calls, manifest row, parsed row, curated row, audit finding.
3. Classify the failure and load only the reference you need:
   - fetch failure: check status, DNS, TLS, retries and rate limits.
     If the transport is unverified, run
     `../web-scraping-references/scripts/probe_clients.py` with `--expect`.
     Follow `../web-scraping-references/references/legal-ethics.md` before
     using `--browsers` or proxies.
   - selector drift: `../web-scraping-references/references/data-sources.md`
   - API, pagination or auth drift: `../web-scraping-scout/references/discovery.md`
   - validation/schema drift: compare model, parsed output, and curated output
   - storage failure: `../web-scraping-references/references/storage-policy.md`
   - browser or proxy failure: `../web-scraping-references/references/anti-bot.md`
4. For scrapy-poet selector drift, follow the repair steps below.
   For other failures, change only the failing component.
5. Replay the failure before and after the change to prove the fix.

## Repair a scrapy-poet page object

Read `../scrapy-build/references/fixtures.md` and
`../scrapy-build/references/page-objects.md`. Keep the old fixture intact.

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

## Verify

Run the project's lint, type and fixture checks. Replay the failing case.
If replay cannot prove access, run a bounded live sample. Re-audit the
new output before trusting it.

**Done when** the fixture or regression test failed before the repair
and passes now. Record the command and result.

If the extraction method is dead, append failing evidence to
`recon/<target>/handoff.md` per
`../web-scraping-references/references/handoff.md`. Route the updated
report back to `web-scraping-scout`.

## Gotchas

- Never start a full recrawl to diagnose a single failure. Replay first.
- Keep raw samples unchanged. Edits destroy the evidence of a layout change.
- Zero errors can accompany an empty run. Apply the gates in order.
- Use `scripts/run_metrics.py` for fill rates. Manual counts can treat
  zero and false as missing.
- Hand-written fixtures hide transport changes. Capture through Scrapy.
