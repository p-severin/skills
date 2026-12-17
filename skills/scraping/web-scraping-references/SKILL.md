---
name: web-scraping-references
description: "Use when another scraping skill points at a shared reference, or when a scraping workflow needs one shared reference loaded."
disable-model-invocation: true
metadata:
  version: "2.0.1"
---
# Web Scraping References

## Goal

Keep shared facts, contracts and scripts consistent across scraping skills.
Workflows read these files by path. Keep procedures in the workflow skills
and project templates in build or deploy. Invoke this library manually.

## References

- Read `references/toolbox.md` when choosing or verifying a tool.
- Read `references/anti-bot.md` when a response suggests an access block.
- Read `references/data-sources.md` when locating a field or diagnosing drift.
- Read `references/handoff.md` when writing or consuming scout evidence.
- Read `references/lifecycle.md` when choosing a workflow or identifying artifacts.
- Read `references/quality-gates.md` when judging a run or setting monitors.
- Read `references/legal-ethics.md` before probing or changing access methods.
- Read `references/storage-policy.md` when choosing outputs or retention.
- Read `references/operator-runbook.md` when documenting unattended runs.

## Scripts

- For unverified transport, run `scripts/probe_clients.py` with `uv run`
  from this directory. Pass representative URLs and `--expect` with common text.
  Use `--browsers` only after approval. CDP needs PLAYWRIGHT_CDP_URL.
- For challenge evidence, use `scripts/block_markers.py`. A vendor
  cookie alone can occur on a successful page.
- For browser aliases, use `scripts/profiles.py` so probes and downloads
  select the same profile.
- For audits, monitors and required-field defaults, use `scripts/verdict.py`
  so thresholds cannot diverge.

## Gotchas

- Load only the file for the current decision. Loading the whole library
  brings unrelated instructions into the workflow.
- Link to the owning file. A copied rule can drift when the owner changes.
