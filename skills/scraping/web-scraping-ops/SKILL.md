---
name: web-scraping-ops
description: "Use when a scraper already exists and the user wants a failing run diagnosed or a run audited before the data is trusted."
metadata:
  version: "1.1.1"
---
# Web Scraping Ops

Use when a scraper already exists: after a run, before trusting data, or when it is failing or producing bad data. Do not build a new scraper here.

Choose tools only from `../web-scraping-references/references/toolbox.md`.
Local recommendations drift from the registry.

## Choose Path

- Output quality or data trust is the question: audit the run first, then debug only if the audit points to a fix.
- The scraper is failing to fetch or parse: diagnose from the smallest saved evidence. Prefer replay before live refetching.
- Do not re-run large crawls unless the user asks.

## Audit a Run

1. Locate run outputs: manifest, parsed, curated, audit, stats, raw samples, failures, logs.
2. Read `../web-scraping-references/references/quality-gates.md`.
3. Report run metadata: run ID, scraper version, schema version, start/end time, duration, source scope, output paths.
4. Check record counts, per-stage counts, status distribution, errors/failures, and approximate throughput.
5. Compute fill rate, unique count, duplicates, and the delta against a previous run with `python scripts/run_metrics.py`. Pass the parsed or curated JSONL, `--id-field` when records have a stable key, `--fields` for the required fields, and `--previous` when a prior good run exists. Report the script's JSON. Do not recompute those four numbers by hand.
6. Check type consistency, examples, suspicious constants, item schema and attrs validation, and sample good/bad records.
7. When `--previous` was passed, report `delta.records`, each `delta.fill_rate` entry, and `delta.duplicate_extra`, plus new errors and schema drift.
8. Pass `--stats stats.json --required '<QUALITY_REQUIRED_FIELDS as JSON>'`
   to the same command. Report its verdict. Deltas provide context only. Include the evidence and the next action.

## Diagnose and Fix

For unverified transports, run `../web-scraping-references/scripts/probe_clients.py`
with `uv run` and `--expect` on a representative URL. Record the first
passing transport. Include `--browsers` only with approval.

   For blocks, read `../web-scraping-references/references/anti-bot.md`.


1. Reproduce on the smallest saved raw sample, failure payload, fixture, URL, or page that fails.
2. Compare expected vs actual: status, response body, rendered DOM, network calls, manifest row, parsed row, curated row, audit finding.
3. Classify the failure and load only the reference you need:
   - fetch failure: status, timeout, retry exhaustion, DNS, TLS, proxy, rate limit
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

## Gotchas

- A hand-written fixture hides transport changes. Capture through Scrapy.

## Verify

Run project lint/type/test commands if present, replay the saved failure, then run the smallest live sample needed. Re-audit the new output before treating data as trusted.

If the extraction method is dead, append failing evidence to
`recon/<target>/handoff.md` per
`../web-scraping-references/references/handoff.md`. Route the updated
report back to `web-scraping-scout`.
