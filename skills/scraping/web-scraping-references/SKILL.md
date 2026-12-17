---
name: web-scraping-references
description: "Use when another scraping skill points at a shared reference, or when a scraping workflow needs one shared reference loaded."
metadata:
  version: "2.0.1"
---
# Web Scraping References

## Goal

Give each scraping workflow one shared rule for the decision at hand.
Load only the file the workflow needs.

## References

- At workflow boundaries, read `references/handoff.md`.

- For transport selection, run `scripts/probe_clients.py` with `uv run`.
  Include approved browser tests with `--browsers`. CDP needs a dedicated
  endpoint in PLAYWRIGHT_CDP_URL. Use the same expected text on each URL.

- To locate field values, read `references/data-sources.md`.

- For access failures, read `references/anti-bot.md` and use `scripts/block_markers.py`.

- `references/lifecycle.md`: feasibility vs production, raw/parsed/curated/manifest/audit.
- `references/framework-choice.md`: Scrapy, standalone, and browser/API decisions.
- `references/storage-policy.md`: JSONL, Parquet, DuckDB, Postgres, retention and append-only runs.
- `references/quality-gates.md`: audits, acceptance checks, run-to-run comparisons.
- `references/legal-ethics.md`: advisory risk notes and escalation boundaries.
- `references/operator-runbook.md`: production operator README expectations.
- `references/toolbox.md`: dependency/tool selection and health checks.
- To apply quality gates, use `scripts/verdict.py`.
- If a handler or probe needs a browser profile, use `scripts/profiles.py`.
