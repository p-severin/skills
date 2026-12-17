from typing import ClassVar

import scrapy

from base.items import Author, AuthorList


class Authors(scrapy.Spider):
    name = "authors"
    allowed_domains = ("quotes.toscrape.com",)
    urls: ClassVar = ["https://quotes.toscrape.com/"]

    @classmethod
    def update_settings(cls, settings):
        super().update_settings(settings)
        settings.set(
            "QUALITY_REQUIRED_FIELDS", {"name": None, "url": 1.0}, priority="spider"
        )

    async def start(self):
        for url in self.urls:
            yield scrapy.Request(url, callback=self.parse)

    async def parse(self, response, listing: AuthorList):  # ty: ignore[incompatible-mutable-override]
        for url in (listing.item_urls or [])[:2]:
            yield response.follow(url, callback=self.parse_item)

    async def parse_item(self, _, item: Author):
        yield item
