import attrs


@attrs.define
class AuthorList:
    url: str
    item_urls: list[str] | None = None
    next_page_url: str | None = None


@attrs.define
class Author:
    url: str
    name: str | None = None
    born: str | None = None
