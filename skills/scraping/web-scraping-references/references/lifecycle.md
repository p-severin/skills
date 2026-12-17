# Scraping lifecycle

Choose the owner by the requested change. For mixed requests, complete
each step before passing its evidence to the next owner. Use the
[glossary](glossary.md) for shared terms.

| Owner | Decision | Deliverable |
| --- | --- | --- |
| [Scout](../../web-scraping-scout/SKILL.md) | Which source and transport work for each field? | [Handoff](handoff.md) or one-off script and verified output |
| [Build](../../web-scraping-build/SKILL.md) | How should the scraper implement new behavior? | Tested Scrapy project, lockfile, fixtures and sample records |
| [Deploy](../../web-scraping-deploy/SKILL.md) | How should the project run unattended? | Image, schedule, monitoring and runbook |
| [Ops](../../web-scraping-ops/SKILL.md) | Can we trust this run? What caused a regression? | Audit or verified repair |
| [References](../SKILL.md) | Which definition or rule applies across workflows? | Shared contract or script, read by path |

## Choose a route

1. For a run audit or an unexplained failure, start in Ops. Stop after
   the verdict if the user requested only an audit.
2. For a known deployment fault, go directly to Deploy. Include the
   failing command, image tag and logs so Deploy can reproduce it.
3. For an unknown source or transport, start in Scout. For a single
   extract, finish with the [one-off recipe](../../web-scraping-scout/references/one-off.md).
   If site interaction exceeds Scrapy's scope, ask the user how to proceed.
   There is no Crawlee workflow.
4. For new behavior with verified inputs, start in Build. Reuse an existing
   project or handoff. Send only evidence gaps back to Scout.
5. For unattended runs, give Deploy the tested project and target schedule.
   For an audit, give Ops the runbook and artifacts for one run ID.

## Boundary cases

| Request or finding | Owner and next action |
| --- | --- |
| Add a domain or field | Build implements it. Scout first verifies any unknown source or transport. |
| A selector broke but the same source still exposes the field | Ops restores the existing field and replays the regression. |
| An API disappeared | Ops records the failure. Scout verifies a replacement. Build implements it. |
| The schedule, container or alert is broken | Deploy repairs it and tests the deployed job. |
| Fewer records have prices | Ops compares the same stage, schema and raw samples before assigning a cause. |
| Change the shared quality rule | References owns the rule. Build applies it during runs, Deploy configures alerts and Ops audits results. |

## Data stages

- **Raw** preserves source responses and failure payloads for inspection.
- **Parsed** records reflect the source structure.
- **Curated** records use validated values, stable IDs and a versioned schema.

Keep the manifest and audit alongside the records. The manifest identifies
requests, timestamps, status, hashes, run ID, scraper version and errors.
The audit explains the verdict and any anomalies.

## Defaults

For feasibility, keep a minimal manifest, parsed sample, basic audit,
raw sample and failures. For production, follow the
[storage policy](storage-policy.md#production-outputs).
