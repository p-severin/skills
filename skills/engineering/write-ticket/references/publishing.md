# Publish the approved breakdown

## 1. Confirm the destination and scope

Check the project's tracker, labels, parent and dependency conventions.
If the destination is unknown, ask. Look for existing tickets covering the
same outcome. Propose reuse instead of creating duplicates. For public
tickets, remove private context and use only evidence safe to share.

Show a numbered breakdown, even for one ticket. Include the destination,
create or update action, title, outcome, acceptance criteria and blockers.
For updates, identify the target and summarize the changes. Flag assumptions,
unresolved work and any separate contract PR.

Ask for approval to publish that breakdown. A request to create issues is
not approval of a breakdown the user has not seen. One approval covers the
set. Follow stricter project gates. If scope, criteria, blockers or targets
change, get fresh approval for the affected work only.

**Done when:** the user approved the proposed actions and any required
interface approval is in place. Otherwise stop before writing.

## 2. Apply only the approved changes

- Publish prerequisites first. Replace draft references with real IDs.
  Use native blocking and parent relationships when supported. Otherwise
  write the references in the ticket. Leave the parent open and its body
  unchanged unless the approved update targets it.
- Follow project label rules. If a required decision or prerequisite is
  missing, keep the ticket off the ready queue.
- For a local tracker, write one file per ticket in the approved directory.
  Use stable file IDs for dependencies.
- Before an update, re-read the target. Preserve unrelated edits. If a
  concurrent change conflicts with the approved plan, pause that update.
- After a partial failure, list successful writes and remaining actions.
  Check the tracker before retrying so a lost response cannot create a
  duplicate.

Read back titles, criteria, parents, blockers and status. Compare them
with the approved breakdown. Do not start implementation.

**Done when:** the user has verified links or paths, the list of tickets
that can start and a record of any unverified or failed actions.
