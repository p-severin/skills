# Fetch methods

These are common starting methods, not a fixed or exhaustive ladder:

Use uv for package installation. For an existing project, plan any package
manager conversion before approval and apply it only after approval.

| Method | Use when | Page base class |
|---|---|---|
| TLS client handler | Default for both schemes | `WebPage` |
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

## HTTP clients (TLS impersonation)

Use the handler and defaults in [project setup](project-setup.md).
Probe representative URLs together. Require a known value in the response.

```bash
uv run <skill-dir>/../web-scraping-references/scripts/probe_clients.py <url> --expect "<text>"
```

Install the first passing client. Set `HTTP_CLIENT_DOMAINS` to a hostname
mapping such as `{"example.org": "impit"}`. The most specific domain wins.
Request metadata `http_client` overrides the mapping. If none pass, check
the cause and test a browser or API. Save fixtures through Scrapy.

- Scrapy middlewares keep redirects, cookies, retries, and proxies
  (`meta["proxy"]`). The handler disables these features inside clients.
- The handler drops Scrapy's User-Agent. Never rotate user agents for these
  domains. Why: a UA that does not match the TLS fingerprint exposes the bot.
- Set `meta["http_client_profile"]` only when the default `chrome` profile
  fails. Profile names are client-specific (`firefox`, `Chrome137`).
## scrapy-playwright

Use Scrapy 2.20 or newer. Install `scrapy-playwright` and the selected
backend. Keep both scheme handlers. Copy `assets/browser.py` into
`base/browser.py`. Register the browser by name. Route before robots
policy checks and clear the copied selection for robots.txt and redirects
out of the domain. Browser requests have a distinct request fingerprint.

```python
DOWNLOAD_HANDLERS_BY_NAME = {
    "browser": "scrapy_playwright.handler.ScrapyPlaywrightDownloadHandler",
}
PLAYWRIGHT_DOMAINS = ["example.com"]
DOWNLOADER_MIDDLEWARES = {"base.browser.BrowserMiddleware": 90}
PLAYWRIGHT_MAX_PAGES_PER_CONTEXT = 8  # each browser page is heavy
```

- Do not subclass `ScrapyPlaywrightDownloadHandler`.
- Leave `PLAYWRIGHT_CONTEXTS` empty. Why: a startup context opens an idle
  browser before the first request.
- Raise `PLAYWRIGHT_DEFAULT_NAVIGATION_TIMEOUT` if pages time out.
- The warning `Navigating to ... returned None, the response will have
  empty headers and status 200` means the real HTTP status is lost. A
  404 or 500 then looks like 200. Check that pages contain the expected
  content; do not trust the status code on browser-rendered domains.

### Browser configuration

Follow the [registry order](../../web-scraping-references/references/toolbox.md#browsers).
Use one configuration per run. For local launches, copy `assets/providers.py`
to `base/providers.py`. Keep the selected provider and its dependencies.

#### Patchright

Install with `uv add patchright`. If Google Chrome is absent, run
`uv run patchright install chrome`. Use the Chrome TLS family.

```python
PLAYWRIGHT_BROWSER_TYPE = "chromium"
PLAYWRIGHT_LAUNCH_OPTIONS = {"channel": "chrome"}
PLAYWRIGHT_BROWSER_PROVIDER = "base.providers.PatchrightBrowserProvider"
```

#### Camoufox

Run `uv add camoufox && uv run camoufox fetch`. Use the Firefox TLS family.

```python
PLAYWRIGHT_BROWSER_TYPE = "firefox"
PLAYWRIGHT_BROWSER_PROVIDER = "base.providers.CamoufoxBrowserProvider"
```

#### Remote CDP

Use the default provider. Omit local launch options and browser installs.
Read `PLAYWRIGHT_CDP_URL` from the environment. Keep endpoint tokens
out of logs. Check closed binary licenses, keys and concurrency limits
in the registry. For local tests, launch a separate Chrome profile with
`--remote-debugging-port=9222` on loopback only.

```python
import os

PLAYWRIGHT_CDP_URL = os.environ["PLAYWRIGHT_CDP_URL"]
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

## Approved proxies

Keep credentials in a secret store. Supply the proxy URL to the project
as an environment variable. Disable Scrapy proxy rewriting with `HTTPPROXY_ENABLED = False`.
In the project middleware set `request.meta["proxy"] = os.environ["PROXY_URL"]`
only for approved hosts. Keep logs free of credentials. Test on a demo
host and verify the exit region before increasing volume.

## Sticky sessions

Only for approved access. Copy `assets/sessions.py` to `base/sessions.py`.
Register `base.sessions.SessionMiddleware` at 570, before cookie and proxy
processing. On responses it sees decompressed challenges before the retry
middleware. Keep the retry budget. Stop on denied access.

Supply one host per spider and an ordered pool of approved sticky proxy URLs.
Each URL must select a distinct provider session. Example syntax only:
`http://user-session-42:password@proxy.example:8080`. Use the provider’s
format and load credentials from secrets. Never log URLs with secrets.

```python
import os

# Keep credentials in the client proxy URL, away from origin headers.
HTTPPROXY_ENABLED = False
HTTP_SESSIONS = [
    dict(host="example.org", proxy=os.environ[key], client="curl_cffi", profile="chrome")
    for key in ("SESSION_ONE", "SESSION_TWO")
]
```

A block replaces the cookie jar, sticky proxy and fixed profile together.
Late responses from an old session cannot invalidate its successor.
`SESSION_MAX_REQUESTS` defaults to zero (no count limit). Set a positive
count only for a provider with bounded sessions.

## Authorized login

Use the approved login URL and credentials from the environment. Preserve
CSRF fields from the form. Verify a signed-in marker before scheduling
data requests. Never save login responses or credentials in fixtures.

```python
import os
from scrapy import FormRequest, Request

async def start(self):
    yield Request(self.login_url, callback=self.login, meta={"cookiejar": "account"})

async def login(self, response):
    yield FormRequest.from_response(
        response, formdata={"username": os.environ["SITE_USER"],
                            "password": os.environ["SITE_PASSWORD"]},
        meta={"cookiejar": "account"}, callback=self.after_login,
    )
```

For approved cookie input use `Request(..., cookies=cookies)` on the
authorized host. Pass the same cookiejar explicitly to later requests.
Scope bearer headers to the authorized API origin and stop on expiry.

## Authorized browser session handoff

For a permitted sign-in flow, use the named browser handler for the entry
page with `playwright_include_page=True`. Configure the same browser family
in the session settings. Use Chrome for Chrome and Firefox for Camoufox.

In the callback, use `await session_request(response, url)` from
`base.sessions` for the first same-origin HTTPS data request. Set its
callback with `request.replace(callback=self.parse_item)`. The helper asks
`context.cookies([url])` for applicable cookies, including JavaScript cookies
absent from Set-Cookie. It closes the page and retains the jar, profile
and sticky proxy. Close the page in the error callback on navigation failure.

Keep later requests on that session with `http_only=True`. Never log or
save tokens. If a block invalidates the session, stop using its token.
Use the approved entry flow again only if allowed. Stop on access denial.
