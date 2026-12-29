---
name: web-scraping-scout
description: "Use when verifying sources, access and cost for a new target or replacement source, or extracting data once."
disable-model-invocation: true
metadata:
  version: "1.2.0"
---

# Web Scraping Scout

## Goal

Verify where each required field lives, how to retrieve it and what
access costs. Supply evidence that Build can reuse.

## When to use

Start here for an unclear request, an unverified field or transport,
a source that disappeared, or a one-off extract.

## Inputs

Collect the target, required fields, volume, freshness and markets.
If the field list is missing, ask for it before testing. Without that
list, a successful response cannot prove completeness.
Read existing handoff evidence and any failure from Ops. Recheck only
the affected fields, sources and access conditions.

## Workflow

1. Define the sample. Record each field's meaning and coverage target.
2. Check access.
   Read [access rules](../web-scraping-references/references/legal-ethics.md) before probes.
   Check robots.txt, terms, personal data and payment requirements.
   If a CAPTCHA or access gate appears, stop and refer it to the user.
   Read `../web-scraping-references/references/anti-bot.md` to report evidence.
3. Discover sources.
   Map listing and detail URLs. Check sitemap dates, categories and caps.
   Read `references/discovery.md` and record the network log with
   `agent-browser`, or Chrome DevTools MCP if it fails. Trigger page changes, filters and scroll before ruling
   out a network source. The first page may be server-rendered.
4. Map fields.
   Read `../web-scraping-references/references/data-sources.md` when assigning
   a source to each field. Record payload paths, selectors, pagination,
   headers and authentication requirements. Never store credentials.
5. Test access.
   Choose tools only from `../web-scraping-references/references/toolbox.md`
   when selecting clients or browsers. For each unverified domain run
   `uv run <skill-dir>/../web-scraping-references/scripts/probe_clients.py`
   with `--expect` for known content (see `../web-scraping-references/SKILL.md`
   for `--browsers` and `--all`). Check `ETag` and `Last-Modified` on every
   endpoint for recurring crawls.
6. Check completeness.
   Compare 20 to 50 records per candidate against rendered values.
   For a smaller dataset, check every record and state its size.
   Record coverage and mismatches per field. Test an additional source
   when a required field is missing. Document any remaining gaps.
7. Estimate cost.
   For complete routes, estimate requests per 1,000 records, wire bytes
   per response (from network capture or `Content-Length`, or label
   uncompressed bytes from `probe_clients.py`), total traffic, runtime and
   paid costs. Label estimates and list assumptions so the operator can
   reproduce them.
   If no candidate meets the coverage target, explain the shortfall.
8. Record the first passing transport or blocker per domain, status,
   latency, bytes and cache validators. Preserve the evidence so Build
   can reproduce the request.

## Outputs

For recurring work or a feasibility report, write
`recon/<target>/handoff.md` using the [handoff contract](../web-scraping-references/references/handoff.md).
Link sanitized samples, probe results and network captures. For a one-off
extract, use [the one-off recipe](references/one-off.md) and deliver
the script and verified JSONL.

## Done when

Each handoff heading appears once with evidence or an explicit unknown
and a next decision. Name the fields ready for Build and any blockers.
For one-off work, verify record count, required values and sample parity.

## Boundaries

- Give verified recurring work to `web-scraping-build`. Keep probes
  temporary so discovery does not create a production project.
- Send unexplained failures to `web-scraping-ops` with a failing sample.
- If site interaction exceeds Scrapy's scope, stop and ask the user
  how to proceed. A one-off script cannot promise unattended operation.

## Gotchas

- Compare cost only for complete sources. Missing fields can require
  extra requests.
- Match the intended network region and IP type. A different exit can
  invalidate access results.
- Before filing work, search the tracker and link related issues and PRs.

## References

- Use the [glossary](../web-scraping-references/references/glossary.md) for coverage.
- Use the [lifecycle](../web-scraping-references/references/lifecycle.md) for mixed requests.
- Read [Scrapling MCP setup](references/scrapling-mcp.md) when using that client.
