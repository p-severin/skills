"""Scrapy download handler for TLS-impersonating HTTP clients.

Copy to `base/handlers.py`. Requires Scrapy >= 2.20. Install only the clients
the project selects. Request metadata overrides domain and default settings.

    meta["http_client"] = "curl_cffi" | "wreq" | "impit" | "primp"
    meta["http_client_profile"] = "chrome"  # optional, client-specific name

Scrapy middlewares keep redirects, cookies, and retries; the underlying TLS
clients decode responses and receive `meta["proxy"]` directly. Each client
runs with redirects and cookie storage disabled, and Scrapy's User-Agent
header is dropped so each client sends its own browser-matching User-Agent.
"""

from __future__ import annotations

import asyncio
from datetime import timedelta
from typing import Any, cast, get_args
from urllib.parse import urlsplit

from scrapy import Request
from scrapy.http import Headers, Response
from scrapy.responsetypes import responsetypes

from .profiles import profile_for

# The client already decoded the body and set its own browser-matching headers.
DROP_RESPONSE = {b"content-encoding", b"content-length", b"transfer-encoding"}
DROP_REQUEST = {"user-agent", "accept-encoding", "proxy-authorization"}

ResponseParts = tuple[int, list[tuple[str, str]], bytes]


class ClientDownloadHandler:
    lazy = False

    def __init__(self, crawler) -> None:
        self.stats = crawler.stats
        self.default = crawler.settings.get("HTTP_CLIENT_DEFAULT", "curl_cffi")
        self.domains = crawler.settings.getdict("HTTP_CLIENT_DOMAINS")
        self.clients: dict[tuple[str, str, str | None], Any] = {}

    @classmethod
    def from_crawler(cls, crawler):
        return cls(crawler)

    async def download_request(self, request: Request) -> Response:
        host = urlsplit(request.url).hostname or ""
        name = request.meta.get("http_client")
        if not name:
            while host and host not in self.domains:
                host = host.partition(".")[2]
            name = self.domains.get(host, self.default)
        self.stats.inc_value(f"http_client/{name}")
        profile = profile_for(name, request.meta.get("http_client_profile") or "chrome")
        proxy = request.meta.get("proxy")
        key = (name, profile, proxy)
        if key not in self.clients:
            self.clients[key] = CLIENTS[name][0](profile, proxy)
        headers = {
            k: v for k, v in request.headers.to_tuple_list() if k.lower() not in DROP_REQUEST
        }
        timeout = float(request.meta.get("download_timeout", 180))
        try:
            status, raw_headers, body = await CLIENTS[name][1](
                self.clients[key], request.method, request.url, headers, request.body or None, timeout
            )
        except Exception as exc:  # client errors share no base class; OSError subclasses are retried
            if isinstance(exc, (TimeoutError, asyncio.TimeoutError)) or "timeout" in type(exc).__name__.lower():
                raise TimeoutError(f"{name}: {exc}") from exc
            raise ConnectionError(f"{name}: {exc}") from exc
        out = Headers()
        for k, v in raw_headers:
            if k.lower().encode() not in DROP_RESPONSE:
                out.appendlist(k, v)
        cls = responsetypes.from_args(headers=out, url=request.url, body=body)
        return cls(
            url=request.url, status=status, headers=out, body=body, request=request, protocol=name
        )

    async def close(self) -> None:
        results = await asyncio.gather(
            *(CLIENTS[name][2](client) for (name, _, _), client in self.clients.items()),
            return_exceptions=True,
        )
        self.clients.clear()
        errors = [result for result in results if isinstance(result, Exception)]
        if errors:
            raise ExceptionGroup("HTTP clients failed to close", errors)


# Each client: (create(profile, proxy), send(client, ...) -> ResponseParts, close(client))


def _curl_create(profile: str, proxy: str | None):
    from curl_cffi.requests import AsyncSession

    return AsyncSession(impersonate=profile, proxy=proxy, allow_redirects=False, discard_cookies=True)


async def _curl_send(client, method, url, headers, body, timeout) -> ResponseParts:
    r = await client.request(method, url, headers=headers, data=body, timeout=timeout)
    return r.status_code, list(r.headers.multi_items()), r.content


async def _curl_close(client) -> None:
    await client.close()


def _wreq_create(profile: str, proxy: str | None):
    import wreq

    kwargs: dict[str, Any] = {
        "emulation": getattr(wreq.Profile, profile),
        "cookie_store": False,
        "redirect": wreq.redirect.Policy.none(),
    }
    if proxy:
        kwargs["proxies"] = [wreq.Proxy.all(proxy)]
    return wreq.Client(**kwargs)


async def _wreq_send(client, method, url, headers, body, timeout) -> ResponseParts:
    import wreq

    kwargs: dict[str, Any] = {"headers": headers, "timeout": timedelta(seconds=timeout)}
    if body:
        kwargs["body"] = body
    r = await client.request(getattr(wreq.Method, method), url, **kwargs)
    pairs = [(bytes(k).decode("latin-1"), bytes(v).decode("latin-1")) for k, v in r.headers]
    return r.status.as_int(), pairs, bytes(await r.bytes())


async def _wreq_close(client) -> None:
    pass  # wreq releases its pool when the client is garbage-collected


def _impit_create(profile: str, proxy: str | None):
    import impit

    if profile not in get_args(impit.Browser):
        raise ValueError(f"Unknown impit profile {profile}")

    return impit.AsyncClient(browser=cast(impit.Browser, profile), proxy=proxy, follow_redirects=False)


async def _impit_send(client, method, url, headers, body, timeout) -> ResponseParts:
    r = await client.request(method, url, headers=headers, content=body, timeout=timeout)
    return r.status_code, list(r.headers.multi_items()), r.content


async def _impit_close(client) -> None:
    await client.__aexit__(None, None, None)  # impit has no aclose()


def _primp_create(profile: str, proxy: str | None):
    import primp

    return primp.AsyncClient(
        impersonate=profile, proxy=proxy, follow_redirects=False, cookie_store=False
    )


async def _primp_send(client, method, url, headers, body, timeout) -> ResponseParts:
    r = await client.request(method, url, headers=headers, content=body, timeout=timeout)
    # primp joins repeated headers (Set-Cookie) with newlines.
    pairs = [(k, part) for k, v in r.headers.items() for part in v.split("\n")]
    return r.status_code, pairs, r.content


async def _primp_close(client) -> None:
    pass  # primp has no async close


CLIENTS = {
    "curl_cffi": (_curl_create, _curl_send, _curl_close),
    "wreq": (_wreq_create, _wreq_send, _wreq_close),
    "impit": (_impit_create, _impit_send, _impit_close),
    "primp": (_primp_create, _primp_send, _primp_close),
}
