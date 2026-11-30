# Existing-project migration

Do not edit an existing project until the user approves a complete migration
plan. If the user declines, stop without changes.

## Inspect

Read the repository instructions and identify its normal lint, type, and test
commands. Before approval, run only commands known not to modify tracked files
or user data. Use check modes and temporary test outputs. Record commands that
may write for post-approval verification. Record pre-existing failures
separately.

Inventory:

- item types and required output fields
- every page object, URL pattern, spider, lifecycle hook, and caller
- fixture generators, saved responses, and expected outputs
- dependency manifests, lockfiles, and installed package versions
- request helpers, downloader handlers, middlewares, proxies, and APIs
- settings, pipelines, storage, logging, monitoring, and deployment
- representative page variants and the latest real output

Do not infer a page object's behavior from its name. Read its body, callers,
fixtures, and tests.

## Plan

Write a plan that names the exact files and covers:

- converting every page object to `@field`, `Returns[Item]`, and `@handle_urls`
- updating every caller and spider injection point
- compatible Python, Scrapy, scrapy-poet, and web-poet versions
- dependency manifest and lockfile changes
- configuring scrapy-poet discovery and fixture paths
- replacing every page-object fixture with `scrapy savefixture`
- making each fetch method work identically in `savefixture` and normal crawls
- preserving exact item values, raw evidence, and failure behavior
- preserving item classes, settings, and deployment configuration
- named-spider guards for lifecycle hooks and item post-processing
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

Preserve working request helpers, transports, settings, pipelines, storage,
logging, monitoring, and deployment unless the approved plan changes them.
Operational capture may remain when it serves a purpose other than page-object
fixtures.

## Fetch integration

A custom transport is allowed. It must reach `scrapy savefixture` through a
Scrapy download handler, middleware, addon, or equivalent project integration.
Do not fetch fixture HTML with an ad hoc script or browser command.

When a fetch method uses spider `custom_settings`, pass that spider's name as
the third `savefixture` argument. Otherwise, omit the spider argument and use
the project settings.

`savefixture` overrides the named spider's `start()`. Audit `spider_idle`,
extensions, pipelines, and item post-processing. Guard unrelated behavior with
the `_SCRAPY_POET_SAVEFIXTURE` setting. Confirm the fixture run makes only the
target request and does not alter the page object's item.

Document each method's trigger, cost, concurrency, retry policy, proxy use,
secret handling, and response shape. Re-save fixtures after a response shape
changes.

## Verify

Run the exact lint, format, type, test, and Scrapy commands recorded in the
approved plan. Use the repository's established package manager and Scrapy
runner. Do not add `uv`, Ruff, or Pyright solely for the migration.

Inspect the newest output. Confirm required fields, unique URLs, exact fixture
parity, and unchanged production behavior.

Stop and report the blocker when `savefixture` cannot reproduce the crawl
response or old and new outputs differ. Do not remove the working path.
