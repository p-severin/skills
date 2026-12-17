# Existing-project migration

Use this procedure only for a migration. For a field or domain extension,
follow the [Build workflow](../SKILL.md#workflow). For a regression,
use [Ops](../../web-scraping-ops/SKILL.md).

Before migration edits, obtain approval for the complete plan. If the
user declines, stop without changes.

## Inspect

Read the repository instructions and identify its normal lint, type, and test
commands. Before approval, use read-only inspection only. Do not run any command
that writes tracked files, untracked files, caches, or temporary outputs.
Record validation commands for after approval. Record known failures from
existing reports without rerunning them.

Inventory:

- item types and required output fields
- every page object, `handle_urls` argument, spider, lifecycle hook, and caller
- fixture generators, saved responses, and expected outputs
- package manager, dependency manifests, lockfiles, and package versions
- request helpers, downloader handlers, middlewares, proxies, and APIs
- settings, pipelines, storage, logging, and monitoring
- Dockerfiles, CI workflows, and deployment commands
- paid services and their secret handling
- representative page variants and the latest real output

Do not infer a page object's behavior from its name. Read its body, callers,
fixtures, and tests.
Derive fields from item types, consumers, and real output. Ask only when those
sources conflict or leave semantics unclear.

## Plan

Write a plan that names the exact files and covers:

- converting every page object to `@field`, `Returns[Item]`, and `@handle_urls`
- updating every caller and spider injection point
- compatible Python, Scrapy, scrapy-poet, and web-poet versions
- uv dependency manifest and lockfile changes
- conversion to uv when the project uses another package manager
- uv commands in project CI and runtime changes to hand to Deploy
- configuring scrapy-poet discovery and fixture paths
- replacing every page-object fixture with `scrapy savefixture`
- making each fetch method work identically in `savefixture` and normal crawls
- preserving exact item values, raw evidence, and failure behavior
- preserving item classes, fields, normalization, and output behavior
- preserving `include`, `exclude`, `priority`, `instead_of`, and `to_return`
- preserving spiders, request helpers, transports, and settings
- preserving pipelines, storage, logging, monitoring, and deployment
- preserving existing paid services and their secret handling
- fixture guards for global lifecycle effects and item post-processing
- named-spider guards for lifecycle hooks
- retaining old code until old and new outputs match
- removing replaced code and fixtures after parity
- non-mutating original-toolchain commands for the post-approval baseline
- `uv run` commands for fixtures, validation, and the sample crawl
- rollback and operational risk

The scope is every page object and its fixtures, not only files touched by the
requested feature. Show the plan to the user and ask for explicit approval.
Approval covers the required uv conversion, page-object migration, and fixture
migration. Treat every unrelated behavior or infrastructure change as a
separate feature request.

## Tooling

After approval, run the established non-mutating checks once with the original
toolchain. Exclude formatters, fix modes, generators, and snapshot updates.
If no non-mutating equivalent exists, stop and ask before running the mutating
command. Record the baseline before changing files. Then apply the approved uv
conversion before other migration edits. Rerun the same checks through `uv run`
and compare them with the baseline.

Use uv for dependency management and lockfiles. Run later validation tools and
Scrapy commands through `uv run`.
Update project CI only where uv requires it. Give Dockerfile and deployment
changes to [Deploy](../../web-scraping-deploy/SKILL.md) for runtime verification.
Preserve production inputs, outputs, side effects, and runtime behavior.

## Migrate

Migrate one page object at a time, but do not report the project migration as
complete while an old page-object implementation or fixture remains.

For each page object:

1. Preserve the existing item schema and normalization behavior.
2. Move extracted values to `@field` methods on a `WebPage` or `BrowserPage`.
3. Declare the output with `Returns[Item]`.
4. Preserve every `@handle_urls` argument and all included URL patterns.
5. Update spiders and callers to use scrapy-poet injection.
6. Save every known page variant with `scrapy savefixture`.
7. Compare old and new outputs exactly on the same responses.
8. Remove the replaced path only after parity passes.

Preserve the existing item classes, fields, request helpers, transports,
settings, pipelines, storage, logging, monitoring, deployment, and paid
services recorded in `## Plan`. Operational capture remains when it serves a
purpose other than page-object fixtures. Migration-required wiring must
preserve existing behavior.

## Fetch integration

A custom transport is allowed. It must reach `scrapy savefixture` through a
Scrapy download handler, middleware, addon, or equivalent project integration.
Do not fetch fixture HTML with an ad hoc script or browser command.

Follow the [fixture lifecycle rules](fetching.md#savefixture-lifecycle) for every
fixture run. Use its named-spider path when `custom_settings` select fetching.

Document each method's trigger, cost, concurrency, retry policy, proxy use,
secret handling, and response shape. Re-save fixtures after a response shape
changes.

## TLS migration

For domains using the built-in HTTP transport, request a verified TLS
client from Scout before proposing a replacement.
Wait for migration approval. Before switching production traffic, prove
exact fixture parity for each affected variant.

Keep Selenium only in existing projects until the approved replacement
passes the same fixture checks.

## Scrapy 2.20 migration

Remove custom `TWISTED_REACTOR` settings. Keep the default asyncio reactor.
URL canonicalization changed. Request fingerprints in old `HTTPCACHE_DIR`
and `JOBDIR` data may no longer match. Archive them before migration.
Use fresh directories and budget for a full recrawl. Preserve old data
until rollback and parity checks finish.

## Verify

Run the exact lint, format, type, test, and Scrapy commands recorded in the
approved plan through `uv run`. Use uv for dependency and lockfile changes.
Do not add Ruff or ty solely for the migration.

Inspect the newest output. Confirm required fields, unique URLs, exact fixture
parity, and unchanged production behavior.

Stop and report the blocker when `savefixture` cannot reproduce the crawl
response or old and new outputs differ. Do not remove the working path.
