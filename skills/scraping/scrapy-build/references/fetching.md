# Fetch methods

These are common starting methods, not a fixed or exhaustive ladder:

Use uv for package installation. For an existing project, plan any package
manager conversion before approval and apply it only after approval.

| Method | Use when | Page base class |
|---|---|---|
| Scrapy downloader | Default | `WebPage` |
| Client handler (curl_cffi, wreq, impit, primp) | Blocked by TLS fingerprint | `WebPage` |
| scrapy-playwright | Raw response lacks browser-rendered data | `WebPage` |
| Zyte API | New: user approves; existing: preserve | `WebPage` / `BrowserPage` |

For new projects, change methods only after a fixture response or integrated
transport test diagnoses the transport limitation. A failed attempt alone is
not evidence. First exclude bad URLs, DNS failures, expired credentials, and
configuration defects. Existing projects preserve proven methods and services.

- For 403, 429, or a bot-check page, test TLS impersonation or another
  anti-blocking method.
- When browser-visible content is missing, first inspect inline `<script>` JSON.
  If the raw response still lacks the data, test a browser or an API.
- When an existing project has a proven custom transport, preserve it and
  integrate it with `savefixture`.

After a method or response shape changes, save replacement fixtures separately.
Compare old and new outputs on the same variants. Remove old fixtures only
after exact parity passes.

## savefixture lifecycle

Every `savefixture` run loads global project settings. Audit enabled extensions
and pipelines for file, database, network, publish, and notification effects.
Read the Scrapy setting in `from_crawler`:

```python
savefixture = crawler.settings.getbool("_SCRAPY_POET_SAVEFIXTURE")
```

Pass `savefixture` into the constructor. In lifecycle methods such as
`open_spider` and `close_spider`, return before every side effect:

```python
if self.savefixture:
    return
```

Item pipelines must preserve the item:

```python
if self.savefixture:
    return item
```

By default, `savefixture` builds its own request with a simple spider. Pass a
project spider as the third command argument when its `custom_settings` select
the fetch method. Otherwise, configure a download handler, middleware, addon,
or equivalent integration for fixture requests and normal crawls. Use
`setdefault` when one request may opt out. Omit the `spider` argument in
`process_request`; Scrapy deprecates it.

`savefixture` overrides a named spider's `start()`. Audit `spider_idle` and
other spider hooks before using that spider. Guard unrelated work directly:

```python
if self.crawler.settings.getbool("_SCRAPY_POET_SAVEFIXTURE"):
    return
```

Allow only the target request and the page object’s auxiliary requests. Never
alter the page object's item.

Choose the method per domain or request. Domain middlewares act only on hosts
listed in a setting. Other requests fall through to the plain Scrapy
downloader. One JavaScript site must not force a browser on every domain.

```python
# base/middlewares.py
from urllib.parse import urlparse


def host_matches(url: str, domains: set[str]) -> bool:
    host = urlparse(url).hostname or ""
    return any(host == d or host.endswith(f".{d}") for d in domains)
```

## HTTP clients (TLS impersonation)

Four clients imitate browser TLS and HTTP/2 fingerprints. Sites block them
differently. Pick one client per domain from probe evidence:

1. Run the probe on 1-3 URLs of the blocked page type. Pass text that a
   real page contains:
   `uv run <this-skill>/scripts/probe_clients.py <url> --expect "<text>"`
2. Take the `selected:` client. The ladder order is plain, curl_cffi, wreq,
   impit, primp. Why: earlier clients are more mature or already proven.
3. If `selected: plain`, the block is not a TLS fingerprint. Recheck
   headers, rate, and IP type before changing transport.
4. If `selected: none`, test a browser or an API.
5. Install only the selected client, then save the fixture through Scrapy.
   The probe is diagnostic only; it never creates fixture bodies.

Copy `assets/client_handler.py` from this skill to `base/handlers.py`.
Requires Scrapy >= 2.14.

```python
DOWNLOAD_HANDLERS = {
    "http": "base.handlers.ClientDownloadHandler",
    "https": "base.handlers.ClientDownloadHandler",
}
HTTP_CLIENT_DOMAINS = {"example.com": "impit"}  # from the probe
DOWNLOADER_MIDDLEWARES = {"base.middlewares.HttpClientMiddleware": 543}
```

```python
class HttpClientMiddleware:
    def __init__(self, domains: dict[str, str]) -> None:
        self.domains = domains

    @classmethod
    def from_crawler(cls, crawler):
        return cls(crawler.settings.getdict("HTTP_CLIENT_DOMAINS"))

    def process_request(self, request):
        for domain, client in self.domains.items():
            if host_matches(request.url, {domain}):
                request.meta.setdefault("http_client", client)
```

- Requests without `meta["http_client"]` use the plain Scrapy downloader.
- Scrapy middlewares keep redirects, cookies, retries, and proxies
  (`meta["proxy"]`). The handler disables these features inside clients.
- The handler drops Scrapy's User-Agent. Never rotate user agents for these
  domains. Why: a UA that does not match the TLS fingerprint exposes the bot.
- Set `meta["http_client_profile"]` only when the default `chrome` profile
  fails. Profile names are client-specific (`firefox`, `Chrome137`).
- Existing projects with `scrapy-impersonate` keep it. Never register both
  handlers. Why: each one claims `DOWNLOAD_HANDLERS` for the same schemes.

## scrapy-playwright

`uv add scrapy-playwright` plus the chosen backend.

```python
TWISTED_REACTOR = "twisted.internet.asyncioreactor.AsyncioSelectorReactor"
DOWNLOAD_HANDLERS = {
    "http": "scrapy_playwright.handler.ScrapyPlaywrightDownloadHandler",
    "https": "scrapy_playwright.handler.ScrapyPlaywrightDownloadHandler",
}
PLAYWRIGHT_DOMAINS = ["example.com"]
DOWNLOADER_MIDDLEWARES = {"base.middlewares.PlaywrightRequestMiddleware": 543}
PLAYWRIGHT_MAX_PAGES_PER_CONTEXT = 8  # each browser page is heavy
```

```python
class PlaywrightRequestMiddleware:
    def __init__(self, domains: list[str]) -> None:
        self.domains = set(domains)

    @classmethod
    def from_crawler(cls, crawler):
        return cls(crawler.settings.getlist("PLAYWRIGHT_DOMAINS"))

    def process_request(self, request):
        if not host_matches(request.url, self.domains):
            return
        request.meta.setdefault("playwright", True)
        # camoufox manages its own viewport; harmless for patchright
        request.meta.setdefault("playwright_context_kwargs", {"no_viewport": True})
        # camoufox's driver can crash on scripts that throw after `load`
        request.meta.setdefault(
            "playwright_page_goto_kwargs", {"wait_until": "domcontentloaded"}
        )
```

- Do not subclass `ScrapyPlaywrightDownloadHandler`.
- Leave `PLAYWRIGHT_CONTEXTS` empty. Why: a startup context opens an idle
  browser before the first request.
- Raise `PLAYWRIGHT_DEFAULT_NAVIGATION_TIMEOUT` if pages time out.
- The warning `Navigating to ... returned None, the response will have
  empty headers and status 200` means the real HTTP status is lost. A
  404 or 500 then looks like 200. Check that pages contain the expected
  content; do not trust the status code on browser-rendered domains.

### Backend: patchright (default)

`uv add patchright && uv run patchright install chromium`

```python
PLAYWRIGHT_BROWSER_TYPE = "chromium"
PLAYWRIGHT_BROWSER_PROVIDER = "base.providers.PatchrightBrowserProvider"
```

### Backend: camoufox

`uv add camoufox && uv run camoufox fetch`

```python
PLAYWRIGHT_BROWSER_TYPE = "firefox"
PLAYWRIGHT_BROWSER_PROVIDER = "base.providers.CamoufoxBrowserProvider"
```

### base/providers.py

Write only the provider class of the selected backend. Why: ty fails on
imports of an uninstalled backend. Import the backend inside the methods,
as below.

```python
from contextlib import AsyncExitStack

from scrapy_playwright.handler import PERSISTENT_CONTEXT_PATH_KEY, Config


class PatchrightBrowserProvider:
    def __init__(self, config: Config) -> None:
        self.config = config
        self.stack = AsyncExitStack()

    async def start(self) -> None:
        from patchright.async_api import async_playwright

        pw = await self.stack.enter_async_context(async_playwright())
        self.browser_type = pw.chromium

    async def launch_browser(self):
        return await self.browser_type.launch(**self.config.launch_options)

    async def launch_persistent_context(self, context_kwargs: dict):
        return await self.browser_type.launch_persistent_context(**context_kwargs)

    async def close(self) -> None:
        await self.stack.aclose()


class CamoufoxBrowserProvider:
    def __init__(self, config: Config) -> None:
        self.config = config
        self.stack = AsyncExitStack()

    async def start(self) -> None:
        pass

    async def launch_browser(self):
        from camoufox.async_api import AsyncCamoufox

        return await self.stack.enter_async_context(
            AsyncCamoufox(**self.config.launch_options)
        )

    async def launch_persistent_context(self, context_kwargs: dict):
        from camoufox.async_api import AsyncCamoufox

        return await self.stack.enter_async_context(
            AsyncCamoufox(
                persistent_context=True,
                user_data_dir=context_kwargs[PERSISTENT_CONTEXT_PATH_KEY],
                **self.config.launch_options,
            )
        )

    async def close(self) -> None:
        await self.stack.aclose()
```

## Custom methods

A project may use any additional HTTP client, browser, API, download handler,
or request helper that its targets require. Add one only after diagnosed
fixture evidence or an integrated transport test identifies the limitation.

The implementation must:

- run through Scrapy for both `savefixture` and normal crawls
- define domain or request selection explicitly
- preserve status, URL, headers, body, and encoding where available
- bound concurrency, retries, timeouts, and browser resources
- keep credentials in environment variables or the project's secret store
- prove normal crawls and `savefixture` receive equivalent responses

Do not use an ad hoc script to create fixture HTML. Integrate the method first,
then run `scrapy savefixture`.

## Zyte API

For new projects, use Zyte API only when the user asks because it is a paid
service. Existing projects preserve proven Zyte API use. Configure methods per
domain or request. Do not stack multiple transports on one request unless the
integration supports it and fixture tests prove the behavior.

```toml
dependencies = ["scrapy-zyte-api[provider]"]
```

```python
ADDONS = {
    "scrapy_poet.Addon": 300,  # must come before zyte-api
    "scrapy_zyte_api.Addon": 500,
}
CONCURRENT_REQUESTS_PER_DOMAIN = 32
CONCURRENT_REQUESTS = 32 * 1  # 32 x number of domains
DOWNLOAD_DELAY = 0
AUTOTHROTTLE_ENABLED = True
AUTOTHROTTLE_START_DELAY = 0.25
AUTOTHROTTLE_MAX_DELAY = 30
AUTOTHROTTLE_TARGET_CONCURRENCY = 32.0
```

- `scrapy_poet.Addon` comes first so zyte-api can wrap its fingerprinter.
- The `provider` extra is required by `scrapy_zyte_api.Addon`.
- Read the key from `ZYTE_API_KEY` in the environment. Never write it to a
  file. If the key is missing, ask the user. Do not remove the addon or
  silently fall back to another method.
- Higher concurrency is safe here because Zyte spreads the load.
- For new projects, start with `WebPage`. Switch one page object to
  `BrowserPage` only when its raw fixture lacks data. Existing projects preserve
  proven response behavior. Never enable `browserHtml` in settings,
  `ZYTE_API_DEFAULT_PARAMS`, or request meta. The base class controls it.
