from scrapy import Request
from scrapy.http import Response

from base.sessions import SessionMiddleware


def test_rotate_together():
    sessions = [
        {
            "host": "example.org",
            "proxy": "http://one.invalid",
            "client": "impit",
            "profile": "chrome",
        },
        {
            "host": "example.org",
            "proxy": "http://two.invalid",
            "client": "wreq",
            "profile": "firefox",
        },
    ]
    middleware = SessionMiddleware(sessions)
    first, second = Request("https://example.org"), Request("https://example.org/b")
    middleware.process_request(first)
    middleware.process_request(second)
    assert first.meta == second.meta
    middleware.process_response(
        first, Response(first.url, body=b"<title>Captcha</title>")
    )
    retry = second.copy()
    retry.headers["Cookie"] = "stale=yes"
    middleware.process_request(retry)
    assert "Cookie" not in retry.headers
    for key in ("cookiejar", "proxy", "http_client", "http_client_profile"):
        assert retry.meta[key] != first.meta[key]
    assert retry.meta["proxy"] == "http://two.invalid"
    middleware.process_response(
        second, Response(second.url, body=b"<title>Captcha</title>")
    )
    assert middleware.generation == 1
