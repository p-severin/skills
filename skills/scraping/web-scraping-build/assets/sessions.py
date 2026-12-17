"""Bind the cookie jar, proxy and profile to one authorized host."""

from urllib.parse import unquote, urlsplit

from .block_markers import classify


class SessionMiddleware:
    def __init__(self, sessions, limit=0):
        if sessions and len({s["proxy"] for s in sessions}) < 2:
            raise ValueError("Provide distinct sticky proxy sessions for rotation")
        self.sessions = sessions
        self.limit = limit
        self.generation = 0
        self.used = 0

    @classmethod
    def from_crawler(cls, crawler):
        return cls(
            crawler.settings.getlist("HTTP_SESSIONS"),
            crawler.settings.getint("SESSION_MAX_REQUESTS", 0),
        )

    def process_request(self, request):
        if request.meta.get("is_robotstxt_request") or not self.sessions:
            return
        host = urlsplit(request.url).hostname
        if host != self.sessions[0]["host"]:
            if "session_generation" in request.meta:
                raise ValueError("Refusing to forward a session across hosts")
            return
        if self.limit and self.used >= self.limit:
            self.rotate()
        session = self.sessions[self.generation % len(self.sessions)]
        if session["host"] != host:
            raise ValueError("Mixed session hosts")
        key = f"{host}-{self.generation}"
        if request.meta.get("session_generation", self.generation) != self.generation:
            if request.meta.get("http_only"):
                raise ValueError("Browser session expired")
            request.headers.pop("Cookie", None)
            request.headers.pop("Proxy-Authorization", None)
            request.cookies = {}
        request.meta.update(
            session_generation=self.generation,
            cookiejar=key,
            playwright_context=key,
            proxy=session["proxy"],
            http_client=session["client"],
            http_client_profile=session["profile"],
        )
        if request.meta.get("playwright"):
            url = urlsplit(session["proxy"])
            if not url.hostname or not url.scheme:
                raise ValueError("Invalid browser proxy URL")
            proxy = {"server": f"{url.scheme}://{url.netloc.rsplit('@', 1)[-1]}"}
            if url.username:
                proxy.update(
                    username=unquote(url.username), password=unquote(url.password or "")
                )
            meta = request.meta
            meta["playwright_context_kwargs"] = {
                **meta.get("playwright_context_kwargs", {}),
                "proxy": proxy,
            }
        self.used += 1

    def rotate(self):
        self.used = 0
        self.generation += 1

    def process_response(self, request, response):
        if request.meta.get("session_generation") == self.generation:
            _, blocked = classify(
                response.status, response.headers.to_tuple_list(), response.body
            )
            if blocked:
                self.rotate()
        return response


async def session_request(response, url):
    """Reuse an authorized browser session only on its original HTTPS origin."""
    page = response.meta["playwright_page"]
    try:
        source = urlsplit(response.url)
        target = urlsplit(url)
        if source.scheme != "https" or (source.scheme, source.netloc) != (
            target.scheme,
            target.netloc,
        ):
            raise ValueError("Session handoff requires the same HTTPS origin")
        cookies = await page.context.cookies([url])
    finally:
        await page.close()
    session = {
        key: response.meta[key]
        for key in (
            "cookiejar",
            "proxy",
            "http_client",
            "http_client_profile",
            "session_generation",
        )
    }
    return response.follow(
        url,
        meta={**session, "http_only": True, "dont_redirect": True},
        cookies=[
            {key: cookie[key] for key in ("name", "value", "path", "secure")}
            for cookie in cookies
        ],
    )
