# Scraping lifecycle

| Skill | Question | Artifact |
|---|---|---|
| web-scraping-scout | Where is each field and what does access cost? | [Handoff](handoff.md) or one-off script |
| scrapy-build | How do we build or extend a tested crawler? | Project, lock and fixture tests |
| scrapy-deploy | How does the project run unattended? | Image, schedule, monitors and runbook |
| web-scraping-ops | Can we trust this run? | Verdict, evidence and targeted repair |
| web-scraping-references | Which shared rule applies? | Contract or shared script |

Start new targets in scout. Send the handoff to build and the tested
project to deploy. Pass the runbook, outputs and stats to ops.
For broken crawlers, start in ops. Repair against build fixtures.
If the source disappears, append failing evidence to the handoff for scout.
Load shared references by path at the decision that needs them.

## Choose a route

- Recurring scrape: use Scrapy so build and ops can replay fixtures.
- Single run: use [scout's one-off recipe](../../web-scraping-scout/references/one-off.md).
- If an interaction-heavy site exceeds Scrapy's scope, stop and ask the user.
  There is no Crawlee workflow.

## Data Stages

- Raw: source responses, HTML, API JSON, screenshots, or failure payloads saved for inspection or replay.
- Parsed: direct extracted records from source structure; may still be messy or source-shaped.
- Curated: validated, normalized, stable downstream dataset with schema version and stable IDs.
- Manifest: per-run and per-source metadata: URL, status, timestamps, hashes, run ID, scraper version, errors.
- Audit: quality report for a run: counts, validation, duplicates, fill rates, suspicious constants, deltas, recommendations.

## Defaults

- Feasibility: minimal manifest, sample parsed output, basic audit, raw sample and failures.
- Production: manifest always, parsed always, curated always, audit always, raw sample and failures by default.
- Full raw archival: only when justified by replay/debug value, compliance, or source volatility.

Use the [handoff contract](handoff.md) between workflows.
