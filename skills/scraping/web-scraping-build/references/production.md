# Production layer

For a new project, add these parts only when the user asks for production
output. During an existing-project migration, preserve its production layer.
If an approved uv conversion requires runtime changes, send the new
commands to [Deploy](../../web-scraping-deploy/SKILL.md). Preserve production
behavior during migration.

## Data stages

Follow `../../web-scraping-references/references/lifecycle.md` and
`../../web-scraping-references/references/storage-policy.md`:

- manifest, parsed output, curated output, audit output per run
- stable IDs, source URL, fetched timestamp, run ID, schema version
- raw samples and failures for replay

Implement each stage as an item pipeline or a Scrapy extension. Give
Deploy the output paths and settings for the operator runbook.

## Structured logs (structlog)

`uv add structlog`

For a new project, Scrapy logs through the standard `logging` module and builds
its root formatter from `LOG_ROOT_FORMATTER`. Point that setting at a structlog
formatter. Scrapy's `LOG_LEVEL`, `LOG_FILE`, and closing stats keep working. Do
not set `LOG_ENABLED = False` in this setup.

During an existing-project migration, preserve tested logging behavior.

```python
# base/logs.py
import uuid

import structlog

SHARED = [
    structlog.contextvars.merge_contextvars,
    structlog.stdlib.add_logger_name,
    structlog.stdlib.add_log_level,
    structlog.processors.TimeStamper(fmt="iso", utc=True),
]


def structlog_formatter(settings) -> structlog.stdlib.ProcessorFormatter:
    """Scrapy LOG_ROOT_FORMATTER: JSON lines when LOG_JSON=True."""
    structlog.configure(
        processors=[*SHARED, structlog.stdlib.ProcessorFormatter.wrap_for_formatter],
        logger_factory=structlog.stdlib.LoggerFactory(),
        cache_logger_on_first_use=True,
    )
    structlog.contextvars.bind_contextvars(run_id=uuid.uuid4().hex)
    renderer = (
        structlog.processors.JSONRenderer()
        if settings.getbool("LOG_JSON")
        else structlog.dev.ConsoleRenderer()
    )
    return structlog.stdlib.ProcessorFormatter(
        foreign_pre_chain=SHARED,
        processors=[
            structlog.stdlib.ProcessorFormatter.remove_processors_meta,
            renderer,
        ],
    )
```

```python
# settings.py
LOG_ROOT_FORMATTER = "base.logs.structlog_formatter"
LOG_JSON = False  # production: -s LOG_JSON=True
```

Log your own events with fields:

```python
log = structlog.get_logger(__name__)
log.info("item_dropped", url=item.url, reason="no_price")
```

## SQLite output (opt-in)

For a new project, add SQLite only when the user asks. Otherwise feeds write
JSONL. In an existing project, preserve storage behavior.

- Store record items only. Pass list items through unchanged.
- Read the path from `SQLITE_DB_PATH`, default `output.db`. Build the
  pipeline in `from_crawler`.
- One column per item field. Declare `url TEXT UNIQUE` next to an
  autoincrement `id`. Store list fields as JSON strings.
- Define `open_spider`, `close_spider`, and `process_item` without a
  `spider` argument. Why: Scrapy deprecates it.
- Use one connection and `INSERT OR REPLACE`. Why: SQLite has one writer.

```python
import json
import sqlite3

import attrs

from base.items import Book


class SQLitePipeline:
    def __init__(self, path: str, savefixture: bool) -> None:
        self.path = path
        self.savefixture = savefixture
        self.names = [f.name for f in attrs.fields(Book)]

    @classmethod
    def from_crawler(cls, crawler):
        return cls(
            crawler.settings.get("SQLITE_DB_PATH", "output.db"),
            crawler.settings.getbool("_SCRAPY_POET_SAVEFIXTURE"),
        )

    def open_spider(self) -> None:
        if self.savefixture:
            return
        self.db = sqlite3.connect(self.path)
        cols = ", ".join(
            "url TEXT UNIQUE" if n == "url" else f"{n} TEXT" for n in self.names
        )
        self.db.execute(
            "CREATE TABLE IF NOT EXISTS books "
            f"(id INTEGER PRIMARY KEY AUTOINCREMENT, {cols})"
        )

    def close_spider(self) -> None:
        if self.savefixture:
            return
        self.db.commit()
        self.db.close()

    def process_item(self, item):
        if self.savefixture:
            return item
        if not isinstance(item, Book):
            return item
        values = [
            json.dumps(v) if isinstance(v, list) else v
            for v in attrs.astuple(item, recurse=False)
        ]
        marks = ", ".join("?" for _ in self.names)
        self.db.execute(
            f"INSERT OR REPLACE INTO books ({', '.join(self.names)}) VALUES ({marks})",
            values,
        )
        return item
```

## Other outputs

For CSV, pass `-o "output/%(name)s/%(time)s.csv"` to the crawl.
For S3, install boto3 and pass an S3 URI as another `-o` argument.
Read bucket names and credentials from the environment. Keep feeds off
during fixture capture.

Register only the requested pipeline in `ITEM_PIPELINES`, for example
`{"base.pipelines.SQLitePipeline": 300}`. Combine a feed with a database
when the user needs both. The following alternatives use the SQLite
lifecycle above. Install only the dependencies of the chosen backend.

### Postgres

Install `psycopg2-binary`. Provision `books` with a unique `url` and the item
columns before crawling. Keep `DATABASE_URL` out of source control. The snippet
below ignores duplicate URLs (`ON CONFLICT DO NOTHING`); use an
`ON CONFLICT (url) DO UPDATE SET ...` clause if you need upsert semantics like
SQLite.

```python
import json
import os

import attrs
import psycopg2
from psycopg2 import sql

from base.items import Book


class PostgresPipeline:
    def __init__(self, savefixture: bool) -> None:
        self.savefixture = savefixture
        self.names = [f.name for f in attrs.fields(Book)]

    @classmethod
    def from_crawler(cls, crawler):
        return cls(crawler.settings.getbool("_SCRAPY_POET_SAVEFIXTURE"))

    def open_spider(self) -> None:
        if not self.savefixture:
            self.db = psycopg2.connect(os.environ["DATABASE_URL"])

    def close_spider(self) -> None:
        if not self.savefixture:
            self.db.commit()
            self.db.close()

    def process_item(self, item):
        if self.savefixture or not isinstance(item, Book):
            return item
        values = [
            json.dumps(v) if isinstance(v, list) else v
            for v in attrs.astuple(item, recurse=False)
        ]
        query = sql.SQL("INSERT INTO books ({}) VALUES ({}) ON CONFLICT DO NOTHING").format(
            sql.SQL(", ").join(map(sql.Identifier, self.names)),
            sql.SQL(", ").join(sql.Placeholder() for _ in self.names),
        )
        with self.db.cursor() as cursor:
            cursor.execute(query, values)
        return item
```

### Parquet

Install `pyarrow`. Set `PARQUET_PATH` to a unique path for this run.
For large datasets, convert the completed JSONL feed in batches instead.

```python
from pathlib import Path

import attrs
import pyarrow as pa
import pyarrow.parquet as pq

from base.items import Book


class ParquetPipeline:
    @classmethod
    def from_crawler(cls, crawler):
        instance = cls()
        instance.rows = []
        instance.enabled = not crawler.settings.getbool("_SCRAPY_POET_SAVEFIXTURE")
        instance.path = crawler.settings.get("PARQUET_PATH")
        if instance.enabled and not instance.path:
            raise ValueError("PARQUET_PATH must be set when ParquetPipeline is enabled")
        return instance

    def process_item(self, item):
        if self.enabled and isinstance(item, Book):
            self.rows.append(attrs.asdict(item))
        return item

    def close_spider(self):
        if not self.enabled or not self.rows:
            return
        path = Path(self.path)
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as output:
            pq.write_table(pa.Table.from_pylist(self.rows), output)
```

## Retry challenges and respect server delays

Copy [blocks.py](../assets/blocks.py) to `base/blocks.py` and
[block_markers.py](../../web-scraping-references/scripts/block_markers.py) to
`base/block_markers.py`. Register `base.blocks.BlockMiddleware` at 560 in
`DOWNLOADER_MIDDLEWARES`. On the response path it runs after decompression and
before Scrapy retries. Keep the normal retry budget. Inspect `blocked/<vendor>`
for rejected challenge responses: `BlockMiddleware` retries `200`/`202`
challenges (discarding exhausted pages) and records `blocked/<vendor>` without
retrying on `403`/`405` access denials. For `429` and `503`, the middleware
schedules a delayed retry using `Retry-After` seconds or HTTP dates.

## Stop on low fill rates

For record spiders, copy [quality.py](../assets/quality.py) and
[verdict.py](../../web-scraping-references/scripts/verdict.py) to `base/`.
Set `QUALITY_REQUIRED_FIELDS` per spider using the
[quality gates](../../web-scraping-references/references/quality-gates.md).
Register `base.quality.QualityPipeline` after item validation at 900.
Yield only record items from spiders; keep listing and control objects inside
callbacks so they never enter `QualityPipeline` and lower fill rates.

At `QUALITY_MIN_ITEMS` (default 50), the pipeline starts checking each
item. A failure closes the spider with `quality_fill_rate`. Inspect
`quality/fill_rate/<field>` and the raw fixture before resuming.

## Recurring public crawls

Read the conditional request section of the [handoff](../../web-scraping-references/references/handoff.md).
Enable caching only for recurring public endpoints with ETag or Last-Modified.
If both are absent or unverified, leave it off. Exclude private and session
traffic with `dont_cache=True`. A shared cache could replay private data.

```python
HTTPCACHE_ENABLED = True
HTTPCACHE_SCOPE = "spider"
HTTPCACHE_POLICY = "scrapy.extensions.httpcache.RFC2616Policy"
```

Scrapy 2.20's `RFC2616Policy` does not read `HTTPCACHE_IGNORE_HTTP_CODES`. For
explicit status exclusions (such as `RETRY_HTTP_CODES`), subclass the policy,
reject those statuses in `should_cache_response`, and delegate the rest.
Persist the cache directory between runs. Keep separate caches for
incompatible request fingerprints.

On stale entries Scrapy sends `If-None-Match` or `If-Modified-Since`.
A 304 refreshes headers and reuses the saved body. Compare two runs of
the same spider. Count bytes before cache substitution by placing
`scrapy.downloadermiddlewares.httpcache.HttpCacheMiddleware` at 810,
before the existing stats middleware. Do not register a second collector. Otherwise
stats can count the replayed 200 body. Check the server log for 304.

## Deploy

Docker, cron, stats JSON, and alerts belong to `web-scraping-deploy`.
