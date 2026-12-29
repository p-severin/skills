# Changelog

## 1.2.0

Flag dead legacy migration validators (`mode="before"` shims), stored derived
fields computable from siblings, ceremony `*Input` wrappers around 2–3 plain
function arguments, trivial 2-field key/value item classes replaceable by
`dict[K, V]`, and logging-only diagnostic dataclasses in `models.py`. Require
listing every proposed deletion symbol explicitly one per line.

## 1.1.1

The inventory scripts pass the strict style and type checks. They now warn on
stderr about a package or field they could not read instead of skipping it
silently.

## 1.1.0

Add a 4-role boundary audit (core payload, config/mode enums, input wrappers,
and result/error containers), check hidden producer resume/cache reads before
cutting persisted fields (replacing bloated blobs with a short hash), shape
contracts for the actual consumer, and settle remaining boundary classes one
decision per turn with exact fields and readers shown up front.

## 1.0.0

Keep only load-bearing Python data contracts on module, storage, and external boundaries, with strict edge validation and a model inventory audit script.
