# Scrapy sample

Run `uv sync --frozen` here once. Run `make check` offline.
Run `make crawl` locally for one list, two author links and crawl stats.
Run `uv run python transport.py` for live TLS and request count checks. Never commit its response.

For a mixed crawl, run `uv run playwright install chromium` once, then
`uv run scrapy crawl mixed`. Expect one JS quote, one book, two robots.txt
requests and three TLS requests including both robots.txt downloads.
