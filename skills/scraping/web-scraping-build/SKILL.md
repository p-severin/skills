---
name: web-scraping-build
description: "Use when creating or migrating a Scrapy project, adding a domain or field, or implementing a verified replacement source."
disable-model-invocation: true
metadata:
  version: "2.0.0"
---

# Web Scraping Build

## Goal

Implement new scraper behavior and prove it with fixtures and a bounded
local run. Preserve existing behavior during an approved migration.

## When to use

Create a project, extend a spider or migrate to web-poet. If an existing
field stops working, start in `web-scraping-ops` to isolate the regression.

## Inputs

Read `recon/<target>/handoff.md` first. For an existing target, reuse
verified project settings, fixtures and tests. Check the
[handoff contract](../web-scraping-references/references/handoff.md)
for start URLs, field meanings, sources, layouts, pagination, transport
and access limits. Route missing source or transport evidence to Scout
before implementing the affected domain. Ask only for unresolved decisions.

## Workflow

### Choose the scope

- **Migration**: follow [the migration procedure](references/existing-projects.md).
  Obtain approval before edits, run the approved checks, prove parity for
  every page object, and go directly to Outputs.
- **Extension**: preserve the project layout and toolchain. Limit changes to
  the requested behavior and its callers, then start at **Implement and verify**.
- **New project**: run **New project setup**, then **Implement and verify**.

### New project setup

1. Follow [project setup](references/project-setup.md) to initialize pytest,
   ignore rules, the lockfile, helper scripts, and the client handler.
2. Replace generated templates. Configure `base.handlers.ClientDownloadHandler`
   for both schemes. Check imports, page discovery, fixture paths and robots
   settings before capture.

### Implement and verify

1. Map each field to a typed record attribute. Keep pagination controls on
   list items so the output schema stays stable. Scaffold new spiders with
   `uv run scrapy genspider <name> <host>`, adapt them to
   [spider rules](references/spider.md), and check `uv run scrapy list`.
2. For new projects, create `base/pages/__init__.py` and one module per
   domain. Map each layout to a URL rule and return item. Configure the
   verified transport for fixture capture and normal runs.
3. Check [access rules](../web-scraping-references/references/legal-ethics.md).
   Run `uv run scrapy savefixture` for each new layout. Reuse existing
   fixtures when they already cover the requested fields. Take
   detail URLs from the saved list. Clean HTML inputs for inspection.
   Confirm the agreed sources in the raw responses before writing selectors.
4. Verify field values against raw input. Follow the
   [page object brief](references/fixtures.md#page-object-brief) and
   replay every layout per field.
   Implement callbacks, pagination and the agreed quality checks.
   Enable caching only for recurring public endpoints with verified
   validators. Keep paid services and production outputs off unless requested.
5. For new projects, run the checks below. For extensions, use the project's
   equivalents. Verify values against the agreed schema and layouts.

```bash
uv run ruff check
uv run ty check
uv run pytest
uv run scrapy crawl <spider> -s CLOSESPIDER_ITEMCOUNT=20 -o "output/%(name)s/%(time)s.jsonl"
```

## Outputs

Deliver the project, lockfile, fixtures, sample records and check results.
For unattended runs, give Deploy the spider names, runtime dependencies
and required settings. Keep secrets out of the report.

## Done when

The project loads and all checks pass. Confirm required fields, unique
record URLs and expected pagination in the local sample. For migrations,
old and new outputs must match.

## Boundaries

- For an unverified source or transport, give `web-scraping-scout` the
  affected fields, URL and evidence. A failed capture cannot select a replacement.
- For a regression or audit, route to `web-scraping-ops`.
- For images, schedules, runtime secrets, monitors and alerts, route to
  `web-scraping-deploy`. Report required runtime changes before rollout.

## Gotchas

- Never fetch with the plain Scrapy downloader. Its TLS handshake can
  contradict the browser headers.
- If capture fails, exclude bad URLs, DNS, credentials and configuration
  before reporting a transport failure. For blocks, read
  `../web-scraping-references/references/anti-bot.md`.
- Write selectors against raw input. Cleaning removes classes and IDs
  from `-clean.html`. If a fixture contradicts the request, report it.
- Use declarative fields or `@field` with `Returns[Item]`. A property
  does not register a field. Do not override `to_item()`.
- Type callbacks with items. Page object types couple spiders to domains.
- Append new TOML sections at the end. Inserting a section inside
  `[project]` changes which table owns subsequent keys.
- Copy verified test values exactly into `output.json`. Shortening a
  description breaks parity.

## References

- Choose dependencies from `../web-scraping-references/references/toolbox.md`.
- Use the [glossary](../web-scraping-references/references/glossary.md) for field and record terminology.
- Read `references/project-setup.md` when scaffolding or configuring settings.
- Read `references/existing-projects.md` when planning a migration.
- Read `references/page-objects.md` when defining items, fields or URL rules.
- Read `references/spider.md` when writing callbacks or adding domains.
- Read `references/fixtures.md` when capturing or reviewing fixtures.
- Read `references/fetching.md` when configuring clients, browsers or APIs.
- Read `references/platform-apis.md` for the verified platform.
- Read `references/extraction.md` when parsing verified sources.
- Read `references/production.md` when enabling storage, caching or quality checks.
