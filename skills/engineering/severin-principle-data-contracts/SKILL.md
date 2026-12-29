---
name: severin-principle-data-contracts
description: "Use when choosing which Python data contracts belong on a module's boundary so modules stay independent, or reducing redundant and deeply chained models."
disable-model-invocation: true
metadata:
  version: "1.0.0"
---

# Keep only load-bearing data contracts

## Goal

Keep Python data contracts strictly to the shallow, minimal boundary shapes
that downstream consumers genuinely need so modules stay independent (Deep
Modules). Design boundaries from first principles, remove duplicate, leaky,
and unread boundary models, and leave clean private module internals alone.

## Scope

Decide which public types and fields belong on a module's boundary, expose
questionable consumer demands, flatten deeply chained contracts, and
enforce validation at external or persisted edges.

Leave HTTP routes and status codes to HTTP planning, internal business
state invariants to domain modeling, call-site typing to type safety, and
legacy payload migration outside this skill.

## Decision tree

Evaluate **one module at a time**, starting from the downstream consumer's
raw ingredients — never from today's model list:

```text
1. FIRST-PRINCIPLES TEST (from zero, before reading existing models)
Does a downstream consumer genuinely need this fact to make its business
decision (not merely because of an old shortcut in today's code)?
├── No, and 0 external reads today   → safe cut from boundary
├── No, but read today by a consumer → flag questionable consumer demand
│                                       (fix consumer + contract together)
└── Yes (genuine boundary contract)
    ├── Duplicate public class for same entity (or subclass)?
    │   └── Yes → merge into one canonical boundary contract
    ├── Chains 3+ nested model levels or leaks internal sub-models?
    │   └── Yes → flatten into one shallow shape; hide internals inside module
    └── External or persisted edge?
        ├── Own schema (files, queues, internal contracts)
        │   └── Reject unknown fields (extra="forbid") so typos fail fast
        └── Third-party schema (external APIs, webhooks)
            └── Ignore unknown fields; declare only fields you read

2. PRIVATE MODULE INTERNALS (0 external importers, not exposed)
└── Leave alone — Deep Modules hide private helpers inside the module.
```

Why each rule exists:

- **Raw ingredients before existing code**: Reading existing classes first
  treats old abstractions and sloppy downstream shortcuts (such as a
  classifier reading raw HTML or parser mode) as design truth. Starting
  from the minimum facts needed to make the business decision exposes what
  never belonged on the boundary.
- **Concrete example before code edits**: Abstract field lists hide
  friction until you inspect a real payload. One pretty-printed JSON
  example reveals immediately whether the shape works for its actual
  consumer (an LLM, retrieval pipeline, or downstream service).
- **Deep Modules over model ceremony**: A boundary contract earns its place
  by hiding internal complexity so downstream modules survive internal
  rewrites. Do not debate Pydantic vs dataclass on private helpers, and do
  not delete useful private structs (`0` external imports) that keep
  internal code clean.
- **No deep class chaining**: A boundary contract that drags `depth >= 3`
  or `nested_subtree >= 10` couples every downstream caller to the
  producer's internal machinery.
- **Own vs third-party unknown fields**: Rejecting unknown fields on your
  own persisted contracts catches typos and drift immediately; ignoring
  them on third-party responses stops upstream additions from breaking you.

## Workflow

Work on **one module at a time**. Never dump an entire repository's models
into one review or overwhelm the user with walls of text.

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

### 2. Lock the shape on 1 real example (required checkpoint)

Turn the agreed raw ingredients into the minimal boundary class(es) and
show **one pretty-printed JSON example** (built from a real sample payload
in brownfield repos, or a realistic fixture in greenfield):

- Resolve representation choices **one decision at a time** (for example:
  one flat class vs wrapper + nested body, single formatted text field vs
  nested block tree, separate deduplicated links vs inline URLs).
- Check every field against the real consumer (LLM, classifier, retrieval,
  or downstream module) and ask whether anything essential is missing.

Wait for the user to approve the exact target shape and fields.

Done when the target contract and its JSON example are approved.

### 3. Measure today's boundary against the target shape (brownfield)

Skip to Step 5 for greenfield modules. For an existing module, run
`scripts/inventory_models.py` on that single module:

```bash
uv run --script <skill-dir>/scripts/inventory_models.py \
  --repo <repo> --module <module> --check-fields --check-architecture --json
```

Pass `--source <dir>` when the repository has no `tach.toml` or
`.importlinter` and uses non-standard roots. Map every existing class and
field in the module against the approved shape from Step 2:

- **Remove or merge**: duplicate public classes, subclasses
  (`subclass_of_model`, `field_overlap`), and deeply chained wrappers
  (`DEPTH >= 3` or `SUB >= 10`).
- **Drop from boundary**: unread fields (`UNREAD_EXT`) and leaky internal
  fields read only due to old consumer shortcuts (plan the consumer fix
  alongside the contract cut).
- **Keep untouched**: private single-module helpers (`OTHER_B = 0`, not
  exposed in `tach.toml`).

Done when every class and field in the module is classified against the
approved target shape.

### 4. Confirm the cut list (required checkpoint)

Present the concrete cut list in plain chat as clean vertical lists:

- Public classes to remove or merge.
- Boundary fields to drop (noting any downstream caller that must stop
  reading them).
- Final boundary classes kept.
- Private internal helpers left untouched.

Wait for explicit user approval before modifying any code.

Done when the user approves the exact cut list.

### 5. Apply approved changes

Implement only the approved decisions for this module:

- Parse external or persisted inputs once at the edge; set
  `ConfigDict(extra="forbid")` on own schemas and `extra="ignore"` on
  third-party payloads.
- Merge duplicate boundary classes, flatten approved deep chains, and drop
  approved dead or leaky fields; update downstream consumers, `tach.toml`
  interfaces, and tests together so zero dead aliases remain.

Done when every approved change is applied and zero unapproved deletions
or shadow copies remain.

## Avoid: duplicate subclass and leaky internal demand

```python
from pydantic import BaseModel


class PageContent(BaseModel):
    sections: list[dict[str, str]]


class ExtractedPage(PageContent):  # duplicate boundary class
    url: str
    source_html: str | None = None  # raw HTML duplicated from upstream fetch
    parser_mode: str = "fast"       # internal parser choice leaked outward
    language: str | None = None     # unread by any downstream module
```

Two classes describe one page, an unread field sits on disk, and internal
parser details leak onto every downstream module.

## Prefer: one shallow boundary built from raw ingredients

```python
from pydantic import BaseModel, ConfigDict


class PageLink(BaseModel):
    model_config = ConfigDict(extra="forbid")

    text: str
    href: str


class Page(BaseModel):  # single flat contract hiding parser internals
    model_config = ConfigDict(extra="forbid")

    url: str
    final_url: str
    title: str
    sitename: str
    markdown: str
    links: list[PageLink]
```

Downstream modules depend only on one flat payload; private parser helpers
stay hidden inside the module.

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
