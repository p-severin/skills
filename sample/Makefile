check:
	uv run --offline --frozen ruff check
	uv run --offline --frozen ty check
	uv run --offline --frozen pytest -q

crawl:
	uv run --frozen scrapy crawl authors -s CLOSESPIDER_ITEMCOUNT=2

image:
	tar -chf - --exclude='__pycache__' Dockerfile pyproject.toml uv.lock scrapy.cfg base | docker build --build-arg CHROMIUM=1 -t scraping-sample -
