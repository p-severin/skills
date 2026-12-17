"""Select the named browser before Scrapy checks robots.txt."""

from urllib.parse import urlsplit


class BrowserMiddleware:
    def __init__(self, domains):
        self.domains = domains

    @classmethod
    def from_crawler(cls, crawler):
        return cls(crawler.settings.getlist("PLAYWRIGHT_DOMAINS"))

    def process_request(self, request):
        meta = request.meta
        host = urlsplit(request.url).hostname or ""
        if (
            meta.get("http_only")
            or meta.get("is_robotstxt_request")
            or not any(host == d or host.endswith("." + d) for d in self.domains)
        ):
            if meta.get("download_handler") == "browser":
                meta.pop("download_handler")
                meta.pop("playwright", None)
            return
        meta["download_handler"] = "browser"
        meta["playwright"] = True
        meta.setdefault("playwright_context_kwargs", {"no_viewport": True})
        meta.setdefault(
            "playwright_page_goto_kwargs", {"wait_until": "domcontentloaded"}
        )
