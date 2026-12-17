from web_poet import Returns, WebPage, field, handle_urls

from base.items import Author, AuthorList


@handle_urls("quotes.toscrape.com")
class QuotesAuthorListPage(WebPage, Returns[AuthorList]):
    @field
    def url(self) -> str:
        return str(self.response.url)

    @field
    def item_urls(self) -> list[str]:
        return self.css("a[href*='/author/']::attr(href)").getall()

    @field
    def next_page_url(self) -> str | None:
        return self.css(".next a::attr(href)").get()


@handle_urls("quotes.toscrape.com")
class QuotesAuthorPage(WebPage, Returns[Author]):
    @field
    def url(self) -> str:
        return str(self.response.url)

    @field
    def name(self) -> str:
        return self.css(".author-title::text").get(default="").strip()

    @field
    def born(self) -> str | None:
        return self.css(".author-born-date::text").get()
