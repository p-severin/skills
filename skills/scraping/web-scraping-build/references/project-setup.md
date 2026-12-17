# New-project setup

Use this layout only for a new project. For extensions, keep the existing
structure. Follow [the migration procedure](existing-projects.md) only
when the request includes a migration.

## Layout

```
<root>/
├── pyproject.toml
├── scrapy.cfg
├── .gitignore
├── scripts/clean_fixture.py        # copied from this skill, never rewritten
├── base/                           # all source lives in the project package
│   ├── settings.py
│   ├── handlers.py                 # copied from assets/client_handler.py
│   ├── profiles.py                 # copied from web-scraping-references
│   ├── block_markers.py            # copied from web-scraping-references
│   ├── items.py
│   ├── middlewares.py              # only when a fetch method needs one
│   ├── pipelines.py
│   ├── pages/__init__.py
│   ├── pages/<domain>.py           # one file per domain
│   └── spiders/<record>.py         # one spider per record type
├── tests/fixtures/<page-object-fqn>/test-N/
└── output/<spider>/<time>.jsonl
```

Name the package `base` unless the user gives a name. Why: domain names
belong to page objects and spiders, so the scaffold stays reusable.

## Create (step 1)

```bash
uv init --bare
uv add 'scrapy>=2.20' 'scrapy-poet>=0.28' 'web-poet>=0.25' attrs clear-html curl_cffi
uv add --dev pytest ruff ty
uv run scrapy startproject base .
cp <skill-dir>/assets/client_handler.py base/handlers.py
cp <skill-dir>/../web-scraping-references/scripts/profiles.py base/
cp <skill-dir>/../web-scraping-references/scripts/block_markers.py base/
mkdir -p scripts && cp <skill-dir>/scripts/clean_fixture.py scripts/
printf '.venv/\n__pycache__/\n.pytest_cache/\n.ruff_cache/\noutput/\n' > .gitignore
```

Append this section at the end of `pyproject.toml`:

```toml
[tool.pytest.ini_options]
pythonpath = ["."]
addopts = "--web-poet-field-mode=per-field"
```

Why: pytest must import `base` while it collects fixture tests.

Add fetch-method packages only when that method is chosen ([fetching.md](fetching.md)).
`clear-html` is a direct dependency because [clean_fixture.py](../scripts/clean_fixture.py) imports it.

## Replace templates (step 2)

`startproject` writes template code that conflicts with this method:

- `items.py`: delete the template item. Write the real items when mapping
  required fields.
- `middlewares.py`: delete the file. The template classes use the
  deprecated `spider` argument. Create the file again only for a fetch
  method.
- `pipelines.py`: delete the template pipeline and its unused import.
- `settings.py`: replace the template `ADDONS = {}`,
  `CONCURRENT_REQUESTS_PER_DOMAIN`, and `DOWNLOAD_DELAY` with the values
  below. Keep one assignment per setting.

## settings.py

```python
ADDONS = {
    "scrapy_poet.Addon": 300,
}
SCRAPY_POET_DISCOVER = ["base.pages"]
SCRAPY_POET_TESTS_DIR = "tests/fixtures"
ROBOTSTXT_OBEY = True
HTTP_CLIENT_DEFAULT = "curl_cffi"
HTTP_CLIENT_DOMAINS = {}
USER_AGENT = None
ROBOTSTXT_USER_AGENT = "Scrapy"  # robots policy matching needs a non-null agent
DEFAULT_REQUEST_HEADERS = {}
DOWNLOAD_HANDLERS = dict.fromkeys(("http", "https"), "base.handlers.ClientDownloadHandler")

# Direct fetch (no Zyte API): stay polite, the site sees every request.
CONCURRENT_REQUESTS_PER_DOMAIN = 8
CONCURRENT_REQUESTS = 8 * 1  # 8 x number of domains; update per domain
DOWNLOAD_DELAY = 0.5  # AutoThrottle lower bound
AUTOTHROTTLE_ENABLED = True
AUTOTHROTTLE_START_DELAY = 1
AUTOTHROTTLE_MAX_DELAY = 30
AUTOTHROTTLE_TARGET_CONCURRENCY = 2.0
```

- `ADDONS` wires middlewares and the request fingerprinter. Do not set
  `DOWNLOADER_MIDDLEWARES`, `SPIDER_MIDDLEWARES`, or
  `REQUEST_FINGERPRINTER_CLASS` for scrapy-poet by hand. Why: the addon
  owns the order, and manual copies break when the package changes.
- Without `SCRAPY_POET_DISCOVER`, page objects never register and
  injection silently does nothing.
- Without `SCRAPY_POET_TESTS_DIR`, `savefixture` writes `fixtures/` at the
  root, outside `tests/`.
- Do not set `FEEDS` in `settings.py`. Why: `savefixture` and
  `scrapy fetch` run internal spiders, and a global feed writes stray
  output files for them. Pass the feed with `-o` instead (below).
- Other fetch methods may change concurrency. See [fetching.md](fetching.md).

## Run modes

```bash
# sample
uv run scrapy crawl <spider> -s CLOSESPIDER_ITEMCOUNT=20 -o "output/%(name)s/%(time)s.jsonl"
# full
uv run scrapy crawl <spider> -o "output/%(name)s/%(time)s.jsonl"
```

Each run writes a new file and never overwrites a previous run. Run the
sample mode after every change. Run the full mode only when the user
asks. `CLOSESPIDER_ITEMCOUNT` stops the crawl near the limit, not exactly
at it.

## Code style

Write modern, typed Python that passes `ruff`, `ty`, and the conventions below:

- Use `str | None`, not `Optional[str]`.
- Do not end a function with `return None` when it returns nothing.
- Annotate mutable class attributes such as `urls` with `ClassVar`.

## Verify

```bash
uv run ruff check --fix && uv run ruff format
uv run ty check
uv run pytest
uv run scrapy crawl <spider> -s CLOSESPIDER_ITEMCOUNT=20 -o "output/%(name)s/%(time)s.jsonl"
```

Then open the newest `output/<spider>/*.jsonl`. Check that each requested
field has values and that `url` values are unique.
