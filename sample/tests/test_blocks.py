import pytest
from scrapy import Request, Spider
from scrapy.http import Response
from scrapy.utils.test import get_crawler

from base.blocks import BlockMiddleware, retry_delay


@pytest.fixture
def middleware():
    crawler = get_crawler(Spider)
    crawler.spider = Spider.from_crawler(crawler, name="demo")
    return BlockMiddleware.from_crawler(crawler)


def test_soft_block(middleware):
    request = Request("https://example.org")
    response = Response(request.url, body=b"<title>CAPTCHA</title>")
    retry = middleware.process_response(request, response)
    assert retry.meta["retry_times"] == 1
    assert middleware.crawler.stats.get_value("blocked/unknown") == 1


def test_aws_waf_202_retries(middleware):
    request = Request("https://example.org")
    response = Response(
        request.url, status=202, headers={"x-amzn-waf-action": "challenge"}
    )
    retry = middleware.process_response(request, response)
    assert retry.meta["retry_times"] == 1
    assert middleware.crawler.stats.get_value("blocked/aws") == 1


@pytest.mark.parametrize(
    ("status", "headers", "vendor"),
    [
        (403, {"cf-mitigated": "challenge"}, "cloudflare"),
        (405, {"x-amzn-waf-action": "challenge"}, "aws"),
    ],
)
def test_access_denial_counts_without_retry(middleware, status, headers, vendor):
    request = Request("https://example.org")
    response = Response(request.url, status=status, headers=headers)
    result = middleware.process_response(request, response)
    assert result is response
    assert middleware.crawler.stats.get_value(f"blocked/{vendor}") == 1


@pytest.mark.parametrize("status", [429, 503])
def test_retry_after(middleware, status):
    request = Request("https://example.org")
    response = Response(request.url, status=status, headers={"Retry-After": "5"})
    assert middleware.process_response(request, response).meta["delay"] >= 5
    assert retry_delay(b"bad") is None
    assert retry_delay(b"Sun, 06 Nov 1994 08:49:37 GMT") == 0
