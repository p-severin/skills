"""Write one immutable stats snapshot per crawl."""

import json
from datetime import UTC, datetime
from pathlib import Path

from scrapy import signals
from scrapy.exceptions import NotConfigured


class StatsJsonExporter:
    @classmethod
    def from_crawler(cls, crawler):
        if crawler.settings.getbool("_SCRAPY_POET_SAVEFIXTURE"):
            raise NotConfigured
        exporter = cls()
        crawler.signals.connect(exporter.closed, signal=signals.spider_closed)
        return exporter

    def closed(self, spider, reason):
        directory = Path("output") / spider.name / "stats"
        directory.mkdir(parents=True, exist_ok=True)
        timestamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%S.%fZ")
        stats = {**spider.crawler.stats.get_stats(), "finish_reason": reason}
        with (directory / f"{timestamp}.json").open("x", encoding="utf-8") as file:
            json.dump(stats, file, default=lambda value: value.isoformat(), indent=2)
