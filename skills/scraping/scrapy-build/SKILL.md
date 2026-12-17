---
name: scrapy-build
description: "Use when the user wants a Scrapy project created, a domain or spider added, page objects written, or an existing project migrated to web-poet and savefixture."
disable-model-invocation: true
metadata:
  version: "1.2.0"
---

# Scrapy Build

Scrapy is the default production implementation path. Use one explicit mode:
create a new project, or migrate an existing project after the user approves
the migration plan.

Choose tools only from `../web-scraping-references/references/toolbox.md`.
Local recommendations drift from the registry.

## Inputs

0. Read `recon/<target>/handoff.md` first if present. Follow
   `../web-scraping-references/references/handoff.md`. Reuse start URLs,
   required fields, sample fixture URLs and verified transport per domain.
   Ask only for missing decisions. Without a report, collect these inputs:

- Start URLs for every domain.
- Record fields per domain.
- Project mode: new project or existing-project migration.
- Fetch constraints: cost, browser, proxy, API, and deployment limits.
- For new projects, Zyte API is off unless the user asks.
- For recurring targets with validators in the handoff, read
  `references/production.md` before enabling the HTTP cache.
- For new projects, the production layer is off unless the user asks.
  Read `references/fetching.md` and `references/production.md`.

## New project flow

Run the steps in this order. Each step needs the output of the previous one.

1. Create the project, `.gitignore`, and pytest config. Copy
   `scripts/clean_fixture.py` from this skill into the project's `scripts/`.
   Read `references/project-setup.md`.
2. Replace the `startproject` templates. Configure `settings.py` for
   the TLS client handler on both HTTP and HTTPS.
3. Write `items.py`: one record item and one list item per record type.
   Read `references/page-objects.md`.
4. Generate the spider scaffold with `scrapy genspider`.
5. Create `base/pages/__init__.py`. Write page object stubs with `pass`
   bodies, one file per domain.
6. Probe only domains without verified transport using `../web-scraping-references/scripts/probe_clients.py`.
   For blocks, read `../web-scraping-references/references/anti-bot.md`.
   Configure the verified or first passing client. For stores, check `references/platform-apis.md` first.
   Save and clean one fixture per page object. Use detail links from the
   saved list response. Read `references/fixtures.md` and
   `references/fetching.md`.
7. Spawn one subagent per page object, in parallel. Each subagent picks
   each field's source and normalizer from `references/extraction.md`,
   writes `output.json`, writes selectors, and makes its fixture tests pass.
   Then run `uv run ruff check --fix base/pages` and `uv run pytest`.
8. Write the spider body. Read `references/spider.md`.
9. Verify with `uv run`: Ruff, ty, pytest, and a sample crawl.

## Existing project flow

Follow [existing-projects.md](references/existing-projects.md). It is the
authoritative policy for inspection, approval, uv conversion, preservation,
migration, and verification.

## Hard rules

- Before access tests, follow the approval rules in
  `../web-scraping-references/references/legal-ethics.md`.

- Never fetch with the plain Scrapy downloader. Its TLS handshake can
  contradict the browser headers.

- Create fixture bodies only with `scrapy savefixture`. An integrated Scrapy
  transport may use an HTTP client, browser, API, or custom handler. Never
  populate fixtures with an ad hoc fetch command or download script.
- Diagnose each failed `savefixture` attempt before changing transport. Exclude
  bad URLs, DNS failures, expired credentials, and configuration defects.
- Write selectors against the raw `<Response>-body.html`, never the
  `-clean.html`. Why: clear-html drops `class`/`id` and renames tags.
- Use `Returns[Item]` with declarative selectors for simple fields and
  `@field` for combined logic. Avoid properties and custom `to_item()` methods.
- Type spider callbacks with items, never page objects. Why: the spider
  stays domain-agnostic, so a new domain needs no spider change.
- In new projects, change fetch methods only when fixture responses or
  integrated transport tests diagnose the limitation. Use as many methods as
  needed. Prefer the cheapest reliable method for each request.
- If a fixture contradicts what the user described, tell the user before
  you choose a workaround. Example: the listing has no links to details.
- Copy expected values into `output.json` exactly as selectors return them.
  Why: a shortened value fails the test.
- Append new `pyproject.toml` sections at the end of the file. Why: an
  insert inside `[project]` duplicates a header and breaks the TOML.

## References

- `references/project-setup.md`: new-project layout and settings.
- `references/existing-projects.md`: audit, approval, migration, parity.
- `references/page-objects.md`: items, naming, `handle_urls`, stubs.
- `references/spider.md`: async spider, `urls`, new domains.
- `references/fixtures.md`: savefixture, cleaning, subagent brief.
- `references/fetching.md`: fetch methods, HTTP clients, browser, Zyte API.
- `references/platform-apis.md`: Shopify, Ecwid, and WooCommerce JSON APIs.
- `references/extraction.md`: data source per field, parsers, normalizers.
- `references/production.md`: sample/full mode, outputs, structlog, SQLite.

## Boundaries

- Docker, scheduling, monitoring, alerts: use `scrapy-deploy`.
- Unclear target or initial reconnaissance: use `web-scraping-scout`.
- Broken spider diagnosis or run audit: use `web-scraping-ops`.
