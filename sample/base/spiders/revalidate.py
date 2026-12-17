"""Run twice against a local http.server with the same cache directory."""

import scrapy


class Revalidate(scrapy.Spider):
    name = "revalidate"

    @classmethod
    def update_settings(cls, settings):
        super().update_settings(settings)
        settings.setdict(
            {
                "HTTPCACHE_ENABLED": True,
                "HTTPCACHE_POLICY": "base.cache.PublicCachePolicy",
                "HTTPCACHE_IGNORE_HTTP_CODES": settings.getlist("RETRY_HTTP_CODES"),
                "DOWNLOADER_MIDDLEWARES": {
                    **settings.getdict("DOWNLOADER_MIDDLEWARES"),
                    "scrapy.downloadermiddlewares.httpcache.HttpCacheMiddleware": 810,
                },
            },
            priority="spider",
        )

    async def start(self):
        yield scrapy.Request("http://127.0.0.1:18758/", callback=self.record)

    async def record(self, response):
        yield {"size": len(response.body)}
