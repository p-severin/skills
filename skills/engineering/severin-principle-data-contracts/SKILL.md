---
name: severin-principle-data-contracts
description: "Use when choosing which Python data contracts belong on a module's boundary so modules stay independent, or reducing redundant and deeply chained models."
disable-model-invocation: true
metadata:
  version: "1.2.0"
---

# Keep only load-bearing data contracts

## Goal

Keep Python data contracts strictly to the shallow, minimal boundary shapes
that downstream consumers genuinely need so modules stay independent (Deep
Modules). Design boundaries from first principles, audit every class around
the core payload one decision at a time, and leave clean algorithmic
internals alone.

## Scope

Decide which exported types, fields, and validators belong on a module's
boundary, expose questionable consumer demands, flatten deeply chained
contracts, and enforce validation at external or persisted edges.

Leave HTTP routes and status codes to HTTP planning, internal business
state invariants to domain modeling, call-site typing to type safety, and
writing new legacy migration pipelines outside this skill.

## Decision tree

Evaluate **one module at a time**, walking all 4 checks in order:

```text
1. CORE PAYLOAD (from zero, before reading existing classes)
What raw facts does the downstream consumer genuinely need, and what shape
fits how it reads (e.g. flat markdown for LLMs/retrieval, flat fields for
structured callers)?
├── Duplicate exported class or subclass → merge into one canonical contract
├── Chains 3+ nested levels or leaks parser AST → flatten; hide internals
├── Stored field computable from sibling fields (e.g. ratio from count/total)?
│   └── Yes → drop stored duplicate; compute via property or method
├── Dead legacy migration validator (@model_validator(mode="before") shim)?
│   └── Yes, and backward compatibility is not required → delete validator
└── External or persisted edge:
    ├── Own schema → reject unknown fields (extra="forbid")
    └── Third-party schema → ignore unknown fields; declare only read fields

2. SURROUNDING BOUNDARY CLASSES (audit every remaining exported class)
├── Config or mode enum?
│   ├── External vendor (cost, quotas, API outages) → keep configurable
│   └── Local pure algorithm (parser, formatter) → hide 1 winner inside
│       the module; test variants on a git branch
├── Input wrapper class (*Input)?
│   ├── Wraps upstream result + unused object → delete; pass upstream directly
│   ├── Bundles 2-3 plain arguments for 1 function (no serialization/reuse)?
│   │   └── Yes → delete wrapper; pass arguments directly to the function
│   └── Joins 3+ distinct inputs reused across callers/tests → keep flat
├── Result container (1 persisted unit, e.g. per entity)?
│   └── Read across modules or saved per unit → keep shallow container
├── Trivial 2-field key/value item class (no own behavior)?
│   └── Only maps key -> scalar inside 1 parent container → replace with
│       dict[K, V] on parent (validate keys/values on parent)
└── Error class?
    ├── Isolates 1-item failure from failing the batch → keep minimal
    │   (item key + reason); strip duplicated parent IDs and unused timestamps
    └── No external reader → drop

3. HIDDEN INTERNAL DEPENDENCY CHECK (before deleting any persisted field)
Does the producer itself read that field from saved previous outputs
(for incremental resume or skip-unchanged cache)?
├── Yes, and the field stores bloated data (e.g. raw blob/HTML)
│   → replace with a short content hash (e.g. content_hash)
└── No → safe to delete

4. UNEXPORTED / ZERO-EXTERNAL-IMPORTER CLASSES (0 external importers)
├── Algorithmic helper (state machine, buffer, parser tracker)?
│   └── Leave alone — Deep Modules hide real internal machinery
└── Pure logging or telemetry bag (especially inside models.py)?
    └── Delete class; format the diagnostic detail directly in the log call
```

Why each rule exists:

- **Raw ingredients and consumer shape first**: Reading existing classes
  first treats old abstractions and sloppy shortcuts (such as a downstream
  consumer reading raw input blobs or internal parser modes) as design
  truth. Shaping the payload for how the real consumer reads eliminates
  unnecessary nesting immediately.
- **Audit all 4 boundary roles**: Stopping after the core payload leaves
  behind ceremony input wrappers, trivial key/value item classes, dead
  legacy validators, stored derived fields, and internal algorithm toggles
  leaked across modules.
- **No stored derived fields or dead shims**: Storing both a count and its
  ratio forces extra consistency validators so fields cannot drift apart;
  leaving old `mode="before"` migration shims after breaking a schema keeps
  dead code on the public contract.
- **Vendor knob vs local algorithm**: External vendors fail, rate-limit,
  and cost money, so runtime switching earns its place in config. Local
  pure code is free and deterministic; keeping two implementations on
  `main` pays a permanent maintenance tax when git branches benchmark
  variants cleanly on saved inputs.
- **Algorithmic helper vs logging bag**: Private state machines and buffers
  keep internal code clean, whereas a 7-field diagnostics dataclass in
  `models.py` used only to build one log string adds a type without hiding
  any complexity.
- **Hidden producer reads**: Deleting a persisted field that the module
  itself compares on re-runs silently breaks incremental caching; swapping
  raw blobs for a short hash keeps re-runs fast without bloating storage.
- **Never judge a class by name alone**: People cannot decide whether to
  keep or cut a class until they see its actual fields, who reads it, and
  what breaks or simplifies under each choice.

## Workflow

Work on **one module at a time**. Never dump an entire repository's models
into one review or ask the user to decide on a class without showing its
fields.

### 1. Define raw ingredients from zero (required checkpoint)

Before inspecting existing Python classes or naming any current model:

1. State what internal complexity this module hides and which downstream
   modules consume its output.
2. List the **3 to 6 raw ingredients** those consumers genuinely need to
   make their business decision, and explain briefly why a bare string or
   unstructured blob is not enough.

Wait for the user to confirm or adjust the raw ingredients before opening
today's classes.

Done when the raw ingredients are agreed independently of existing code.

### 2. Lock the core payload on 1 real example (required checkpoint)

Turn the agreed raw ingredients into the minimal core class(es) shaped for
the actual consumer and show **one pretty-printed JSON example** (from a
real sample payload in brownfield repos, or a realistic fixture in
greenfield):

- Resolve representation choices **one decision at a time** (flat vs
  nested, clean text/markdown vs block tree, separate deduplicated
  collections vs inline links).
- Check every field against the real consumer (LLM, classifier, retrieval,
  or downstream module) and ask whether anything essential is missing.

Wait for the user to approve the exact core shape and fields.

Done when the core contract and its JSON example are approved.

### 3. Measure today's boundary, shims, and hidden reads (brownfield)

Skip to Step 5 for greenfield modules. For an existing module, run
`scripts/inventory_models.py` on that single module:

```bash
uv run --script <skill-dir>/scripts/inventory_models.py \
  --repo <repo> --module <module> --check-fields --check-architecture --json
```

Pass `--source <dir>` when the repository has no `tach.toml` or
`.importlinter` and uses non-standard roots. Inspect:

- Every exported class (core payload, config/mode enums, `*Input` wrappers,
  result containers, trivial 2-field item classes, error classes), its
  fields, and its exact external readers.
- Any `DEPTH >= 3`, `SUB >= 10`, `subclass_of_model`, `field_overlap`,
  `UNREAD_EXT`, stored derived fields, or dead legacy
  `@model_validator(mode="before")` shims.
- The module's own incremental/resume code for hidden reads of persisted
  fields slated for deletion (replace bloated blobs with a short hash).
- Zero-external-importer classes: separate real algorithmic helpers (leave
  untouched) from logging/diagnostics bags sitting in `models.py` (flag
  for deletion).

Done when every class, field, and legacy validator in the module is mapped
against the Decision tree and hidden producer reads are checked.

### 4. Settle remaining boundary classes one by one (required checkpoint)

Never dump all remaining classes into one batch decision. Walk each open
class or cleanup group **1 decision per turn**:

1. Show the class's **exact current fields** in a short code snippet (and
   the upstream class side-by-side when evaluating an input wrapper).
2. List the **exact external modules** that read it, in plain words (avoid
   unexplained jargon like "public" — say which modules import it).
3. Whenever proposing deletions (classes, fields, or legacy validators),
   **list every exact symbol 1 per line** with what it does — never group
   them behind a vague count like "4 old validators".
4. Offer **2 concrete options** (recommended first) with explicit gain and
   loss for each. If the user asks how a class works, trace 1 real example
   in 3 short steps before re-asking.

Finish with a concise summary (before -> after class count, final boundary
classes, untouched private helpers) and wait for approval before editing.

Done when every remaining boundary class and deletion is settled and
approved.

### 5. Apply approved changes

Implement only the approved decisions for this module:

- Parse external or persisted inputs once at the edge; set
  `ConfigDict(extra="forbid")` on own schemas and `extra="ignore"` on
  third-party payloads.
- Merge duplicate boundary classes, flatten approved deep chains, swap
  bloated cache fields for a short hash where approved, replace stored
  derived fields with computed properties/methods, and delete approved
  wrappers, mode enums, logging bags, dead fields, or legacy validators;
  update downstream consumers, `tach.toml` interfaces, and tests together
  so zero dead aliases remain.

Done when every approved change is applied and zero unapproved deletions
or shadow copies remain.

## Avoid: duplicate subclass, leaked mode knob, and bloated cache field

```python
from enum import StrEnum
from pydantic import BaseModel, model_validator


class ParserMode(StrEnum):  # local algorithm choice leaked across modules
    FAST = "fast"
    ALT = "alt"


class DocumentBody(BaseModel):
    sections: list[dict[str, str]]


class ExtractedDocument(DocumentBody):  # duplicate boundary class
    url: str
    raw_html: str | None = None  # raw blob saved only for skip-unchanged cache
    parser_mode: ParserMode
    language: str | None = None  # unread by any downstream module

    @model_validator(mode="before")
    @classmethod
    def migrate_old_field(cls, data: dict) -> dict:  # dead legacy shim
        return data
```

## Prefer: one shallow boundary built from raw ingredients

```python
from pydantic import BaseModel, ConfigDict


class DocumentLink(BaseModel):
    model_config = ConfigDict(extra="forbid")

    url: str
    text: str


class Document(BaseModel):  # single flat contract hiding 1 internal parser
    model_config = ConfigDict(extra="forbid")

    requested_url: str
    final_url: str
    title: str
    markdown: str
    links: list[DocumentLink]
    content_hash: str  # replaces raw_html for incremental re-runs
```

Downstream modules depend only on one flat payload; parser internals stay
hidden inside the module.

## Bundled scripts

- `scripts/inventory_models.py` (`uv run --script`): CLI analyzer using
  `griffe` (own + inherited fields, MRO) and `networkx` (`max_chain_depth`,
  `nested_subtree`, `field_overlap`), backed by `scripts/arch_tools.py`
  (`tach.toml`/`.importlinter` loader, `grimp` import graph, `jedi`
  external field references, and `tach check` / `lint-imports`).

## Gotchas

- Algorithmic private helpers (`0` external importers, not exposed in
  `tach.toml`) are hidden implementation, not contract bloat; distinguish
  them from logging-only diagnostic dataclasses sitting in `models.py`.
- `jedi` (`--check-fields`) runs statically without the target repo's
  `.venv`; verify `UNREAD_EXT` fields with a quick source search before
  deleting them.
- Static import analysis via `grimp` can miss FastAPI `response_model`
  schemas or external library exports; confirm before deleting.
- `ConfigDict(extra="forbid")` is not inherited automatically unless a
  shared base sets it; verify each own-schema model explicitly.

## Verify

1. **Contract behavior**: For every new or modified boundary contract, test
   one valid payload, one invalid payload (rejected at the edge), and one
   payload with an extra field (own schema raises `ValidationError`;
   third-party schema ignores it).
2. **Reduction and boundary proof (brownfield)**: Re-run
   `uv run --script <skill-dir>/scripts/inventory_models.py --repo <repo> --module <module> --check-fields --check-architecture`
   and compare boundary model count, `DEPTH/SUB`, and `UNREAD_EXT` against
   Step 3. Confirm `tach check` or `lint-imports` passes when configured.
3. **Type and test suite**: Run `ty check` and the affected tests. Confirm
   zero new type errors and zero broken callers.
