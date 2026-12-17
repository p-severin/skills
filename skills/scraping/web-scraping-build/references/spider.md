# Spider

For a new project, use one spider per record type. All domains for that record
share the spider. During an approved existing-project migration, preserve
working spider boundaries and request helpers. Change only injection points
required for web-poet, while preserving behavior.

```python
from typing import ClassVar

import scrapy

from base.items import Book, BookList


class BooksSpider(scrapy.Spider):
    name = "books"
    allowed_domains = ("books.toscrape.com",)
    urls: ClassVar[list[str]] = [
        "https://books.toscrape.com/catalogue/category/books_1/index.html",
    ]

    async def start(self):
        for url in self.urls:
            yield scrapy.Request(url, callback=self.parse)

    async def parse(  # ty: ignore[incompatible-mutable-override]
        self, response, listing: BookList
    ):
        for url in listing.item_urls or []:
            yield response.follow(url, callback=self.parse_item)
        if listing.next_page_url:
            yield response.follow(listing.next_page_url, callback=self.parse)

    async def parse_item(self, _, item: Book):
        yield item
```

- Import items only, never page objects. Why: scrapy-poet finds the page
  object through `handle_urls`, so the spider never names a domain.
- In new projects, make every callback `async def`.
- In new projects, use `async def start()` with a `urls` list, not
  `start_urls`. If you scaffold with `scrapy genspider`, replace its generated
  `start_urls` and synchronous `parse` with `async def start()` and typed
  callbacks. A new start URL then needs one list entry.
- Existing projects may preserve tested synchronous callbacks and start logic.
- Suppress `parse`'s mutable-override diagnostic. Why: scrapy-poet injects the
  required item parameter, which intentionally narrows Scrapy's base signature.
- In new projects, use `scrapy.Request` only in `start()` and
  `response.follow()` in callbacks. Existing projects may preserve a tested
  request helper. `follow` resolves relative URLs.
- Name an unused response parameter `_`. Do not use `DummyResponse`.
- Write `allowed_domains` as a tuple and annotate `urls` with `ClassVar`.
  Why: avoids mutable class defaults (flagged by Ruff `RUF012` when enabled),
  and ty rejects `ClassVar` on `allowed_domains`, which `Spider` declares
  itself.

## Adding a domain

1. Use the verified transport for the new domain. Follow the
   [Build workflow](../SKILL.md#workflow) for page objects and fixtures.
2. Append start URLs to `urls`.
3. Add the hostname to `allowed_domains`.
4. Update `CONCURRENT_REQUESTS` in `settings.py` for the new domain count.
5. Rename the spider class and file if the name no longer fits its scope.

## API pagination

For link pagination, use the list callback above. For numbered pages,
build the next URL in the list page object and stop at the last page.
For a cursor API, map its cursor into the list item. Stop on missing or
repeated cursors. Use the verified payload shape. Example for a JSON API:

```python
from scrapy.http import JsonRequest

async def start(self):
    for url in self.urls:
        yield JsonRequest(
            url,
            data={"limit": 20},
            callback=self.parse_page,
            cb_kwargs={"seen": set()},
        )

async def parse_page(self, response, listing: ProductList, seen: set[str]):
    for url in listing.item_urls or []:
        yield response.follow(url, callback=self.parse_item)
    cursor = listing.cursor
    if cursor and cursor not in seen:
        seen.add(cursor)
        yield JsonRequest(
            response.url,
            data={"limit": 20, "after": cursor},
            callback=self.parse_page,
            cb_kwargs={"seen": seen},
        )
```

Track `seen` per listing via `cb_kwargs` (not a single spider-wide set) so
concurrent listings do not collide. Extend the item schema explicitly for
a cursor that cannot be represented as a next link. For infinite scroll
without an endpoint, bound browser actions by a record limit and stop
when the last record ID stops changing.

## Convert a captured request

Remove cookies, credentials and personal data from Copy as cURL first.
Scrapy 2.20 takes a positional command. The `scrapy genrequest --curl`
form fails with an unknown option. Pass one quoted string:

```bash
uv run scrapy genrequest 'curl https://example.org/search -H "Content-Type: application/json" --data "{}"'
```

Check the generated method, URL, body and required headers. Remove browser
headers supplied by the transport. Keep secrets in the environment.
For fixture capture, use a project downloader middleware to replace only
the matching savefixture GET with the verified request. Preserve callback
and metadata with `request.replace`. Guard against replacing the POST again.
