---
name: scrapy-deploy
description: "Use when the user wants an existing Scrapy project deployed or scheduled."
disable-model-invocation: true
metadata:
  version: "1.0.3"
---

# Scrapy Deploy

## Goal

Build, schedule and monitor an unattended Scrapy project. Check for
`scrapy.cfg` first. If absent, route project setup to `scrapy-build`.

Choose tools only from `../web-scraping-references/references/toolbox.md`.
Read `../web-scraping-references/references/storage-policy.md` when output
paths or retention are undecided. Resolve missing approvals before launch.

## Deploy and schedule

Preserve existing container and scheduler settings. For missing files,
copy `assets/docker-compose.yml` and set SPIDER_NAME to a listed spider.

Read `pyproject.toml`, `uv.lock`, both download handler settings and spider
overrides. Copy `assets/Dockerfile`. Adapt the package path if it differs
from `base`. Exclude secrets, local environments and outputs from the context.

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
REMOTE_HOST under REMOTE_DIR and load it there. Run the smoke command
before enabling cron. Schedule each spider once. Stagger starts and prevent
overlap so a slow run cannot overwrite the next run.

**Done when** the target image returns records and the scheduler lists
one non-overlapping job per requested spider.

## Monitor

Copy `assets/extensions.py` into `base/`. Register
`base.extensions.StatsJsonExporter` at 501 in EXTENSIONS.
Read `../web-scraping-references/references/quality-gates.md` when
configuring alerts. Use the same required fields as ops so verdicts agree.

For alerts, install SpiderMon and copy `assets/monitors.py` and
`../web-scraping-references/scripts/verdict.py` into `base/`.
Enable the [fill-rate pipeline](../scrapy-build/references/production.md#stop-on-low-fill-rates).
Keep CoreStats enabled. Merge these settings with existing extensions.

```python
SPIDERMON_ENABLED = True
EXTENSIONS = {
    "spidermon.contrib.scrapy.extensions.Spidermon": 500,
    "base.extensions.StatsJsonExporter": 501,
}
SPIDERMON_SPIDER_CLOSE_MONITORS = ("base.monitors.SpiderCloseMonitorSuite",)
```

For Telegram, map the sender token and recipients from environment
variables into settings before loading the monitor. Use runtime secrets.
Keep .env out of Git and the image. Configure only approved destinations.

**Done when** a smoke crawl writes a new stats file and the enabled
monitor reports the same verdict as ops for that run.

## Verify deployment

Read `../web-scraping-references/references/operator-runbook.md` when
writing operator instructions. Include the smoke and full commands, target
schedule, secret names, output paths, retention and rollback procedure.
Run the smoke command on the target. Compare logs, feeds, stats JSON
and audit paths with the runbook. Test missing notification credentials.

**Done when** the operator can locate every expected artifact and the
crawl completes without optional tokens.

## Gotchas

- On Scrapy 2.14+, LocalStorageStatsHistoryCollector has an incompatible
  persistence signature. Use the JSON exporter for history.
- An empty token raises NotConfigured. Register actions only with credentials.
- Each alert shows the monitor name next to its status mark. Name the
  failure so operators can identify the problem from one alert.
