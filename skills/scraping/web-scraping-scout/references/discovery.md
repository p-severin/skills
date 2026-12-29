# Detect endpoints and pagination

## Capture the network log

Always record listing and detail pages in a real browser. Page source
alone hides requests made by scripts. Pick the tool with this tree:

```text
Did the user approve using their signed-in browser?
├── Yes → agent-browser, attached
└── No, or the page is public → agent-browser, isolated
Did agent-browser fail to start, attach or show a response body?
└── Yes → Chrome DevTools MCP on the same page
```

Isolated `agent-browser`, the default because it saves a HAR file as evidence:

```bash
agent-browser --session recon network har start
agent-browser --session recon open "<url>"
agent-browser --session recon scroll down 5000
agent-browser --session recon wait 1500
agent-browser --session recon network requests --type xhr,fetch
agent-browser --session recon network request "<request-id>"
agent-browser --session recon network har stop "<private-temp-dir>/capture.har"
agent-browser --session recon close
```

Repeat `scroll`, `wait` and `network requests` until two rounds add no
request. One scroll loads one page and hides the terminal response. Run
`network requests --clear` before opening another page, because the list
keeps requests from earlier pages.

Attached `agent-browser` drives an open browser over CDP. Get approval first
under the [access rules](../../web-scraping-references/references/legal-ethics.md).
Run `agent-browser --session recon-attached --auto-connect tab new` for
Chrome. For Brave or another Chromium browser, replace `--auto-connect` with
`--cdp <port>`. Then run the commands above with the same session and flag.
Always start with `tab new`, because `open` replaces the page in the user's
current tab. Run `tab close` before `close` to remove only your tab.

Chrome DevTools MCP: call `new_page`, repeat the page actions, then call
`list_network_requests` with `resourceTypes: ["xhr", "fetch"]` and
`get_network_request` with `responseFilePath`. Pass the `pageId` returned by
`new_page` to each call. Its configuration can attach to the signed-in
browser, so the same approval applies.

If both tools are unavailable, stop and report it. If a site blocks the
browser, stop and refer it to the user. State that isolated sessions
identify as HeadlessChrome, so the HTTP client may still have access.

Copy only redacted evidence from the temporary HAR to `recon/<target>/`,
then delete the original.

## Trigger hidden requests

Before concluding that no endpoint exists, open page 2, apply a filter
and scroll to the bottom. Try Load more if available. Record missing
controls. A server-rendered first page can hide later API requests.

- Compare request method, URL, query, payload, response type, result IDs,
  required headers and GraphQL operation names after each action.
  Detect Algolia from `x-algolia-application-id` and `/1/indexes/*/queries`.
- Compare page numbers, offsets, limits and cursors. Check next links,
  total counts, page caps, repeated IDs and the terminal response.
  Record whether filter changes reset the cursor.
- Identify authentication from login redirects, forms, CSRF fields,
  challenge pages, authorization headers and 401 or 403 responses.
  Follow [access rules](../../web-scraping-references/references/legal-ethics.md).
  Redact secrets, cookies and personal data from HAR files and examples.

## Verify a store endpoint

For a store, check [platform markers](../../web-scraping-references/references/data-sources.md)
in the raw listing and compare product IDs with the rendered listing.
Record the verified URL pattern, pagination, response shape and required
access in the handoff. Redact token values.

- For Shopify, check `/products.json?limit=250` for a `products` array.
- For Ecwid, compare `ecwidStoreID`, the listing category and the
  `app.ecwid.com/api/v3/{storeId}/products` request in the network log.
- For WooCommerce, preserve the installation path when checking
  `wp-json/wc/store/v1/products?per_page=100` for an array of products.

A platform marker alone cannot prove access. If the response lacks the
expected records, record the failure and follow the shared source tree.
