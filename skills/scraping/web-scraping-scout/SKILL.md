---
name: web-scraping-scout
description: "Use when the user wants a site scouted before a scraper is built or redesigned, or the scrape request is still unclear."
disable-model-invocation: true
metadata:
  version: "1.0.4"
---
# Web Scraping Scout

## Goal

Find where required fields live and measure access cost. Deliver a
handoff or one-off script. Leave production crawlers to `scrapy-build`.

## 1. Define the sample

Collect the target, required fields, volume, freshness and markets.
If the field list is missing, ask for it before testing. Without that
list, a successful response cannot prove completeness.

**Done when** each required field has a meaning and a coverage target.

## 2. Check access

Read `../web-scraping-references/references/legal-ethics.md` before probes.
Check robots.txt, terms, personal data and payment requirements.
If a CAPTCHA or access gate appears, stop and refer it to the user.
Read `../web-scraping-references/references/anti-bot.md` to report evidence.

**Done when** the report separates permitted tests from pending decisions.

## 3. Discover sources

Map listing and detail URLs. Check sitemap dates, categories and caps.
Read `references/discovery.md` when identifying endpoints, pagination or
authentication. Trigger page changes, filters and scroll before ruling
out a network source. The first page may be server-rendered.

**Done when** saved, redacted samples show the source and page variants.

## 4. Map fields

Read `../web-scraping-references/references/data-sources.md` when assigning
a source to each field. Record payload paths, selectors, pagination,
headers and authentication requirements. Never store credentials.

**Done when** every required field has a candidate source or a stated gap.

## 5. Test access

Choose tools only from `../web-scraping-references/references/toolbox.md`
when selecting clients or browsers. For each unverified domain run
`../web-scraping-references/scripts/probe_clients.py` with `uv run` and
`--expect` for known content. Use `--browsers` only with approval.
Check ETag and Last-Modified on each endpoint for recurring crawls.

**Done when** a small, paced sample records the first passing transport
or blocker, status codes, latency, bytes and cache validators.

## 6. Check completeness

Compare 20 to 50 records per candidate against rendered values.
For a smaller dataset, check every record and state its size.
Record coverage and mismatches per field. Test an additional source
when a required field is missing.

**Done when** each candidate has a field-by-field coverage table and
a mismatch count. Document any remaining gaps.

## 7. Estimate cost

For complete routes, estimate requests per 1,000 records, compressed
bytes per response, total traffic, runtime and paid costs. Label estimates
and list assumptions so the operator can reproduce them.

**Done when** the recommendation compares complete routes or explains
why none qualify.

## 8. Deliver evidence

Read `../web-scraping-references/references/lifecycle.md` when routing
work. If interaction requirements exceed Scrapy's scope, stop and ask
the user to choose a direction. For recurring runs, write `recon/<target>/handoff.md` from
`../web-scraping-references/references/handoff.md`. Check every heading
appears once with evidence or an explicit unknown. Save sanitized probe
results, samples and network captures beside it.

Read `references/one-off.md` for a single extract. Verify its JSONL output.
Route existing failures to `web-scraping-ops`.

**Done when** build can reuse the verified inputs, the one-off file passes
checks, or the user has a concrete blocker and next decision.

## Gotchas

- Never optimize cost before checking completeness. Missing fields can
  require extra requests.
- Match the intended network region and IP type. A different exit can
  invalidate access results.
- Keep probes temporary. Scaffolding a project commits to an untested route.
- Before filing work, search the tracker for duplicate issues and PRs.
  Link existing work so the evidence stays together.

## Scrapling MCP

For HTTP samples, inspect the tool schema. Use `make_request` with
`impersonate="chrome"`. Check raw responses for missing fields.
Close recon sessions after sampling.

When project-local MCP setup is requested in a uv repository:

```bash
uv add --dev "scrapling[ai]"
```

For browser fetchers, install browser dependencies with `uv run scrapling install`.
Configure the agent's MCP client to launch `uv` with these arguments:

```text
["--directory", "<absolute-repo-path>", "run", "scrapling", "mcp"]
```

Use the client's supported configuration location and preserve existing servers.
Verify MCP tool discovery and a small HTTP sample before reporting setup complete.
Check the [official MCP guide](https://scrapling.readthedocs.io/en/latest/ai/mcp-server.html)
for current tools and installation requirements.
