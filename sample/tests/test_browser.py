from scrapy import Request

from base.browser import BrowserMiddleware


def test_browser_selection_does_not_leak_to_robots_or_other_hosts():
    middleware = BrowserMiddleware(["quotes.toscrape.com"])
    page = Request("https://quotes.toscrape.com/js/")
    middleware.process_request(page)
    assert page.meta["download_handler"] == "browser"
    robots = page.replace(url="https://quotes.toscrape.com/robots.txt")
    robots.meta["is_robotstxt_request"] = True
    for request in [robots, page.replace(url="https://books.toscrape.com/")]:
        middleware.process_request(request)
        assert "download_handler" not in request.meta
        assert "playwright" not in request.meta
