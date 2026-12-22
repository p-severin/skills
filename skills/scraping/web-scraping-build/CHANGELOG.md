# Changelog

## 2.0.1

The HTTP client template closes every client even when one fails to close,
then reports all failures.

## 2.0.0

Rename `scrapy-build` to `web-scraping-build`. Separate new behavior
from regression repair and use verified sources from Scout.

## 1.2.0

Add a toolbox that the skill selects from per fixture evidence:

- `assets/client_handler.py`: one Scrapy download handler for curl_cffi,
  wreq, impit, and primp, selected per domain with `meta["http_client"]`.
- The client probe (now in shared references): picks the first client that passes on a URL.
- `references/extraction.md`: a data-source decision tree (jmespath,
  chompjs, extruct, trafilatura), price-parser, dateparser, attrs
  validators, and a measured selectolax path.
- WooCommerce Store API in `references/platform-apis.md`.

## 1.1.1

Use Astral ty instead of Pyright for new-project type checking.

## 1.1.0

Add an approval-gated existing-project migration mode. Require all page objects
to use web-poet fields and all page-object fixtures to use `scrapy savefixture`.
Allow evidence-backed custom fetch methods and preserve working production
infrastructure during migration.

## 1.0.3

Update boundary pointers after retiring the second framework and `web-scraping-simple`.

## 1.0.2

Keep the skill user-invoked in Codex with `agents/openai.yaml`.

## 1.0.1

Replace the skill with the web-poet page-object method. Add fixture cleaning,
fetch methods, and the production layer.

## 1.0.0

First release in this catalog.
