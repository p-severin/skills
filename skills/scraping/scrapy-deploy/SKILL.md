---
name: scrapy-deploy
description: "Use when the user wants an existing Scrapy project deployed or scheduled."
disable-model-invocation: true
metadata:
  version: "1.0.3"
---

# Scrapy Deploy

Deploy Scrapy projects to Docker with monitoring and scheduling. Keep this Scrapy-specific; do not turn it into general production pipeline design.

Choose tools only from `../web-scraping-references/references/toolbox.md`.
Local recommendations drift from the registry.

## Context Check

Verify this is a Scrapy project (look for `scrapy.cfg`). If not, tell the user to create one first with `scrapy-build`.

If lifecycle, storage, audit, or risk decisions are still open, resolve them with the user before deployment work.

Read shared references as needed:

- `../web-scraping-references/references/operator-runbook.md`
- `../web-scraping-references/references/storage-policy.md`
- `../web-scraping-references/references/quality-gates.md`

## Deployment: Docker (Recommended)

Auto-detect existing files (Dockerfile, docker-compose.yml) before generating.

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

**Generate docker-compose.yml:**
```yaml
services:
  scraper:
    build: .
    command: ["crawl", "${SPIDER_NAME:-products}"]
    volumes:
      - ./output:/app/output
    environment:
      - LOG_LEVEL=${LOG_LEVEL:-INFO}
    restart: "no"
```

**Generate deploy.sh (SSH deployment):**
Script does: build → save → scp upload → docker load → test run.
Uses env vars: `REMOTE_HOST` (required), `REMOTE_DIR`, `IMAGE_TAG`.

**Generate setup-cron.sh:**
Script SSHes to server, sets up crontab entries for each spider.
Uses env vars: `REMOTE_HOST` (required), `CRON_HOUR`, `SPIDERS`.
Staggers spiders by 5 minutes to avoid overlap.

## Monitoring

After deployment setup, always offer to configure monitoring. Recommended stack:

### 1. Stats JSON Export (always add)

Create `extensions.py` with `StatsJsonExporter` — a Scrapy extension that dumps crawl stats to `output/<spider>/stats/<timestamp>.json` after each run. Serialize datetimes to ISO format.

Register in settings.py:
```python
EXTENSIONS = {
    "extensions.StatsJsonExporter": 501,
}
```

### 2. SpiderMon (add for alerts)

Add `spidermon>=1.21`, `jinja2>=3.1`, `python-dotenv>=1.0` to dependencies.

**IMPORTANT:** SpiderMon's `LocalStorageStatsHistoryCollector` is incompatible with Scrapy 2.14+ (`_persist_stats` signature mismatch). Do NOT set `STATS_CLASS` to it. Use the custom `StatsJsonExporter` instead for stats persistence.

Follow the [shared verdict](../web-scraping-references/references/quality-gates.md).
Copy `../web-scraping-references/scripts/verdict.py` to `base/verdict.py`.
Enable the build fill-rate pipeline for required fields. Keep CoreStats
enabled so the close monitor sees the finish reason. In `monitors.py`:

```python
from spidermon import Monitor, MonitorSuite
from base.verdict import verdict


class CrawlHealthMonitor(Monitor):
    def test_run_quality(self):
        crawler = self.data.crawler
        result = verdict(crawler.stats.get_stats(), crawler.settings.getdict("QUALITY_REQUIRED_FIELDS"))
        crawler.stats.set_value("quality/verdict", result)
        self.assertEqual(result, "trusted", result)


class SpiderCloseMonitorSuite(MonitorSuite):
    monitors = [CrawlHealthMonitor]
```

Register in settings.py:
```python
SPIDERMON_ENABLED = True

EXTENSIONS = {
    "spidermon.contrib.scrapy.extensions.Spidermon": 500,
    "extensions.StatsJsonExporter": 501,
}

SPIDERMON_SPIDER_CLOSE_MONITORS = (
    "monitors.SpiderCloseMonitorSuite",
)
```

### 3. Notifications (optional, env-driven)

SpiderMon supports notifications on both failure AND success. Use `monitors_failed_actions` for errors and `monitors_passed_actions` for successful crawls.

Supported channels:
- **Telegram**: `SendTelegramMessageSpiderFinished` — needs `SPIDERMON_TELEGRAM_SENDER_TOKEN` + `SPIDERMON_TELEGRAM_RECIPIENTS`
- **Slack**: `SendSlackMessageSpiderFinished` — needs `SPIDERMON_SLACK_SENDER_TOKEN` + `SPIDERMON_SLACK_RECIPIENTS`
- **Email**: `SendSmtpEmail` — needs SMTP config

All tokens go in env vars (`.env` file + `python-dotenv`), never hardcoded. If alert env vars are absent, the scraper must still run without alerting.

**IMPORTANT: Conditionally add notification actions** — SpiderMon raises `NotConfigured` if token env var is empty. Use conditional import in `monitors.py`:
```python
_failed_actions: list = []
_passed_actions: list = []
if os.environ.get("SPIDERMON_TELEGRAM_SENDER_TOKEN"):
    from spidermon.contrib.actions.telegram.notifiers import SendTelegramMessageSpiderFinished
    _failed_actions.append(SendTelegramMessageSpiderFinished)
    _passed_actions.append(SendTelegramMessageSpiderFinished)

class SpiderCloseMonitorSuite(MonitorSuite):
    monitors = [CrawlHealthMonitor]
    monitors_failed_actions = _failed_actions
    monitors_passed_actions = _passed_actions
```

Load `.env` in `settings.py`:
```python
from dotenv import load_dotenv
load_dotenv()
```

Add `env_file: .env` to `docker-compose.yml`. Create `.env` with placeholders and add it to `.gitignore`.

## Runbook Alignment

When deploying, update or create the operator README/runbook with:

- smoke/sample and full run commands
- Docker/compose/server/cron/systemd commands
- required env vars and secret names
- output paths for established storage, including feeds, manifest, parsed,
  curated, audit, raw samples, and failures when present
- how to inspect stats JSON, audit reports, and logs
- common deployment failures and first debug step
- when output should not be trusted

## Retention Notes

Document retention for run artifacts:

- manifests and stats JSON
- parsed and curated outputs
- audit reports
- raw samples
- failures

Retention can be manual initially, but the policy must be explicit.

## Monitoring Scale Guide

If user asks about monitoring options, present this progression:
| Scale | Solution |
|---|---|
| Few spiders, simple schedules | Docker + cron + stats JSON |
| Want failure alerts | + SpiderMon with Telegram/Slack |
| Dozens of spiders, dependencies | Docker + Airflow/Celery |
| Full observability | Grafana + Prometheus (overkill for <20 spiders) |
| No infra management | Zyte Scrapy Cloud (managed, paid) |

## Post-Deploy

Verify the deployment works:
1. Run a test crawl on the server
2. Check logs for errors
3. Confirm stats JSON is being saved to `output/<spider>/stats/`
4. Confirm output paths (feeds, plus manifest/parsed/curated/audit when present) still match the runbook
5. Confirm optional alerts are skipped cleanly when env vars are absent
6. Confirm SpiderMon runs and reports status in logs when enabled
