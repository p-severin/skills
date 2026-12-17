"""Replay one public Algolia demo query."""

import json
import os

import attrs
from web_poet import Returns, WebPage, field

ENDPOINT = "https://b1g2gm9ng0-dsn.algolia.net/1/indexes/*/queries"


class DemoQuery:
    def process_request(self, request):
        if (
            request.url != ENDPOINT
            or request.method != "GET"
            or not request.meta.get("savefixture")
        ):
            return
        payload = {
            "requests": [
                {"indexName": "demo_ecommerce", "params": "query=&hitsPerPage=2"}
            ]
        }
        return request.replace(
            method="POST",
            body=json.dumps(payload),
            headers={
                "Content-Type": "application/json",
                "x-algolia-application-id": "B1G2GM9NG0",
                "x-algolia-api-key": os.environ["DEMO_SEARCH_KEY"],
            },
        )


@attrs.define
class Results:
    names: list[str]


class SearchPage(WebPage, Returns[Results]):
    @field
    def names(self) -> list[str]:
        result = json.loads(self.response.body)["results"][0]
        return [hit["name"] for hit in result["hits"]]
