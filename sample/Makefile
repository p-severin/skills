check:
	uv run --offline --frozen ruff check
	uv run --offline --frozen ty check
	uv run --offline --frozen pytest -q

crawl:
	uv run --frozen scrapy crawl authors -s CLOSESPIDER_ITEMCOUNT=2
