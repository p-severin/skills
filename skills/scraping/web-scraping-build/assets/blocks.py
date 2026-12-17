"""Handle challenge pages and explicit server backoff before RetryMiddleware."""

from datetime import UTC, datetime
from email.utils import parsedate_to_datetime
from math import ceil

from scrapy.downloadermiddlewares.retry import get_retry_request
from scrapy.exceptions import IgnoreRequest

from .block_markers import classify


def retry_delay(value: bytes) -> int | None:
    raw = value.decode("ascii", "replace").strip()
    if raw.isdecimal():
        return int(raw)
    try:
        until = parsedate_to_datetime(raw)
        return max(0, ceil((until - datetime.now(UTC)).total_seconds()))
    except (TypeError, ValueError, OverflowError):
        return None


class BlockMiddleware:
    def __init__(self, crawler):
        self.crawler = crawler

    @classmethod
    def from_crawler(cls, crawler):
        return cls(crawler)

    def process_response(self, request, response):
        enabled = self.crawler.settings.getbool(
            "RETRY_ENABLED"
        ) and not request.meta.get("dont_retry")
        if enabled and response.status in (429, 503):
            delay = retry_delay(response.headers.get("Retry-After") or b"")
            if delay is None:
                return response
            retry = get_retry_request(
                request, spider=self.crawler.spider, reason=str(response.status)
            )
            if retry is None:
                request.meta["dont_retry"] = True
                return response
            retry.meta["delay"] = max(delay, retry.meta.get("delay", 0))
            return retry
        if response.status not in (200, 202, 403, 405):
            return response
        vendor, blocked = classify(
            response.status, response.headers.to_tuple_list(), response.body
        )
        if not blocked:
            return response
        reason = f"blocked/{vendor}"
        self.crawler.stats.inc_value(reason)
        if response.status in (403, 405):
            return response
        if not enabled:
            raise IgnoreRequest(reason)
        retry = get_retry_request(request, spider=self.crawler.spider, reason=reason)
        if retry is None:
            raise IgnoreRequest(reason)
        return retry
