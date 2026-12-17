"""Fixture examples from the official framework sites."""

import json

import attrs
from web_poet import Returns, WebPage, field


@attrs.define
class Framework:
    value: str | None = None


class NextPage(WebPage, Returns[Framework]):
    @field
    def value(self) -> str | None:
        chunks = []
        for script in self.response.text.split("self.__next_f.push(")[1:]:
            entry, _ = json.JSONDecoder().raw_decode(script)
            if entry[0] == 1:
                chunks.append(entry[1])
        for line in "".join(chunks).splitlines():
            _, _, data = line.partition(":")
            if not data.startswith("["):
                continue
            for node in json.loads(data):
                if isinstance(node, list) and node[:2] == ["$", "title"]:
                    return node[3]["children"]
        raise ValueError("No Flight title")


class NuxtPage(WebPage, Returns[Framework]):
    @field
    def value(self) -> str:
        data = json.loads(
            self.response.css("script#__NUXT_DATA__::text").get(default="[]")
        )
        wrapper = data[data[0]["data"]]
        if wrapper[0] != "ShallowReactive":
            raise ValueError("Unexpected Nuxt wrapper")
        current = data[wrapper[1]]
        for key in ("index", "data", "hero", "title"):
            index = current[key]
            if type(index) is not int or index < 0:
                raise ValueError(f"Invalid reference at {key}")
            current = data[index]
        return current
