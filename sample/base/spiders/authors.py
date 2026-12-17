from typing import ClassVar

import scrapy

from base.items import Author, AuthorList


class Authors(scrapy.Spider):
    name = "authors"
    allowed_domains = ("quotes.toscrape.com",)
    urls: ClassVar = ["https://quotes.toscrape.com/"]

    async def start(self):
        for url in self.urls:
            yield scrapy.Request(url, callback=self.parse)

    async def parse(self, response, listing: AuthorList):  # ty: ignore[incompatible-mutable-override]
        for url in (listing.item_urls or [])[:2]:
            yield response.follow(url, callback=self.parse_item)

    async def parse_item(self, _, item: Author):
        yield item
