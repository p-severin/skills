"""Live TLS check. Never persist the echo response."""

import scrapy
from scrapy.crawler import CrawlerProcess
from scrapy.utils.project import get_project_settings

from base.handlers import CLIENTS


class Transport(scrapy.Spider):
    name = "transport"

    async def start(self):
        yield scrapy.Request("https://tls.peet.ws/api/all", callback=self.verify_default)
        for client in CLIENTS:
            yield scrapy.Request(
                "https://tls.peet.ws/api/clean",
                meta={"http_client": client},
                callback=self.verify,
                dont_filter=True,
            )

    def verify_default(self, response):
        data = response.json()
        assert "4588" in data["tls"]["ja3"].split(",")[3].split("-")
        assert data["tls"]["ja4"].startswith("t13d")
        assert data["http_version"].lower() == "h2"
        assert "Chrome/" in data["user_agent"]
        self.crawler.stats.inc_value("verified/default")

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
    stats = crawler.stats.get_stats()
    sent = sum(v for k, v in stats.items() if k.startswith("http_client/"))
    assert sent == stats["downloader/request_count"]
    for name in [*CLIENTS, "default"]:
        assert crawler.stats.get_value(f"verified/{name}") == 1, name
