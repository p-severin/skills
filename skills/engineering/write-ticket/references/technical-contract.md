# Fix the shared interface before splitting its implementation

Trace one input from producer to consumer. Identify the first place two
implementations could each pass their own tests yet disagree. Fix that
boundary, not the internals. If the existing interface already covers the
case, link it and skip a new contract.

1. Show the proposed interface in the project's language. Name the owner,
   affected consumers, inputs, outputs, errors callers distinguish and any
   compatibility requirements. For a CLI include an invocation, output and
   exit codes. Keep internal algorithms out.
2. Show one example crossing the boundary. Map each rule to a type, check,
   test or explicit review step. Include the failure case when the contract
   defines one. Fix test names only when the project or a consumer relies
   on them.
3. Keep the interface in one place. For a single ticket, add the contract
   section from [the contract template](../assets/contract-ticket.md).
   For work shared by several tickets, use that section in a single owner
   ticket. Dependents reference its symbols and examples by ID.
4. If consumers need a shared artifact before implementation can start,
   propose a separate contract PR with just the declarations and checks.
   Show which tickets it blocks. If a link to the approved specification
   suffices, skip the PR.

**Approval:** for a draft, mark the proposed interface pending and continue
drafting. For publication, get explicit approval of the new interface
before asking for approval of the breakdown. Reuse an existing approval
unless the interface changes. Neither approval authorizes code changes.

If the user separately requests the contract PR, follow project branch and
verification rules. Link the PR to its owner ticket. Keep consumers blocked
until the required artifact is available. If a check fails, report it and
leave the dependency in place.
