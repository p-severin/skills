# Changelog

## 1.1.0

Add a 4-role boundary audit (core payload, config/mode enums, input wrappers,
and result/error containers), check hidden producer resume/cache reads before
cutting persisted fields (replacing bloated blobs with a short hash), shape
contracts for the actual consumer, and settle remaining boundary classes one
decision per turn with exact fields and readers shown up front.

## 1.0.0

Keep only load-bearing Python data contracts on module, storage, and external boundaries, with strict edge validation and a model inventory audit script.
