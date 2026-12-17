# Platform APIs

Probe only sites that sell products. One probe costs one request, so
probe when unsure. Before you write HTML selectors for a shop's listing
page, probe for these platforms. If one matches, the list page
object parses JSON with `json.loads(self.response.body)`. Probe through `savefixture` only.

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

Detect: write the stub list page object with
`@handle_urls("<domain>/products.json")`, then:

```bash
uv run scrapy savefixture base.pages.<file>.<Prefix>BookListPage \
  "https://<domain>/products.json?limit=250"
```

- Body is JSON with a `"products"` array: the site is Shopify. Keep the
  fixture; it is the list page fixture.
- Anything else, or a failure: not Shopify. A 404 saves no directory;
  delete a directory only if one was saved. Switch `handle_urls` to the
  HTML listing pattern and use HTML.

```python
@handle_urls("example.com/products.json")
class ExampleBookListPage(WebPage, Returns[BookList]):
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

Detect: search the raw HTML listing fixture for `ecwidStoreID`. Search the
raw `<Response>-body.html`. Why: clear-html strips the `<script>` tags
that hold it.

- Store ID: `ecwidStoreID = "..."`, or the number in CDN image URLs
  `d2j6dbq0eux0bg.cloudfront.net/images/{storeId}/...`.
- Public token: first `public_[A-Za-z0-9]+` not scoped to a named app. If
  none exists, use the one under `appsPublicTokens`.
- Category ID: class `ecwid-productBrowser-CategoryPage-{categoryId}`.
- Start URL: `https://app.ecwid.com/api/v3/{storeId}/products?categoryId={categoryId}&enabled=true&limit=100&token={publicToken}`.
  Save the list fixture against this URL.
- `handle_urls`: `"app.ecwid.com/api/v3/{storeId}/products"`. Add
  `app.ecwid.com` to `allowed_domains`.

```python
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

Detect: the raw listing fixture contains `wp-content/plugins/woocommerce`.
The Store API is public and needs no key.

- Start URL: `https://<domain>/wp-json/wc/store/v1/products?per_page=100`.
  Keep a subdirectory install path, for example `/shop/wp-json/...`.
- `handle_urls`: `"<domain>/wp-json/wc/store/v1/products"`.
- Body is a JSON array. A 401, 403, 404, or HTML body means the API is
  disabled: use HTML.
- Paginate with `page=N` until a page has fewer than 100 products.
  `per_page` above 100 or below 1 returns 400.
- Item URLs come from `permalink`. Prices in `prices` are integer strings in
  minor units: divide by `10 ** currency_minor_unit`. Keep
  `currency_code` as the currency.
- The list omits variation prices. Request
  `?type=variation&parent={id}` only when the user needs variations.

```python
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

## No platform found

Use HTML selectors on `WebPage`. Change the fetch method only with evidence.

## Algolia

Use the verified endpoint from discovery, including any site proxy.
Send POST with JSON and the approved application ID and search-only key
in `x-algolia-application-id` and `x-algolia-api-key`. Keep the index,
query and filters from the capture. The first request maps to results[0].

```json
{"requests":[{"indexName":"demo_ecommerce","params":"query=&page=0&hitsPerPage=2"}]}
```

```python
from web_poet import WebPage, Returns, field


class SearchPage(WebPage, Returns[Results]):
    @field
    def names(self) -> list[str]:
        result = json.loads(self.response.body)["results"][0]
        return [hit["name"] for hit in result["hits"]]
```

Define Results with a names list. For pagination, stop before page
`nbPages`. Keep separate result sets for batched queries.
See [request capture](spider.md#convert-a-captured-request).
