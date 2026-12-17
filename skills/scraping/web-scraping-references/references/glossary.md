# Scraping glossary

Use these terms in handoffs, schemas, runbooks and audits. Keep framework
identifiers such as `Spider`, `Item` and `item_scraped_count` unchanged.

## Discovery

| Term | Meaning |
| --- | --- |
| target | Site or service and the scope requested by the user. A target can span domains. |
| source | Location of a field value, such as a JSON path in an API response or an HTML element. |
| transport | Client or browser and its configuration for retrieving a response. |
| field | Named value with a defined meaning and type. |
| record | One entity in the output, identified by a stable key. |
| handoff | Scout's verified inputs in `recon/<target>/handoff.md`. See the [contract](handoff.md). |

## Implementation and operation

| Term | Meaning |
| --- | --- |
| scraper | Program that retrieves responses and produces records. |
| spider | Scrapy component that schedules requests, follows pagination and emits items. |
| page object | Component that extracts typed fields from a response. |
| fixture | Saved test inputs and expected results for replay. A raw sample alone lacks expectations. |
| run | One execution of the scraper, identified by a run ID. |
| runbook | Instructions to operate, verify and roll back a deployment. |
| audit | Evaluation of one run using its output, stats and supporting evidence. |
| verdict | Result of applying the [quality gates](quality-gates.md) to a run. |

## Field metrics

- **Coverage** measures source availability. Divide the number of sampled
  records with a verified source value by all sampled records for that field.
  Report mismatches separately.
- **Fill rate** measures output completeness. Divide records with a filled
  field by all records at the same stage of one run. Apply the
  [shared presence rules](quality-gates.md#verdict).

Report the numerator, denominator and scope. With no observations, report
the missing sample. Never infer a production threshold from coverage.

For example, Scout verifies prices for 19 of 20 products (95% coverage).
The scraper emits 20 records with 15 prices (75% fill rate). Compare IDs
and raw responses before attributing the gap to extraction.
