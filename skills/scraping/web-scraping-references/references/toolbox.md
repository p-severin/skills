# Tool registry

Use only the tools the target needs. The date records a version check,
not a promise of target compatibility. Verify the target with a small
sample. Remove failed options. Keep browsers only with Build support.
Read [access order](anti-bot.md) before escalation.

## HTTP transport

| Tool | Status | Verified version | Verified date | Why |
|---|---|---|---|---|
| curl_cffi | default | 0.17.1 | 2026-12-17 | First passing client in the demo probe. |
| wreq | fallback | 0.13.1 | 2026-12-17 | Alternative profile set. |
| impit | fallback | 0.15.4 | 2026-12-17 | Use the numbered profile resolver. |
| primp | fallback | 2.0.2 | 2026-12-17 | Use pinned profile names. |

## Browsers

| Tool | Status | Verified version | Verified date | Why |
|---|---|---|---|---|
| patchright | default | 1.64.4 | 2026-12-17 | Demo crawl passed in real Chrome with `channel="chrome"`. LAB111 exception: first by decision despite failing the strict referee. |
| camoufox | fallback | 0.5.11 | 2026-12-17 | Firefox family. Demo crawl passed with Camoucat 0.5.12 via the Camoufox alias. |
| playwright (bundled Chromium) | fallback | 1.62.0 | 2026-12-17 | JS-only pages without stealth or ARM64 containers (`CHROMIUM=1`). |
| CloakBrowser via CDP | fallback | 0.8.1 | 2026-12-17 | Closed binary. Requires a license key. Free tier allows one session. |

## Proxies

| Tool | Status | Verified version | Verified date | Why |
|---|---|---|---|---|
| Scrapy request proxy metadata | fallback | 2.20.0 | 2026-12-17 | Only for approved proxy access. Set request metadata. |

## Extraction

| Tool | Status | Verified version | Verified date | Why |
|---|---|---|---|---|
| parsel | default | 1.12.1 | 2026-12-17 | Combined selectors. |
| frostwork | default | 0.2.2 | 2026-12-17 | Declarative web-poet fields. |
| chompjs | fallback | unverified | 2026-12-17 | Inline JS objects when `json.loads` fails. |
| extruct | fallback | 0.18.0 | 2026-12-17 | Structured data. |
| selectolax | fallback | 1.0.2 | 2026-12-17 | Measured parse bottleneck. |
| trafilatura | fallback | 2.4.0 | 2026-12-17 | Article text. |

## Normalization

| Tool | Status | Verified version | Verified date | Why |
|---|---|---|---|---|
| attrs | default | 26.1.0 | 2026-12-17 | Item schema and validators. |
| price-parser | fallback | 0.5.1 | 2026-12-17 | Prices with currencies. |
| dateparser | fallback | 1.5.1 | 2026-12-17 | Localized dates. |

## Scrapy ecosystem

| Tool | Status | Verified version | Verified date | Why |
|---|---|---|---|---|
| Scrapy | default | 2.20.0 | 2026-12-17 | Recurring crawls. |
| web-poet | default | 0.25.0 | 2026-12-17 | Page objects and replay. |
| scrapy-poet | default | 0.28.0 | 2026-12-17 | Inject items and capture fixtures. |
| scrapy-playwright | fallback | 0.0.48 | 2026-12-17 | Named browser handler. |
| scrapy-impersonate | existing projects only | 1.11.0 | 2026-12-17 | Preserve proven migrations only. |

## Recon

| Tool | Status | Verified version | Verified date | Why |
|---|---|---|---|---|
| agent-browser | default | 0.45.1 | 2026-12-29 | Records XHR and HAR, isolated or attached over CDP. See [capture steps](../../web-scraping-scout/references/discovery.md#capture-the-network-log). |
| Chrome DevTools MCP | fallback | 1.17.0 | 2026-12-29 | Reads the same requests over CDP when agent-browser fails. |
| Scrapling MCP | fallback | 0.5.4 | 2026-12-17 | Sample responses using a Chrome profile. See [setup](../../web-scraping-scout/references/scrapling-mcp.md). |

For remote CDP, RayoBrowse also requires a closed browser binary.
Check the license and session limits before use. Keep webclaw in recon.

Use HTTP/3 only after Alt-Svc, directly or via a UDP-capable proxy.
Build uses no HTTP/3. Stay in Python unless parsing millions of pages
saturates the CPU in measurements or deployment requires one static binary.
Only then evaluate Rust or Go.
