---
name: web-scraping-deploy
description: "Use when deploying a tested Scrapy project or configuring and repairing its image, schedule, runtime secrets, monitoring or alerts."
disable-model-invocation: true
metadata:
  version: "2.0.0"
---

# Web Scraping Deploy

## Goal

Run a tested scraper unattended and prove that operators can monitor
and recover it.

## When to use

Set up a deployment, change its schedule or repair a known runtime
configuration fault. For an unexplained drop in records, start in Ops.

## Inputs

Check `scrapy.cfg`, the lockfile, the requested spiders and their local
test results. Identify the target host, schedule, output locations,
retention and secret names. For a repair, reproduce the failing command
with the reported image and logs. Apply only the relevant steps below
and preserve unrelated settings.

## Workflow

### Prepare the image and schedule

For a missing Compose file, copy `assets/docker-compose.yml` and set
`SPIDER_NAME` to a listed spider.

Read `pyproject.toml`, `uv.lock`, both download handler settings and spider
overrides. For new images, copy `assets/Dockerfile`. Adjust the package
path if it differs from `base`. Exclude secrets, local environments and outputs from the context.

- Check the lock before frozen sync. Frozen sync alone skips freshness checks.
  If the lock is stale, stop the build. Never resolve dependencies in fallback.
- For each local browser in use, pass its build argument. Combine flags
  for multiple local backends. Set CHROMIUM=1 for bundled Chromium,
  CHROME=1 for the Chrome channel on amd64, CAMOUFOX=1 for Firefox via Camoufox.
- For CDP alone, leave all flags off. Document PLAYWRIGHT_CDP_URL in the
  runbook and supply the endpoint at runtime. Remote sessions need no binary.
- Run a bounded crawl in the image. Verify a record for each handler.
  A successful import cannot confirm the browser starts.

For SSH deployment, build and tag the image. Save it, transfer it to
REMOTE_HOST under REMOTE_DIR and load it there.
Keep new jobs disabled until the smoke run passes.
Plan one job per spider. Stagger starts and prevent overlap so a slow
run cannot overwrite the next run.

### Monitor the run

Copy `assets/extensions.py` into `base/` (or the project package, adjusting
`base.*` setting paths below to match). Register
`base.extensions.StatsJsonExporter` at 501 in EXTENSIONS.
Read `../web-scraping-references/references/quality-gates.md` when
configuring alerts. Use the project’s `QUALITY_REQUIRED_FIELDS` so
verdicts agree.

For alerts, install SpiderMon and copy `assets/monitors.py` and
`../web-scraping-references/scripts/verdict.py` into `base/`.
Verify the [fill-rate pipeline](../web-scraping-build/references/production.md#stop-on-low-fill-rates) is active.
If absent, send the missing instrumentation to Build before enabling alerts.
Keep CoreStats enabled. Merge these settings with existing extensions.

```python
SPIDERMON_ENABLED = True
EXTENSIONS = {
    "spidermon.contrib.scrapy.extensions.Spidermon": 500,
    "base.extensions.StatsJsonExporter": 501,
}
SPIDERMON_SPIDER_CLOSE_MONITORS = ("base.monitors.SpiderCloseMonitorSuite",)
```

For Telegram, pass `SPIDERMON_TELEGRAM_SENDER_TOKEN` and
`SPIDERMON_TELEGRAM_RECIPIENTS` (comma-separated chat IDs) via runtime secrets
and map those same environment variables into `settings.py` before loading the
monitor (`monitors.py` checks both env vars at import time):

```python
import os

SPIDERMON_TELEGRAM_SENDER_TOKEN = os.getenv("SPIDERMON_TELEGRAM_SENDER_TOKEN")
SPIDERMON_TELEGRAM_RECIPIENTS = [
    r.strip()
    for r in os.getenv("SPIDERMON_TELEGRAM_RECIPIENTS", "").split(",")
    if r.strip()
]
```

Keep .env out of Git and the image. Configure only approved destinations.

### Verify deployment

Read `../web-scraping-references/references/operator-runbook.md` when
writing operator instructions. Include the smoke and full commands, target
schedule, secret names, output paths, retention and rollback procedure.
Run the smoke command on the target. Compare logs, feeds, stats JSON
and audit paths with the runbook. Test missing notification credentials.
Compare the enabled monitor with the Ops verdict for the same run.
A forced item limit can trigger a blocked verdict. Use a small workload
that finishes naturally to verify a trusted result.
After the smoke run passes, enable the requested schedule and check for
duplicate jobs. For repairs, rerun the failing command.

## Outputs

Deliver the image tag, schedule, monitor configuration, smoke results
and runbook. Give Ops paths to the manifest, records, stats and logs
for the same run ID.

## Done when

For a new deployment, check every condition. For a repair, replay the
original failure and check the affected conditions.

- The image emits a record for each configured handler on the target.
- Each requested spider has one non-overlapping job.
- The smoke run writes fresh stats and succeeds without optional tokens.
- Each enabled quality monitor agrees with Ops on the same input.

## Boundaries

- Send missing project files, extraction changes or missing quality
  instrumentation to `web-scraping-build`. Preserve the project's schema
  and thresholds so alerts measure the same conditions as the scraper.
- Send audit requests and unexplained run failures to `web-scraping-ops`.
- For a narrow repair, verify the affected deployment without replacing
  working containers, schedules or alert destinations.

## Gotchas

- On Scrapy 2.14+, LocalStorageStatsHistoryCollector has an incompatible
  persistence signature. Use the JSON exporter for history.
- An empty token raises NotConfigured. Register actions only with credentials.
- Each alert shows the monitor name next to its status mark. Name the
  failure so operators can identify the problem from one alert.

## References

- Choose tools from `../web-scraping-references/references/toolbox.md`.
- Check [access rules](../web-scraping-references/references/legal-ethics.md)
  before launch. Resolve missing approvals before a live test.
- Read [storage policy](../web-scraping-references/references/storage-policy.md)
  for output locations and retention.
- Use the [glossary](../web-scraping-references/references/glossary.md) for runbook terms.
