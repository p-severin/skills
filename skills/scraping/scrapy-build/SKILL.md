---
name: scrapy-build
description: "Use when the user wants a Scrapy project created, a domain or spider added, or an existing project migrated to web-poet page objects and savefixture fixtures."
disable-model-invocation: true
metadata:
  version: "1.1.0"
---

# Scrapy Build

Scrapy is the default production implementation path. Use one explicit mode:
create a new project, or migrate an existing project after the user approves
the migration plan.

## Inputs

Collect these before you write code:

- Start URLs for every domain.
- For new projects, ask the user for record fields per domain.
- For existing projects, derive fields from items, consumers, and real output.
  Ask only when those sources conflict or leave semantics unclear.
- Project mode: new project or existing-project migration.
- Fetch constraints: cost, browser, proxy, API, and deployment limits.
- For new projects, Zyte API is off unless the user asks.
- For new projects, the production layer is off unless the user asks.
  Read `references/fetching.md` and `references/production.md`.

## New project flow

Run the steps in this order. Each step needs the output of the previous one.

1. Create the project, `.gitignore`, and pytest config. Copy
   `scripts/clean_fixture.py` from this skill into the project's `scripts/`.
   Read `references/project-setup.md`.
2. Replace the `startproject` templates. Configure `settings.py` for
   the plain Scrapy downloader only.
3. Write `items.py`: one record item and one list item per record type.
   Read `references/page-objects.md`.
4. Generate the spider scaffold with `scrapy genspider`.
5. Create `base/pages/__init__.py`. Write page object stubs with `pass`
   bodies, one file per domain.
6. For sites that sell products, probe platform APIs first
   (`references/platform-apis.md`). Save and clean one fixture per page
   object. Take detail URLs from the saved list fixture: links or inline
   script JSON. Change a domain's fetch method only from a fixture attempt,
   saved response, or integrated transport test.
   Read `references/fixtures.md` and `references/fetching.md`.
7. Spawn one subagent per page object, in parallel. Each subagent writes
   `output.json`, writes selectors, and makes its fixture tests pass.
   Then run `uv run ruff check --fix base/pages` and `uv run pytest`.
8. Write the spider body. Read `references/spider.md`.
9. Verify with `uv run`: Ruff, Pyright, pytest, and a sample crawl.

## Existing project flow

Read `references/existing-projects.md`. Inspect the project and produce a
migration plan before editing. The plan must cover every page object and its
fixtures, not only files touched by the requested feature. Ask the user to
approve the plan. If the user declines, stop without changing the project.
Plan conversion to uv when the project uses another package manager. After
approval, use uv for dependencies, lockfiles, validation, and Scrapy commands.

After approval, migrate every page object to `@field`, `Returns[Item]`, and
`@handle_urls`. Migrate every page-object fixture to `scrapy savefixture`.
Preserve item classes, fields, behavior, spiders, request helpers, transports,
settings, pipelines, storage, logging, monitoring, deployment, and paid
services. Limit edits to migration-required changes. Treat unrelated changes
as separate feature requests.

## Hard rules

- Create fixture bodies only with `scrapy savefixture`. An integrated Scrapy
  transport may use an HTTP client, browser, API, or custom handler. Never
  populate fixtures with an ad hoc fetch command or download script.
- Treat a failed `savefixture` attempt as fetch evidence. Fix configuration
  defects or choose an evidence-backed integrated method.
- Write selectors against the raw `<Response>-body.html`, never the
  `-clean.html`. Why: clear-html drops `class`/`id` and renames tags.
- Use `@field` and `Returns[Item]`. Never `@property` or `to_item()`.
  Why: scrapy-poet builds items only from `@field` methods.
- Type spider callbacks with items, never page objects. Why: the spider
  stays domain-agnostic, so a new domain needs no spider change.
- In new projects, choose fetch methods from fixture attempts, saved responses,
  or integrated transport tests. Use as many methods as needed. Prefer the
  cheapest reliable method for each request.
- In existing projects, preserve proven fetch methods and paid services.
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
- `references/fetching.md`: fetch methods, custom transports, browser, Zyte API.
- `references/platform-apis.md`: Shopify and Ecwid JSON APIs.
- `references/production.md`: sample/full mode, outputs, structlog, SQLite.

## Boundaries

- Docker, scheduling, monitoring, alerts: use `scrapy-deploy`.
- Unclear target or initial reconnaissance: use `web-scraping-scout`.
- Broken spider diagnosis or run audit: use `web-scraping-ops`.
