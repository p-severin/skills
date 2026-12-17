---
name: scrapy-build
description: "Use when the user wants a Scrapy project created, a domain or spider added, page objects written, or an existing project migrated to web-poet and savefixture."
disable-model-invocation: true
metadata:
  version: "1.2.0"
---

# Scrapy Build

## Goal

Create a tested Scrapy project with web-poet page objects, or migrate an
existing project after the user approves the plan. For an existing project,
follow [the migration procedure](references/existing-projects.md) so
production behavior and fixture parity survive the change.

Choose tools only from `../web-scraping-references/references/toolbox.md`.
Before access tests, follow `../web-scraping-references/references/legal-ethics.md`.

## New project flow

0. Read `recon/<target>/handoff.md` before asking for inputs. Use
   `../web-scraping-references/references/handoff.md` to identify gaps.
   Reuse fields, start URLs, fixture URLs and verified transports.
   Ask only for missing decisions. Leave paid APIs and production outputs
   off unless requested. **Done when** every domain has a start URL,
   record fields and access constraints.
1. Initialize the project, pytest and ignore rules. Copy
   `scripts/clean_fixture.py` and the handler dependencies in the setup guide.
   **Done when** the package imports and the lock resolves.
2. Replace the generated templates. Configure both schemes for
   `assets/client_handler.py`. **Done when** the settings load the handler,
   page discovery, fixture directory and robots policy.
3. Define record and list items in `items.py`. Keep crawl controls on list
   items so the output schema stays stable. **Done when** each requested
   field maps to a typed record attribute.
4. Scaffold each record spider with `uv run scrapy genspider <name> <host>`.
   **Done when** `uv run scrapy list` shows each expected spider once.
5. Create `base/pages/__init__.py` and page stubs, one module per domain.
   **Done when** each page type maps to a URL rule and return item.
6. For domains without a verified transport only, run
   `../web-scraping-references/scripts/probe_clients.py` with `uv run`.
   Use the first passing transport. For stores, check platform APIs.
   Capture with `uv run scrapy savefixture` so the project transport runs.
   Take detail URLs from the saved list. **Done when** each page object
   has a raw fixture and the cleaner processed each HTML response.
7. For one domain or without subagents, process page objects sequentially.
   Otherwise assign independent page objects in parallel with the fixture
   brief. Choose sources per field. Verify values against raw input.
   **Done when** all per-field tests pass for each layout.
8. Implement callbacks and pagination. If the handoff verifies validators
   for a recurring target, apply the production cache rules.
   **Done when** the spider follows list links and emits record items.
9. Run the following checks. **Done when** all checks pass, the sample
   contains required values and record URLs are unique.

```bash
uv run ruff check
uv run ty check
uv run pytest
uv run scrapy crawl <spider> -s CLOSESPIDER_ITEMCOUNT=20 -o "output/%(name)s/%(time)s.jsonl"
```

## Gotchas

- Never fetch with the plain Scrapy downloader. Its TLS handshake can
  contradict the browser headers.
- If capture fails, exclude bad URLs, DNS, credentials and configuration
  before changing transport. For blocks, read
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

- Read `references/project-setup.md` when scaffolding or configuring settings.
- Read `references/existing-projects.md` when inspecting an existing project.
- Read `references/page-objects.md` when defining items, fields or URL rules.
- Read `references/spider.md` when writing callbacks or adding domains.
- Read `references/fixtures.md` when capturing or reviewing fixtures.
- Read `references/fetching.md` when configuring clients, browsers or APIs.
- Read `references/platform-apis.md` when discovery identifies a platform.
- Read `references/extraction.md` when selecting sources and normalizers.
- Read `references/production.md` when enabling storage, caching or quality checks.

## Boundaries

- Docker, scheduling, monitoring, alerts: use `scrapy-deploy`.
- Unclear target or initial reconnaissance: use `web-scraping-scout`.
- Broken spider diagnosis or run audit: use `web-scraping-ops`.
