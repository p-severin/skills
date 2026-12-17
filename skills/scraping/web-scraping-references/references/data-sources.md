# Find the source of each field

Use this order per field. Stop when a sample matches the intended record,
variant and visible value. Save the source location and contrary evidence.

1. Check platform markers. Look for Shopify storefront metadata, Ecwid
   store IDs or WooCommerce Store API links. Verify a match before using
   the [platform recipes](../../scrapy-build/references/platform-apis.md).
2. Inspect network JSON and GraphQL after interactions. Follow the
   [discovery steps](../../web-scraping-scout/references/discovery.md).
3. Inspect framework hydration payloads in the raw document.
4. Compare JSON-LD and microdata against the correct variant.
5. Extract visible HTML from the raw response.
6. Render in a browser if the raw sources lack the field.

When fields disagree, report the discrepancy. Prefer the visible value
for the requested variant. Keep separate sources when necessary.
