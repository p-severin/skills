# Find the source of each field

Use this order per field. Stop when a sample matches the intended record,
variant and visible value. Save the source location and contrary evidence.

1. Check platform markers. Look for Shopify storefront metadata, Ecwid
   store IDs or WooCommerce Store API links. Follow [store verification](../../web-scraping-scout/references/discovery.md#verify-a-store-endpoint).
   Build uses [platform recipes](../../web-scraping-build/references/platform-apis.md) after verification.
2. Inspect network JSON and GraphQL after interactions. Follow the
   [discovery steps](../../web-scraping-scout/references/discovery.md).
3. Inspect framework hydration payloads in the raw document.
4. Compare JSON-LD and microdata against the correct variant.
5. Extract visible HTML from the raw response.
6. Render in a browser if the raw sources lack the field.

When fields disagree, report the discrepancy. Prefer the visible value
for the requested variant. Keep separate sources when necessary.

## Hydration markers

| Observed marker | Framework | Parse method |
|---|---|---|
| `self.__next_f.push(` on nextjs.org | Next.js App Router | Join Flight text chunks and decode the JSON records. |
| `script#__NUXT_DATA__` on nuxt.com | Nuxt 3-style payload | Follow devalue references through the indexed array. |

Use [the fixture recipes](../../web-scraping-build/references/extraction.md#hydration).
