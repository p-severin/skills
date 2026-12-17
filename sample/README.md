# Scrapy sample

Run `uv sync --frozen` here once. Run `make check` offline.
Run `make crawl` locally for one list, two author links and crawl stats.
Run `uv run python transport.py` for live TLS and request count checks. Never commit its response.

For a mixed crawl, run `uv run playwright install chromium` once, then
`uv run scrapy crawl mixed`. Expect one JS quote, one book, two robots.txt
requests and three TLS requests including both robots.txt downloads.

For approved browser tests, run one command at a time. Install Chrome
first and run `uv run camoufox fetch` before the Firefox test.
For CDP, use a separate local Chrome profile listening on loopback.

```sh
uv run scrapy crawl mixed -s PLAYWRIGHT_BROWSER_PROVIDER=base.providers.PatchrightBrowserProvider -s 'PLAYWRIGHT_LAUNCH_OPTIONS={"channel":"chrome"}'
uv run scrapy crawl mixed -s PLAYWRIGHT_BROWSER_TYPE=firefox -s PLAYWRIGHT_BROWSER_PROVIDER=base.providers.CamoufoxBrowserProvider -s 'PLAYWRIGHT_LAUNCH_OPTIONS={"headless":true}'
uv run scrapy crawl mixed -s PLAYWRIGHT_CDP_URL=http://127.0.0.1:9222
```

To refresh the Algolia example, set DEMO_SEARCH_KEY to the search-only
key in [Algolia’s public Vue demo](https://www.algolia.com/developers/web-instantsearch-vue).
Run the following command. Never commit the key.

```sh
uv run scrapy savefixture base.pages.algolia.SearchPage 'https://b1g2gm9ng0-dsn.algolia.net/1/indexes/*/queries'
```

Run `make image` here to build the mixed spider's default Chromium image.
The tar stream resolves asset links and excludes the local environment.
Run `docker run --rm scraping-sample crawl mixed -s DOWNLOAD_TIMEOUT=20`.
When enabling additional local backends, include their build flags from
[deployment](../skills/scraping/web-scraping-deploy/SKILL.md).

For revalidation, serve a freshly touched HTML fixture as index.html with
`python3 -m http.server 18758 --bind 127.0.0.1` from a temporary directory.
Run `uv run scrapy crawl revalidate -s HTTPCACHE_DIR=<absolute-temp-path>`
twice from sample. Reuse the cache path. Expect 304 and fewer downloaded
bytes on the second run, with the same item size.
