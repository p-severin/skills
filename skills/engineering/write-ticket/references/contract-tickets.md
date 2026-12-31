# Contract tickets

Use this mode when the user wants a plan, spec, or conversation turned into
tracker tickets whose interface, rules, and test names are fixed in a code
contract before implementation. Prose leaves room to guess. A type checker,
a lint, or a named test does not. Put every decision that code can express
into code. Prose carries only the goal and the reasons.

Keep the approval and publishing gates from `SKILL.md` and
[publishing](publishing.md). This file owns the contract, the ticket body,
and the extra quizzes.

## Vocabulary

- **Contract**: the code boundary of one feature. Types, error classes, stub
  signatures, new checks, and the CLI contract when a command changes. One
  contract PR and one contract issue hold it.
- **Mechanism**: what enforces a rule. One of `type`, `lint`, `test`,
  `formal`, or `review`. `review` marks a rule no tool enforces yet.
- **Tracer bullet**: a ticket that cuts a narrow, complete path through every
  layer the change crosses and is verifiable on its own.
- **Frontier**: the tickets whose blockers are all closed.

## Process

1. Gather the source. State the feature goal in one sentence and list every
   decision already made, each with its source.
2. Read the repo's tracker rules, glossary, ADRs, and verification skills.
   Write every ticket in the glossary's terms.
3. Trace the real code. Sketch two contracts that differ in who owns each
   piece of state and where the module boundaries sit. Pick the one where
   each piece of state has one owner, each task has one way to do it, and
   callers know the least.
4. Write contract code by these rules:
   - Model data as `Protocol`, frozen `@dataclass`, or pydantic models in
     Python, and as interfaces or types in TypeScript. Make illegal states
     unrepresentable.
   - Give every error a caller branches on its own exception class.
   - Write stub bodies as `...` in protocols and `raise NotImplementedError`
     in functions.
   - Write no comments and no docstrings. Move a rule that needs words into
     Constraints with a mechanism.
   - Add a CLI contract only when the feature adds or changes a command.
     Show one invocation, every exit code, and the output format for each
     code.
5. Quiz 1: show the contract code, the CLI contract, the feature-wide rules
   table, and the rejected shape in two lines. Iterate until the user
   approves the contract explicitly.
6. Slice into tracer-bullet tickets. Put prefactoring first. Sequence a wide
   refactor as a parallel change: add the new form, migrate call sites in
   batches, then remove the old form. Every ticket is blocked by the
   contract issue. Add an edge between two tickets only when one genuinely
   gates the other.
7. Quiz 2: show a numbered list with title, blockers, Goal, and contract
   symbols. Iterate until the user approves the breakdown explicitly.
8. Publish in this order: contract issue, contract PR on
   `contract/<feature-slug>`, then tickets in dependency order. Leave the
   source issue open. Watch the contract PR until CI is green.

Read [the example](contract-example.md) before the first body. For local
files, follow [contract local files](contract-local-files.md).

## Ticket body

Title every ticket with the behaviour it delivers. Write in English.

````markdown
## Goal

<One sentence: the behaviour a user of this surface observes when done.>

## Context

**Problem.** <One or two sentences: what is missing today and why it matters.>

**Decisions.**

- <Decision> (source: user, YYYY-MM-DD | ADR-NNNN | #NN)

Feature-wide context: #<contract issue>

## Interface

Implements from #<contract PR>:

- `<Type>`
- `<function>`

The contract is fixed. If it blocks the Goal, stop, describe the conflict in
a comment on this issue, and wait for the user's decision.

## How to verify

```python
def test_<behaviour>(): ...
```

```gherkin
Given <state>
When <action>
Then <observable effect>
```

## Constraints

| Rule | Mechanism |
| --- | --- |
| <Rule> | type: `<Type>` |

## Out of scope

- <Item>: #<ticket>
- <Item>: not planned
````

- **Goal** is one sentence about observable behaviour.
- **Context** holds only this ticket's decisions.
- **Interface** names contract symbols and never copies their code.
- **How to verify** gives every test a name and an empty body, then its
  gherkin block. Every `Then` is an observable effect.
- **Constraints** gives every rule a mechanism.
- **Out of scope** points each item to the ticket that owns it or marks it
  `not planned`.

Name symbols, commands, and tests. Leave out file paths and line numbers.

## Contract issue body

Use the same headings, scoped to the whole feature. **How to verify** is
that the contract PR passes the repo checks.
