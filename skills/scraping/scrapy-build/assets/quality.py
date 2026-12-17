"""Measure required fields and close once without blocking the pipeline."""

import asyncio
from collections import Counter

from itemadapter import ItemAdapter

from .verdict import filled, minimums


class QualityPipeline:
    def __init__(self, crawler):
        self.crawler = crawler
        self.required = minimums(crawler.settings.getdict("QUALITY_REQUIRED_FIELDS"))
        self.minimum_items = crawler.settings.getint("QUALITY_MIN_ITEMS", 50)
        self.count = 0
        self.present = Counter()
        self.closing = None

    @classmethod
    def from_crawler(cls, crawler):
        return cls(crawler)

    def process_item(self, item):
        if self.crawler.settings.getbool("_SCRAPY_POET_SAVEFIXTURE"):
            return item
        record = ItemAdapter(item)
        self.count += 1
        failed = False
        for field, threshold in self.required.items():
            self.present[field] += int(filled(record.get(field)))
            rate = self.present[field] / self.count
            self.crawler.stats.set_value(f"quality/fill_rate/{field}", rate)
            failed |= rate < threshold
        if failed and self.count >= self.minimum_items and self.closing is None:
            # Awaiting shutdown here would make the engine wait on this item.
            self.closing = asyncio.create_task(
                self.crawler.engine.close_spider_async(reason="quality_fill_rate")
            )
        return item
