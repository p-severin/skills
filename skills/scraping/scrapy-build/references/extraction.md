# Extraction and field normalization

Read this before writing selectors for a page object. Install a library only
when a branch below selects it for a field. Why: every dependency must trace
to a fixture that needs it.

## Where the data lives

Search the raw `<Response>-body.html` fixture in this order. Take the first
source that holds the field with the value the page shows.

```text
Platform API matched (platform-apis.md)?
├── Yes → JSON page object, self.response.jmespath(...)
└── No → JSON endpoint visible in the browser's network tab?
    ├── Yes → request it directly, self.response.jmespath(...)
    └── No → data inside a <script>?
        ├── Valid JSON (JSON-LD, __NEXT_DATA__) → json.loads
        ├── JS object literal (unquoted keys, single quotes) → chompjs
        └── No → microdata, RDFa, or OpenGraph?
            ├── Yes → extruct
            └── No → visible HTML?
                ├── Record fields → Parsel CSS/XPath (default)
                └── Long article body → trafilatura
```

Why this order: structured sources survive redesigns that break CSS
selectors. Mix sources per field when one source lacks a field.

- Compare metadata values with the visible page in the fixture. Why: JSON-LD
  can hold a stale price or a different variant. If they differ, tell the
  user and use the visible value.
- `self.response.jmespath("products[].handle").getall()` works on JSON
  responses in web-poet. Use it instead of nested `.get()` chains.

### chompjs

`uv add chompjs`

```python
import chompjs

raw = self.response.css("script::text").re_first(r"window\.__STATE__\s*=\s*(\{.*?\});")
data = chompjs.parse_js_object(raw) if raw else {}
```

Use it only when `json.loads` fails on the object. Why: chompjs is
lenient and can parse a truncated object without raising an error.

### extruct

`uv add extruct`

```python
import extruct

data = extruct.extract(
    self.response.text, base_url=str(self.response.url),
    syntaxes=["microdata", "opengraph"], uniform=True,
)
```

For JSON-LD alone, use
`self.response.css('script[type="application/ld+json"]::text').getall()` and
`json.loads`. Why: no dependency is needed.

### trafilatura

`uv add trafilatura`. Use `trafilatura.extract(self.response.text)` only for
article body text. Never use it for record fields. Why: it drops elements it
scores as boilerplate, including prices and tables.

## Field normalization

Keep the raw and the normalized forms, as `page-objects.md` requires. Test
normalized values in `output.json` like any other field.

### Prices: price-parser

`uv add price-parser`

```python
from price_parser import Price

CURRENCY = {"£": "GBP", "€": "EUR", "zł": "PLN"}  # per domain, from fixtures

price = Price.fromstring(text)
amount = str(price.amount) if price.amount is not None else None
currency_raw = price.currency
currency = CURRENCY.get(currency_raw or "", currency_raw)
```

- `price.amount` is a `Decimal`. Store `str(amount)`, never `float`.
- price-parser returns the symbol, not an ISO code. Map symbols per domain.
  Why: `$` means USD, CAD, or AUD depending on the site.
- Skip price-parser when an API already returns a number.

### Dates: dateparser

ISO 8601 dates use `datetime.fromisoformat`. Use dateparser only for dates
in natural language (`3 marca 2025`, `2 dni temu`).

`uv add dateparser`

```python
import dateparser

parsed = dateparser.parse(text, languages=["pl"])
```

- Always pass `languages`. Why: autodetection is slow and misreads short
  strings.
- Relative dates depend on the fetch time. Keep the raw string as a field.
  Why: a fixture test with a relative date fails on a later day.

### Required fields: attrs validators

Reject a broken record at creation, not in the database:

```python
from attrs import define, field, validators


@define
class Book:
    url: str = field(validator=validators.matches_re(r"https?://.+"))
    price: str | None = field(
        default=None,
        validator=validators.optional(validators.matches_re(r"\d+(\.\d+)?")),
    )
```

Add a validator only to a field whose wrong value would corrupt the output.
Pydantic is not needed: attrs is already a dependency.

## Parser speed: selectolax

Parsel is the default. Consider selectolax only after a measurement shows
that parsing takes more than 30% of crawl CPU time. Why: network time
usually dominates, and a second selector dialect costs maintenance.

1. Profile one page object over all its fixtures with `cProfile`.
2. If parsing exceeds the threshold, rewrite that page object's fields with
   `selectolax.lexbor.LexborHTMLParser`. selectolax has CSS only, no XPath.
3. Keep `output.json` unchanged. The fixture tests must pass without edits.
