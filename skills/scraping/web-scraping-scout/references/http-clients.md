# HTTP Clients with TLS Fingerprinting

All clients share the same purpose: make HTTP requests that look like a real browser
at the TLS/HTTP2 level. They are interchangeable — pick based on the situation.

## Quick Selection

```
Default                    → curl_cffi (most mature, HTTP/3, production-ready)
Max TLS control needed     → wreq (finest-grained fingerprint control)
httpx-compatible API       → impit (Rust backend, drop-in httpx replacement)
Lightweight / minimal      → primp (simple API, small footprint)
```

## curl_cffi (default)

**Backend:** C (curl-impersonate) | **Async:** Yes | **HTTP/3:** Yes

```bash
uv add curl_cffi
```

### Sync
```python
from curl_cffi.requests import Session

with Session() as s:
    resp = s.get("https://example.com", impersonate="chrome")
    print(resp.text)
```

### Async
```python
from curl_cffi.requests import AsyncSession

async with AsyncSession() as s:
    resp = await s.get("https://example.com", impersonate="chrome")
    print(resp.text)
```

### With proxy
```python
with Session() as s:
    resp = s.get(url, impersonate="chrome", proxies={
        "https": os.environ.get("HTTPS_PROXY"),
    })
```

### Browser profiles
Available: `"chrome"`, `"firefox"`, `"safari"`, `"edge"`. Version-specific:
`"chrome131"`, `"firefox133"`, etc.

---

## wreq (advanced, formerly rnet)

**Backend:** Rust (BoringSSL) | **Async:** Yes

Finest fingerprint control: TLS options, HTTP/2 settings, and many browser
profiles (`wreq.Profile.Chrome137`, `Firefox152`, ...).

```bash
uv add wreq
```

### Async (default)
```python
import wreq

async def fetch():
    client = wreq.Client(emulation=wreq.Profile.Chrome137)
    resp = await client.get("https://example.com")
    return await resp.text()
```

### Blocking
```python
import wreq
import wreq.blocking

client = wreq.blocking.Client(emulation=wreq.Profile.Chrome137)
resp = client.get("https://example.com")
```

`resp.status` is a `StatusCode` object: use `resp.status.as_int()`.

---

## primp (lightweight)

**Backend:** Rust | **Async:** Yes | **Python:** 3.10+

Simple API, smallest footprint. By the author of `duckduckgo_search`.

```bash
uv add primp
```

### Sync
```python
from primp import Client

client = Client(impersonate="chrome_131")
resp = client.get("https://example.com")
```

### Async
```python
from primp import AsyncClient

async with AsyncClient(impersonate="chrome_131") as client:
    resp = await client.get("https://example.com")
```

No HTTP/3, no WebSocket. Use curl_cffi if you need those.

---

## impit (httpx-compatible)

**Backend:** Rust (reqwest/rustls) | **Async:** Yes | **HTTP/3:** Yes

By Apify. API designed as drop-in httpx replacement. Default client in Crawlee Python.

```bash
uv add impit
```

### Sync
```python
from impit import Client

with Client(browser="chrome") as client:
    resp = client.get("https://example.com")
    print(resp.text)
```

### Async
```python
from impit import AsyncClient

async with AsyncClient(browser="chrome") as client:
    resp = await client.get("https://example.com")
    print(resp.text)
```

### With proxy
```python
with Client(browser="chrome", proxy=os.environ.get("HTTPS_PROXY")) as client:
    resp = client.get(url)
```

Best when migrating from httpx — same API patterns. Supports HTTP/1.1, HTTP/2, HTTP/3.

---

## Swapping Clients

All four follow the same pattern: create client → set impersonation → get/post.
To swap, change the import and client creation. The rest of the code stays the same.

```python
# curl_cffi
from curl_cffi.requests import Session
client = Session()
resp = client.get(url, impersonate="chrome")

# wreq
import wreq, wreq.blocking
client = wreq.blocking.Client(emulation=wreq.Profile.Chrome137)
resp = client.get(url)

# primp
from primp import Client
client = Client(impersonate="chrome_131")
resp = client.get(url)

# impit
from impit import Client
client = Client(browser="chrome")
resp = client.get(url)
```

To compare all four on one URL, run `scripts/probe_clients.py` from
`scrapy-build`. It prints which clients pass and the first one in ladder order.

## When HTTP Client Is Not Enough

If TLS fingerprinting alone doesn't bypass protection (still getting 403/captcha),
escalate to browser automation → read `browsers.md`.
