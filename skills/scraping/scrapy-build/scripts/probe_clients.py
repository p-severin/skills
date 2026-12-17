# /// script
# requires-python = ">=3.11"
# dependencies = ["curl_cffi", "wreq", "impit", "primp"]
# ///
"""Fetch URLs with each HTTP client and print which ones pass.

Usage: uv run probe_clients.py URL [URL ...] --expect "text on the page"

A client passes a URL when the status is 2xx, no bot-check marker appears,
and every --expect string is in the body. The last line names the first
client, in ladder order, that passes every URL. Diagnostic only: fixtures
still come from `scrapy savefixture` through the integrated handler.
"""

import argparse
import asyncio
import sys
import time
from datetime import timedelta

from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "web-scraping-references/scripts"))
from block_markers import classify  # noqa: E402
from profiles import profile_for  # noqa: E402

LADDER = ["curl_cffi", "wreq", "impit", "primp"]


async def fetch(name: str, url: str, timeout: float):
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
        pairs = [(bytes(k).decode("latin1"), bytes(v).decode("latin1")) for k, v in r.headers]
        return r.status.as_int(), pairs, bytes(await r.bytes())
    if name == "impit":
        import impit

        async with impit.AsyncClient(browser=profile_for(name), follow_redirects=True) as c:
            r = await c.get(url, timeout=timeout)
            return r.status_code, r.headers.multi_items(), r.content
    import primp

    r = await primp.AsyncClient(impersonate=profile_for(name)).get(url, timeout=timeout)
    return r.status_code, r.headers.items(), r.content


async def probe(name: str, url: str, expect: list[str], timeout: float) -> tuple[bool, str]:
    start = time.monotonic()
    try:
        status, headers, body = await fetch(name, url, timeout)
    except Exception as exc:
        return False, f"error {type(exc).__name__}: {str(exc)[:60]}"
    text = body.decode("utf-8", "replace").lower()
    vendor, blocked = classify(status, headers, body)
    missing = [e for e in expect if e.lower() not in text]
    ok = 200 <= status < 300 and not blocked and not missing
    detail = f"{status} {len(body):>8}B {time.monotonic() - start:5.1f}s"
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
    parser.add_argument("--expect", action="append", default=[], help="text that must be in the body")
    parser.add_argument("--timeout", type=float, default=30)
    args = parser.parse_args()
    if bad := [u for u in args.urls if not u.startswith(("http://", "https://"))]:
        parser.error(f"only http(s) URLs: {bad}")
    passed = dict.fromkeys(LADDER, True)
    for url in args.urls:
        print(url)
        for name in LADDER:
            ok, detail = await probe(name, url, args.expect, args.timeout)
            passed[name] &= ok
            print(f"  {'PASS' if ok else 'FAIL'} {name:<10} {detail}")
    winner = next((n for n in LADDER if passed[n]), None)
    print(f"selected: {winner or 'none - escalate to a browser or an API'}")
    return 0 if winner else 1


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
