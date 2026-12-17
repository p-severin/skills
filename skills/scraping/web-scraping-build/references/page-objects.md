# Items and page objects

Preserve existing behavior outside the requested change. For an approved
migration, follow [the parity rules](existing-projects.md).

## Items for new projects

Define items in `base/items.py` with `@attrs.define`. Do not inherit from
`zyte_common_items`. Why: its fixed schema couples the project to Zyte.

Each record type gets two items:

```python
import attrs


@attrs.define
class Book:  # record item: fields the user asked for
    url: str  # required
    title: str | None = None  # every other field is optional
    price: str | None = None


@attrs.define
class BookList:  # list item: crawl control only
    url: str
    item_urls: list[str] | None = None
    next_page_url: str | None = None
```

- The list item holds `url`, `item_urls`, `next_page_url` (plus an explicit
  `cursor: str | None = None` for cursor-paginated APIs). For HTML listings,
  never store record data on the list item; extract records from detail pages.
  Exception: when a verified search or listing API (such as Algolia or a
  complete JSON endpoint) already returns every required record field, extract
  records directly from that response without extra detail requests.
- Keep prices as decimal strings, not floats. Why: floats lose precision.
- When a field has a raw and a normalized form, keep both. Example:
  `currency_raw = "£"` and `currency = "GBP"`. Why: consumers can audit.

## Imports

```python
from web_poet import Returns, WebPage, field, handle_urls
```

`scrapy_poet` does not export these names.

## Files and names

These layout and naming rules apply to new projects. Preserve existing module
paths and class names during migration.

- Put all page objects of one domain in `base/pages/<domain>.py`, for
  example `books_toscrape_com.py`. Why: a site redesign touches one file.
- Prefix class names with the domain: `BooksToscrapeBookPage`,
  `BooksToscrapeBookListPage`. Why: fixture directories use the class name,
  and two domains must never collide.
- When you rename a class, rename its fixture directory too.

## Page object

```python
from web_poet import Returns, WebPage, css_get, field, handle_urls


@handle_urls("books.toscrape.com/catalogue/")
class BooksToscrapeBookPage(WebPage, Returns[Book]):
    title = field(css_get("h1::text"))

    @field
    def url(self) -> str:
        return str(self.response.url)
```

- For one selector, use declarative `field(css_get(...))` as shown above, or
  `css_getall`, `xpath_get`, and `xpath_getall` from `web_poet`. Add an `out=`
  processor only if it handles `None` safely (plain `str.strip` raises
  `TypeError` on missing elements). If frostwork rejects a selector at class
  definition, use a method.
- Use `@field` methods for combined logic. Never use `@property`.
- For multiple layouts, import `layout_switch` from `web_poet` and decorate
  the registered page with `@layout_switch()` below `@handle_urls`. In
  `get_layout()`, use `self.response.css()` to avoid recursive layout selection
  and return a layout page instance built with `self.response`.
  The selected layout supplies item fields. Keep shared fallbacks on the
  registered page. Save one fixture per layout.
- Declare the item with `Returns[Item]`. Never define `to_item()`.
- `url` returns `str(self.response.url)`. Why: `WebPage.url` is a `@property`
  (so it does not register a field), while `self.response.url` is a
  `ResponseUrl` object, not a `str`. `ty` accepts the `@field` override
  without a suppression comment.
- Wrap `self.response.urljoin(...)` in `str()` too. It returns a
  `RequestUrl` object.
- For new projects, use `WebPage` unless Zyte API is on and the raw fixture
  needs `BrowserPage`. In existing projects, preserve proven response behavior.

## handle_urls

Pass `include` as a non-empty string or iterable of strings. `handle_urls` also
accepts `exclude`, `priority`, `instead_of`, and `to_return`.

```python
@handle_urls(
    include=("site.com/products/", "site.com/p/"),
    exclude="site.com/products/preview/",
    priority=510,
    instead_of=BaseProductPage,
)
class SiteProductPage(WebPage, Returns[Product]): ...
```

1. List and detail URLs differ by path: use a path prefix for each, for
   example `"site.com/shop/"` and `"site.com/products/"`.
2. No path difference: use `"site.com/*"` for both. scrapy-poet picks the
   page object by the `Returns[...]` type the callback asks for.
3. Use `exclude` to preserve exceptions within an included pattern.
4. Preserve existing `priority`, `instead_of`, and `to_return` arguments.

Never pass an empty string or empty iterable. Empty rules cause registry
conflicts or match no intended URL.

## Stubs

Before `savefixture`, write each class with `pass` field bodies:

```python
    @field
    def title(self) -> str | None:
        pass
```

Why: `savefixture` imports the class, so the class must exist. `pass`
returns `None`. `raise NotImplementedError` breaks fixture saving and
crawls.

## Auxiliary data for one item

Inject `HttpClient` into the page object. Keep endpoint details out of the
spider. Use the spider for links that produce separate records.

```python
import attrs
from web_poet import HttpClient, Returns, WebPage, field

from base.items import Book


@attrs.define
class BookWithPrice(WebPage, Returns[Book]):
    http: HttpClient

    @field
    def url(self) -> str:
        return str(self.response.url)

    @field
    async def price(self) -> str | None:
        price = await self.http.get(self.response.urljoin("price"))
        return price.css(".price::text").get()
```

Save the fixture through Scrapy. Check the numbered `HttpClient` request
and response files under `inputs/`. Replay offline before accepting the item.
Replay matches URL, method, headers and body. A timestamp or random token
can break that match. Never commit credentials or session data.
