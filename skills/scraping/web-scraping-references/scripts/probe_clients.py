# /// script
# requires-python = ">=3.11"
# dependencies = ["curl_cffi", "wreq", "impit", "primp", "playwright", "camoufox", "patchright"]
# ///
"""Fetch URLs with each HTTP client and print which ones pass.

Usage: uv run probe_clients.py URL [URL ...] --expect "text on the page"

A client passes a URL when the status is 2xx, no bot-check marker appears,
and every --expect string is in the body. Stops at the first client in ladder
order that passes every URL unless --all is set, and reports uncompressed body
bytes plus ETag/Last-Modified cache validators. Diagnostic only: fixtures still
come from `scrapy savefixture` through the integrated handler.
"""

import argparse
import asyncio
import os
import sys
import time
from contextlib import AsyncExitStack
from datetime import timedelta

sys.dont_write_bytecode = True
from block_markers import classify  # noqa: E402
from profiles import profile_for  # noqa: E402

LADDER = ["curl_cffi", "wreq", "impit", "primp"]


BROWSERS = ["patchright", "camoufox", "cdp"]


async def render(name, url, timeout):
    async with AsyncExitStack() as stack:
        if name == "camoufox":
            from camoufox.async_api import AsyncCamoufox

            browser = await stack.enter_async_context(AsyncCamoufox(headless=True))
        elif name == "patchright":
            from patchright.async_api import async_playwright

            driver = await stack.enter_async_context(async_playwright())
            browser = await driver.chromium.launch(channel="chrome")
            stack.push_async_callback(browser.close)
        else:
            from playwright.async_api import async_playwright

            driver = await stack.enter_async_context(async_playwright())
            browser = await driver.chromium.connect_over_cdp(
                os.environ["PLAYWRIGHT_CDP_URL"]
            )
        context = await browser.new_context()
        stack.push_async_callback(context.close)
        page = await context.new_page()
        response = await page.goto(
            url, wait_until="domcontentloaded", timeout=timeout * 1000
        )
        if response is None:
            raise ValueError("No navigation response")
        headers = [(h["name"], h["value"]) for h in await response.headers_array()]
        return response.status, headers, (await page.content()).encode()


async def fetch(name: str, url: str, timeout: float):
    if name in BROWSERS:
        return await render(name, url, timeout)
    if name == "curl_cffi":
        from curl_cffi.requests import AsyncSession

        async with AsyncSession(impersonate=profile_for(name)) as s:
            r = await s.get(url, timeout=timeout)
            return r.status_code, r.headers.multi_items(), r.content
    if name == "wreq":
        import wreq

        r = await wreq.Client(emulation=getattr(wreq.Profile, profile_for(name))).get(
            url, timeout=timedelta(seconds=timeout)
        )
        pairs = [
            (bytes(k).decode("latin1"), bytes(v).decode("latin1")) for k, v in r.headers
        ]
        return r.status.as_int(), pairs, bytes(await r.bytes())
    if name == "impit":
        import impit

        async with impit.AsyncClient(
            browser=profile_for(name), follow_redirects=True
        ) as c:
            r = await c.get(url, timeout=timeout)
            return r.status_code, r.headers.multi_items(), r.content
    import primp

    r = await primp.AsyncClient(impersonate=profile_for(name)).get(url, timeout=timeout)
    # primp joins repeated headers (Set-Cookie) with newlines.
    pairs = [(k, part) for k, v in r.headers.items() for part in v.split("\n")]
    return r.status_code, pairs, r.content


async def probe(
    name: str, url: str, expect: list[str], timeout: float
) -> tuple[bool, str]:
    start = time.monotonic()
    try:
        status, headers, body = await asyncio.wait_for(
            fetch(name, url, timeout), timeout
        )
    except Exception as exc:
        return False, f"error {type(exc).__name__}"
    text = body.decode("utf-8", "replace").lower()
    vendor, blocked = classify(status, headers, body)
    missing = [e for e in expect if e.lower() not in text]
    ok = 200 <= status < 300 and not blocked and not missing
    header_names = {k.lower() for k, _ in headers}
    validators = [h for h in ("etag", "last-modified") if h in header_names]
    cache_tag = ",".join(validators) if validators else "none"
    detail = f"{status} {len(body):>8}B {time.monotonic() - start:5.1f}s cache:{cache_tag}"
    if vendor:
        detail += f" vendor:{vendor}"
    if blocked:
        detail += " blocked"
    if missing:
        detail += f" missing:{','.join(missing)}"
    return ok, detail


async def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("urls", nargs="+")
    parser.add_argument(
        "--expect", action="append", default=[], help="text that must be in the body"
    )
    parser.add_argument("--timeout", type=float, default=30)
    parser.add_argument(
        "--browsers", action="store_true", help="include approved browser tests"
    )
    parser.add_argument(
        "--all",
        action="store_true",
        help="test every client instead of stopping at the first pass",
    )
    args = parser.parse_args()
    if bad := [u for u in args.urls if not u.startswith(("http://", "https://"))]:
        parser.error(f"only http(s) URLs: {bad}")
    ladder = LADDER.copy()
    if args.browsers:
        ladder.extend(BROWSERS[:2])
        if os.environ.get("PLAYWRIGHT_CDP_URL"):
            ladder.append("cdp")
    winner = None
    tested: set[str] = set()
    for name in ladder:
        tested.add(name)
        passed = True
        for index, url in enumerate(args.urls, 1):
            ok, detail = await probe(name, url, args.expect, args.timeout)
            passed &= ok
            print(f"{index} {'PASS' if ok else 'FAIL'} {name:<10} {detail}")
        if passed and winner is None:
            winner = name
            if not args.all:
                break
    for name in BROWSERS:
        if name not in ladder:
            print(
                f"SKIP {name}: requires --browsers"
                + (" and PLAYWRIGHT_CDP_URL" if name == "cdp" else "")
            )
        elif name not in tested:
            print(f"SKIP {name}: skipped after {winner} passed (use --all)")
    print(f"selected: {winner or 'none'}")
    return 0 if winner else 1


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
