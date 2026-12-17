# Fixtures

Use web-poet’s pytest plugin to replay each
[fixture](../../web-scraping-references/references/glossary.md) per field.

## Save

The commands below are new-project defaults. For existing projects, use the
approved fixture, test, and Scrapy commands through `uv run`.

```bash
uv run scrapy savefixture base.pages.books_toscrape_com.BooksToscrapeBookPage \
  "https://books.toscrape.com/catalogue/some-book_1/index.html"
```

- `savefixture` boots the full crawler stack: settings, addons, and fetch
  method. It needs the project, settings, and the stub class first.
- It writes under the configured `SCRAPY_POET_TESTS_DIR`. Without that setting,
  scrapy-poet uses `fixtures/`. The new-project path is
  `tests/fixtures/<page-object-fqn>/test-N/`.
- Use the page object class of the URL's own domain.
- Take detail URLs from the saved list fixture, not from memory. Use its
  links, or build URLs from inline script JSON when the list has no links.
- Save one fixture per page object first. Add more fixtures for page
  variants, for example a product without a discount.
- For an approved migration, migrate every page-object fixture. Keep the
  old path until exact output parity passes. For extensions or repairs,
  update only affected cases.
- Custom transports must run through Scrapy so `savefixture` and normal
  crawls receive the same response.
- Follow the [fixture lifecycle rules](fetching.md#savefixture-lifecycle).

## Clean

```bash
uv run python scripts/clean_fixture.py tests/fixtures/<page-object-fqn>/test-N
```

The script writes next to the raw input:

| File | Use |
|---|---|
| `<Response>-body.html` | Raw response. Write and check selectors here. |
| `<Response>-body-clean.html` | Read to find content. Never select here. |
| `<Response>-body.txt` | Locate values for review. |

`<Response>` is `HttpResponse`, or `BrowserResponse` for `BrowserPage`.
The script skips JSON and XML bodies; read those raw. Why clean at all:
raw pages are often 100-700 KB, and the clean files are 50-95% smaller.

## Page object brief

Apply this procedure to each page object. If work runs in parallel,
assign each class to one owner to avoid overlapping edits.

```
Project root: <root>. Items: base/items.py (<item class>).
Page object: <fqn> in <file>. Fixture: <fixture dir>.
Fields: <field list with meaning>.
In parallel runs, other agents may edit classes in the same file.
Edit only your class, with targeted edits. Never rewrite the whole file.
1. Inspect the raw input and identify each expected value independently.
2. Check selectors against the raw HTML. Keep Returns[Item].
3. Use declarative fields for single selectors and @field for combined logic.
4. Run uv run pytest --web-poet-field-mode=per-field tests/fixtures/<fqn>.
   Verify actual results against the raw input before copying them into
   output.json. Run the tests again.
Code style: `str | None` not Optional; no trailing `return None`;
`ClassVar` on mutable class attributes; wrap urljoin() in str().
Do not fetch any page. Do not run `ruff --fix` or edit settings.
Report: fields that stay None and why, and the pytest result.
```

After all page objects pass, run the Ruff and pytest verification commands from
[project setup](project-setup.md#verify). Defer shared fixes until this point so
formatting cannot overwrite concurrent edits.

## output.json

- Copy verified values from a test run. Declarative selectors use frostwork.
  Methods using self.css or self.xpath use parsel. Their results can differ.
- A field that is truly absent on the page stays `null`.
- After a field changes in the page object, update every fixture of that
  class.
