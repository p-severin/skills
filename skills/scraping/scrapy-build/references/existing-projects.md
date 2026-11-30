# Existing-project migration

Do not edit an existing project until the user approves a complete migration
plan. If the user declines, stop without changes.

## Inspect

Read the repository instructions and run its normal lint, type, and test
commands. Record pre-existing failures separately.

Inventory:

- item types and required output fields
- every page object, URL pattern, spider, and caller
- fixture generators, saved responses, and expected outputs
- request helpers, downloader handlers, middlewares, proxies, and APIs
- settings, pipelines, storage, logging, monitoring, and deployment
- representative page variants and the latest real output

Do not infer a page object's behavior from its name. Read its body, callers,
fixtures, and tests.

## Plan

Write a plan that names the exact files and covers:

- converting every page object to `@field`, `Returns[Item]`, and `@handle_urls`
- updating every caller and spider injection point
- configuring scrapy-poet discovery and fixture paths
- replacing every page-object fixture with `scrapy savefixture`
- making each fetch method work identically in `savefixture` and normal crawls
- preserving exact item values, raw evidence, and failure behavior
- retaining old code until old and new outputs match
- removing replaced code and fixtures after parity
- validation commands, sample crawl, rollback, and operational risk

The scope is every page object and its fixtures, not only files touched by the
requested feature. Show the plan to the user and ask for explicit approval.

## Migrate

Migrate one page object at a time, but do not report the project migration as
complete while an old page-object implementation or fixture remains.

For each page object:

1. Preserve the existing item schema and normalization behavior.
2. Move extracted values to `@field` methods on a `WebPage` or `BrowserPage`.
3. Declare the output with `Returns[Item]`.
4. Add one non-empty `@handle_urls` pattern.
5. Update spiders and callers to use scrapy-poet injection.
6. Save every known page variant with `scrapy savefixture`.
7. Compare old and new outputs exactly on the same responses.
8. Remove the replaced path only after parity passes.

Preserve working request helpers, transports, pipelines, storage, logging, and
monitoring unless the approved plan explicitly changes them. Operational
capture may remain when it serves a purpose other than page-object fixtures.

## Fetch integration

A custom transport is allowed. It must reach `scrapy savefixture` through a
Scrapy download handler, middleware, addon, or equivalent project integration.
Do not fetch fixture HTML with an ad hoc script or browser command.

Document each method's trigger, cost, concurrency, retry policy, proxy use,
secret handling, and response shape. Re-save fixtures after a response shape
changes.

## Verify

Run the repository's checks plus:

```bash
uv run ruff check --fix && uv run ruff format
uv run pyright
uv run pytest
uv run scrapy crawl <spider> -s CLOSESPIDER_ITEMCOUNT=20 \
  -o "output/%(name)s/%(time)s.jsonl"
```

Inspect the newest output. Confirm required fields, unique URLs, exact fixture
parity, and unchanged production behavior.

Stop and report the blocker when `savefixture` cannot reproduce the crawl
response or old and new outputs differ. Do not remove the working path.
