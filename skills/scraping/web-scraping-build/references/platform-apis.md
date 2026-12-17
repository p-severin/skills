# Platform APIs

Use the verified platform, endpoint and pagination from the
[handoff](../../web-scraping-references/references/handoff.md).
Capture the list fixture through `savefixture`. Parse JSON with
`json.loads(self.response.body)`. If the response contradicts the handoff,
record the mismatch for Scout before switching sources.

Helpers used below:

```python
import json
from urllib.parse import parse_qs, urlencode, urlparse, urlunparse


def with_param(url: str, key: str, value: int) -> str:
    parsed = urlparse(url)
    params = {
        k: v[0] for k, v in parse_qs(parsed.query, keep_blank_values=True).items()
    }
    params[key] = str(value)
    return urlunparse(parsed._replace(query=urlencode(params)))
```

## Shopify

Register `@handle_urls("<domain>/products.json")` on the list page object.
Capture the verified URL and check for a `products` array.

```bash
uv run scrapy savefixture base.pages.<file>.<Prefix>BookListPage \
  "https://<domain>/products.json?limit=250"
```

```python
@handle_urls("example.com/products.json")
class ExampleBookListPage(WebPage, Returns[BookList]):
    @field
    def url(self) -> str:
        return str(self.response.url)

    @field
    def item_urls(self) -> list[str] | None:
        data = json.loads(self.response.body)
        parsed = urlparse(str(self.response.url))
        base = f"{parsed.scheme}://{parsed.netloc}"
        return [
            f"{base}/products/{p['handle']}" for p in data.get("products", [])
        ] or None

    @field
    def next_page_url(self) -> str | None:
        data = json.loads(self.response.body)
        if len(data.get("products", [])) < 250:
            return None
        url = str(self.response.url)
        page = int(parse_qs(urlparse(url).query).get("page", ["1"])[0])
        return with_param(url, "page", page + 1)
```

- Start URL: `https://<domain>/products.json?limit=250`.
- Paginate with `page=N` until a page has fewer than 250 products.
- Never use `since_id`. Why: stores sort by "featured", not by ID, so
  `since_id` repeats the same products.

## Ecwid

Use the verified store ID and category from the handoff. Supply the
public storefront token at runtime. After capturing the fixture, replace the
`token` query parameter with a placeholder in `inputs/HttpResponse-info.json`
and `output.json`, and strip `token` from the emitted `url` field.

- Start URL: `https://app.ecwid.com/api/v3/{storeId}/products?categoryId={categoryId}&enabled=true&limit=100&token={publicToken}`.
  Capture the list fixture against this URL before redacting the saved files.
- `handle_urls`: `"app.ecwid.com/api/v3/{storeId}/products"`. Add
  `app.ecwid.com` to `allowed_domains`.

```python
    @field
    def url(self) -> str:
        parsed = urlparse(str(self.response.url))
        params = {
            k: v[0]
            for k, v in parse_qs(parsed.query, keep_blank_values=True).items()
            if k != "token"
        }
        return urlunparse(parsed._replace(query=urlencode(params)))

    @field
    def item_urls(self) -> list[str] | None:
        data = json.loads(self.response.body)
        return [i["url"] for i in data.get("items", []) if i.get("url")] or None

    @field
    def next_page_url(self) -> str | None:
        data = json.loads(self.response.body)
        offset, count = data.get("offset", 0), data.get("count", 0)
        total, limit = data.get("total", 0), data.get("limit", 100)
        if offset + count >= total:
            return None
        return with_param(str(self.response.url), "offset", offset + limit)
```

## WooCommerce

- Start URL: `https://<domain>/wp-json/wc/store/v1/products?per_page=100`.
  Keep a subdirectory install path, for example `/shop/wp-json/...`.
- `handle_urls`: `"<domain>/wp-json/wc/store/v1/products"`.
- Expect a JSON array. Report a 401, 403, 404 or HTML response as a
  capture failure. These responses alone cannot prove the API is disabled.
- Paginate with `page=N` until a page has fewer than 100 products.
  `per_page` above 100 or below 1 returns 400.
- Item URLs come from `permalink`. Prices in `prices` are integer strings in
  minor units: divide by `10 ** currency_minor_unit`. Keep
  `currency_code` as the currency.
- The list omits variation prices. Request
  `?type=variation&parent={id}` only when the user needs variations.

```python
    @field
    def url(self) -> str:
        return str(self.response.url)

    @field
    def item_urls(self) -> list[str] | None:
        data = json.loads(self.response.body)
        return [p["permalink"] for p in data if p.get("permalink")] or None

    @field
    def next_page_url(self) -> str | None:
        if len(json.loads(self.response.body)) < 100:
            return None
        url = str(self.response.url)
        page = int(parse_qs(urlparse(url).query).get("page", ["1"])[0])
        return with_param(url, "page", page + 1)
```

## Algolia

Use the verified endpoint from discovery, including any site proxy.
Send POST with JSON and the approved application ID and search-only key
in `x-algolia-application-id` and `x-algolia-api-key`. Keep the index,
query and filters from the capture. The first request maps to `results[0]`.

```json
{"requests":[{"indexName":"demo_ecommerce","params":"query=&page=0&hitsPerPage=2"}]}
```

```python
from web_poet import Returns, WebPage, field, handle_urls


@handle_urls("<app-id>-dsn.algolia.net/1/indexes/*/queries")
class ExampleSearchPage(WebPage, Returns[Results]):
    @field
    def url(self) -> str:
        return str(self.response.url)

    @field
    def names(self) -> list[str]:
        result = json.loads(self.response.body)["results"][0]
        return [hit["name"] for hit in result["hits"]]
```

Define `Results` with `url: str` and a `names` list, or extract record items
directly per [page objects](page-objects.md#items-for-new-projects). For
pagination, stop before page `nbPages`. Keep separate result sets for batched
queries.
See [request capture](spider.md#convert-a-captured-request).
