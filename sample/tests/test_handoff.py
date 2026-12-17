import asyncio
from unittest.mock import AsyncMock

from scrapy import Request
from scrapy.http import HtmlResponse

from base.browser import BrowserMiddleware
from base.sessions import session_request


def test_browser_to_http():
    page = AsyncMock()
    page.context.cookies.return_value = [
        {"name": "demo", "value": "test", "path": "/", "secure": True}
    ]
    session = {
        "cookiejar": "demo",
        "proxy": "http://proxy.invalid",
        "http_client": "impit",
        "http_client_profile": "firefox",
        "session_generation": 1,
    }
    url = "https://example.org/records"
    gate = Request(
        "https://example.org/",
        meta={
            **session,
            "playwright_page": page,
            "playwright": True,
            "download_handler": "browser",
        },
    )
    response = HtmlResponse(gate.url, request=gate)
    request = asyncio.run(session_request(response, url))
    BrowserMiddleware(["example.org"]).process_request(request)
    page.context.cookies.assert_awaited_once_with([url])
    page.close.assert_awaited_once()
    assert request.cookies == page.context.cookies.return_value
    assert "download_handler" not in request.meta
    assert "playwright" not in request.meta
    assert all(request.meta[key] == value for key, value in session.items())
