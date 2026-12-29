---
name: severin-principle-data-contracts
description: "Use when choosing which Python data contracts belong on a module's boundary so modules stay independent, or reducing redundant and deeply chained models."
disable-model-invocation: true
metadata:
  version: "1.1.0"
---

# Keep only load-bearing data contracts

## Goal

Keep Python data contracts strictly to the shallow, minimal boundary shapes
that downstream consumers genuinely need so modules stay independent (Deep
Modules). Design boundaries from first principles, audit every class around
the core payload one decision at a time, and leave clean private module
internals alone.

## Scope

Decide which exported types and fields belong on a module's boundary, expose
questionable consumer demands, flatten deeply chained contracts, and
enforce validation at external or persisted edges.

Leave HTTP routes and status codes to HTTP planning, internal business
state invariants to domain modeling, call-site typing to type safety, and
legacy payload migration outside this skill.

## Decision tree

Evaluate **one module at a time**, walking all 4 checks in order:

```text
1. CORE PAYLOAD (from zero, before reading existing classes)
What raw facts does the downstream consumer genuinely need, and what shape
fits how it reads (e.g. flat markdown for LLMs/retrieval, flat fields for
structured callers)?
├── Duplicate exported class or subclass → merge into one canonical contract
├── Chains 3+ nested levels or leaks parser AST → flatten; hide internals
└── External or persisted edge:
    ├── Own schema → reject unknown fields (extra="forbid")
    └── Third-party schema → ignore unknown fields; declare only read fields

2. SURROUNDING BOUNDARY CLASSES (audit every remaining exported class)
├── Config or mode enum?
│   ├── External vendor (cost, quotas, API outages) → keep configurable
│   └── Local pure algorithm (parser, formatter) → hide 1 winner inside
│       the module; test variants on a git branch
├── Input wrapper class?
│   └── Wraps upstream result + unused object → delete; pass upstream result
│       directly unless decoupling the two modules is an explicit goal
├── Result container (1 persisted unit, e.g. per entity)?
│   └── Read across modules or saved per unit → keep shallow container
└── Error class?
    ├── Isolates 1-item failure from failing the batch → keep minimal
    │   (item key + reason); strip duplicated parent IDs and unused timestamps
    └── No external reader → drop

3. HIDDEN INTERNAL DEPENDENCY CHECK (before deleting any persisted field)
Does the producer itself read that field from saved previous outputs
(for incremental resume or skip-unchanged cache)?
├── Yes, and the field stores bloated data (e.g. raw HTML)
│   → replace with a short content hash (e.g. source_hash)
└── No → safe to delete

4. PRIVATE MODULE INTERNALS (0 external importers, not exposed)
└── Leave alone — Deep Modules hide private helpers inside the module.
```

Why each rule exists:

- **Raw ingredients and consumer shape first**: Reading existing classes
  first treats old abstractions and sloppy shortcuts (such as a classifier
  reading raw HTML or parser mode) as design truth. Shaping the payload for
  how the real consumer reads (clean markdown for LLMs/retrieval rather
  than a parser AST) eliminates unnecessary nesting immediately.
- **Audit all 4 boundary roles**: Stopping after the core payload leaves
  behind bloated input wrappers, dead error timestamps, duplicated parent
  IDs, and internal algorithm toggles leaked across 5 modules.
- **Vendor knob vs local algorithm**: External vendors fail, rate-limit,
  and cost money, so runtime switching earns its place in config. Local
  pure code is free and deterministic; keeping two implementations on
  `main` pays a permanent maintenance tax when git branches benchmark
  variants cleanly on saved inputs.
- **Hidden producer reads**: Deleting a persisted field that the module
  itself compares on re-runs silently breaks incremental caching; swapping
  raw blobs for a short hash keeps re-runs fast without bloating storage.
- **Never judge a class by name alone**: People cannot decide whether to
  keep or cut a class until they see its actual fields, who reads it, and
  what breaks or simplifies under each choice.
- **Deep Modules over model ceremony**: Do not debate Pydantic vs dataclass
  on private helpers, and never delete useful private structs (`0` external
  importers) that keep internal code clean.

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
  nested, clean markdown vs block tree, separate deduplicated links vs
  inline URLs).
- Check every field against the real consumer (LLM, classifier, retrieval,
  or downstream module) and ask whether anything essential is missing.

Wait for the user to approve the exact core shape and fields.

Done when the core contract and its JSON example are approved.

### 3. Measure today's boundary and hidden reads (brownfield)

Skip to Step 5 for greenfield modules. For an existing module, run
`scripts/inventory_models.py` on that single module:

```bash
uv run --script <skill-dir>/scripts/inventory_models.py \
  --repo <repo> --module <module> --check-fields --check-architecture --json
```

Pass `--source <dir>` when the repository has no `tach.toml` or
`.importlinter` and uses non-standard roots. Inspect:

- Every class exported outside the module (core payload, config/mode enums,
  input wrappers, result containers, error classes), its fields, and its
  exact external readers.
- Any `DEPTH >= 3`, `SUB >= 10`, `subclass_of_model`, `field_overlap`, or
  `UNREAD_EXT` findings.
- The module's own incremental/resume code for hidden reads of persisted
  fields slated for deletion (replace bloated blobs with a short hash).
- Private single-module helpers (`OTHER_B = 0`, not exposed in `tach.toml`)
  so they stay explicitly untouched.

Done when every exported class and field in the module is mapped against
the Decision tree and hidden producer reads are checked.

### 4. Settle remaining boundary classes one by one (required checkpoint)

Never dump all remaining classes into one batch decision. Walk each open
class (config/mode enum, input wrapper, result container, error class) **1
decision per turn**:

1. Show the class's **exact current fields** in a short code snippet (and
   the upstream class side-by-side when evaluating an input wrapper).
2. List the **exact external modules** that read it, in plain words (avoid
   unexplained jargon like "public" — say which modules import it).
3. Offer **2 concrete options** (recommended first) with explicit gain and
   loss for each. If the user asks how a class works, trace 1 real example
   in 3 short steps before re-asking.

Finish with a concise summary (before -> after class count, final boundary
classes, untouched private helpers) and wait for approval before editing.

Done when every remaining boundary class is settled and approved.

### 5. Apply approved changes

Implement only the approved decisions for this module:

- Parse external or persisted inputs once at the edge; set
  `ConfigDict(extra="forbid")` on own schemas and `extra="ignore"` on
  third-party payloads.
- Merge duplicate boundary classes, flatten approved deep chains, swap
  bloated cache fields for a short hash where approved, and drop approved
  wrappers, mode enums, or dead fields; update downstream consumers,
  `tach.toml` interfaces, and tests together so zero dead aliases remain.

Done when every approved change is applied and zero unapproved deletions
or shadow copies remain.

## Avoid: duplicate subclass, leaked mode knob, and bloated cache field

```python
from enum import StrEnum
from pydantic import BaseModel


class ExtractionMode(StrEnum):  # local parser choice leaked to 5 modules
    FAST = "fast"
    ALT = "alt"


class PageContent(BaseModel):
    sections: list[dict[str, str]]


class ExtractedPage(PageContent):  # duplicate boundary class
    url: str
    source_html: str | None = None  # raw HTML stored just for skip-unchanged cache
    extraction_mode: ExtractionMode
    language: str | None = None     # unread by any downstream module
```

## Prefer: one shallow boundary built from raw ingredients

```python
from pydantic import BaseModel, ConfigDict


class PageLink(BaseModel):
    model_config = ConfigDict(extra="forbid")

    url: str
    text: str


class Page(BaseModel):  # single flat contract hiding 1 internal parser
    model_config = ConfigDict(extra="forbid")

    url: str
    final_url: str
    title: str
    sitename: str | None = None
    markdown: str
    links: list[PageLink]
    source_hash: str  # replaces raw source_html for incremental re-runs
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

- Private structs (`0` external importers, not exposed in `tach.toml`) are
  hidden implementation, not contract bloat; never propose deleting clean
  private helpers just because nothing outside imports them.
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
