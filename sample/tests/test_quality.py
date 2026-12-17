import asyncio
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock

from scrapy.settings import Settings

from base.quality import QualityPipeline


def test_fill_rate_closes_once_at_minimum():
    async def run():
        close = AsyncMock()
        crawler = SimpleNamespace(
            settings=Settings({"QUALITY_REQUIRED_FIELDS": {"name": None, "price": 1}}),
            stats=Mock(),
            engine=SimpleNamespace(close_spider_async=close),
        )
        pipeline = QualityPipeline.from_crawler(crawler)
        item = {"name": " ", "price": 0}
        for _ in range(49):
            assert pipeline.process_item(item) is item
        close.assert_not_called()
        pipeline.process_item(item)
        close.assert_called_once_with(reason="quality_fill_rate")
        pipeline.process_item(item)
        await asyncio.sleep(0)
        close.assert_awaited_once()
        crawler.stats.set_value.assert_any_call("quality/fill_rate/name", 0)
        crawler.stats.set_value.assert_any_call("quality/fill_rate/price", 1)

    asyncio.run(run())
