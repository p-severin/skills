"""Live TLS check. Never persist the echo response."""

import scrapy
from scrapy.crawler import CrawlerProcess
from scrapy.utils.project import get_project_settings

from base.handlers import CLIENTS


class Transport(scrapy.Spider):
    name = "transport"

    async def start(self):
        for client in CLIENTS:
            yield scrapy.Request(
                "https://tls.peet.ws/api/clean",
                meta={"http_client": client},
                callback=self.verify,
                dont_filter=True,
            )

    def verify(self, response):
        name = response.meta["http_client"]
        groups = response.json()["ja3"].split(",")[3].split("-")
        assert "4588" in groups, name
        self.crawler.stats.inc_value(f"verified/{name}")


if __name__ == "__main__":
    process = CrawlerProcess(get_project_settings())
    crawler = process.create_crawler(Transport)
    process.crawl(crawler)
    process.start()
    assert crawler.stats is not None
    for name in CLIENTS:
        assert crawler.stats.get_value(f"verified/{name}") == 1, name
