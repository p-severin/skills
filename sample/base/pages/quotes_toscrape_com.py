import attrs
from web_poet import (
    HttpClient,
    Returns,
    WebPage,
    css_get,
    css_getall,
    field,
    handle_urls,
    layout_switch,
)

from base.items import Author, AuthorList


class Cards(WebPage):
    item_urls = field(css_getall("a[href*='/author/']::attr(href)"))
    next_page_url = field(css_get(".next a::attr(href)"))


class Table(WebPage):
    item_urls = field(css_getall("table a[href*='/author/']::attr(href)"))
    next_page_url = field(css_get("table a[href*='/tableful/page/']::attr(href)"))


@handle_urls("quotes.toscrape.com")
@layout_switch()
class QuotesAuthorListPage(WebPage, Returns[AuthorList]):
    def get_layout(self) -> Cards | Table:
        if self.response.css("table"):
            return Table(self.response)
        return Cards(self.response)

    @field
    def url(self) -> str:
        return str(self.response.url)


@handle_urls("quotes.toscrape.com")
class QuotesAuthorPage(WebPage, Returns[Author]):
    @field
    def url(self) -> str:
        return str(self.response.url)

    name = field(css_get(".author-details h3::text"), out=[str.strip])
    born = field(css_get(".author-born-date::text"))


@attrs.define
class AuthorLink:
    url: str
    name: str


@attrs.define
class FirstAuthorPage(WebPage, Returns[AuthorLink]):
    http: HttpClient

    @field
    def url(self) -> str:
        href = self.response.css("a[href*='/author/']::attr(href)").get()
        if not href:
            raise ValueError("Missing author link")
        return str(self.response.urljoin(href)).rstrip("/") + "/"

    @field
    async def name(self) -> str:
        detail = await self.http.get(self.url)
        return detail.css(".author-title::text").get(default="").strip()
