# Detect endpoints and pagination

Capture the initial document and network log on listing and detail pages.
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
