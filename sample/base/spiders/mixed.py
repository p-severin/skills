"""Live transport smoke test on two demo hosts."""

import scrapy


class Mixed(scrapy.Spider):
    name = "mixed"

    @classmethod
    def update_settings(cls, settings):
        super().update_settings(settings)
        settings.setdict(
            {
                "DOWNLOAD_HANDLERS_BY_NAME": {
                    "browser": "scrapy_playwright.handler.ScrapyPlaywrightDownloadHandler",
                },
                "PLAYWRIGHT_DOMAINS": ["quotes.toscrape.com"],
                "DOWNLOADER_MIDDLEWARES": {
                    **settings.getdict("DOWNLOADER_MIDDLEWARES"),
                    "base.browser.BrowserMiddleware": 90,
                },
            },
            priority="spider",
        )

    async def start(self):
        for url in ("https://quotes.toscrape.com/js/", "https://books.toscrape.com/"):
            yield scrapy.Request(url, callback=self.extract)

    async def extract(self, response):
        if response.meta.get("playwright"):
            value = response.css(".quote .text::text").get()
        else:
            value = response.css("article h3 a::attr(title)").get()
        if not value:
            raise ValueError(f"No demo record at {response.url}")
        yield {"url": response.url, "value": value}
