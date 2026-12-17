"""Revalidate public responses without storing retryable statuses."""

from scrapy.extensions.httpcache import RFC2616Policy


class PublicCachePolicy(RFC2616Policy):
    def __init__(self, settings):
        super().__init__(settings)
        self.ignored = {
            int(code) for code in settings.getlist("HTTPCACHE_IGNORE_HTTP_CODES")
        }

    def should_cache_response(self, response, request):
        return response.status not in self.ignored and super().should_cache_response(
            response, request
        )
