---
name: obsidian-notes
description: "Use when the user wants notes found, created, edited, summarized, or organized in an Obsidian vault."
disable-model-invocation: true
metadata:
  version: "1.1.0"
---

# Obsidian Vault

## Goal

Find, draft, or change notes in the user's vault without writing until they
approve, and without opening Daily Notes unless they explicitly ask.

## Vault

Use `~/Documents/just-stefan-things`. Obsidian Sync skips hidden root files.

Periodic Notes use `Templates/Daily.md`, `Weekly.md`, `Monthly.md`,
`Quarterly.md`, and `Yearly.md`. Weekly notes live in
`Zapiski & Notatki/Weekly Notes`. Weeks start Monday. The weekly filename is
the Monday date `YYYY-MM-DD`.

Callouts `[!goals]` and `[!ritual]` are styled by the CSS snippet
`periodic-notes.css`. The local plugin Callout Guard keeps the cursor out of
those callouts, except in `Templates/`. Daily notes use Meta Bind 1-5
ratings. Vim settings live in `_resources/vimrc.md` for the Vimrc Support
plugin.

## Hard Safety Rules

- Never write, edit, move, rename, or delete vault files without showing the full proposed content or plan and receiving explicit user approval.
- Read or write files in `Zapiski & Notatki/Daily Notes/` only when the user explicitly asks.
- Editing `Templates/` is allowed when the user asks.
- Never create new folders without asking first. Propose folder name and location, then wait for approval.
- For existing-note edits, read the note first, propose the change in chat, and wait for approval before writing.

## Workflow Router

- **Search/read**: search by filename, content, or backlinks. Skip Daily Notes unless the user explicitly asks.
- **Create**: draft note; choose folder; show filename, folder, and full content; wait for approval; write.
- **Edit**: read target note; propose the change; wait for approval; write.
- **Summarize**: list notes in the target folder or topic; summarize themes, key notes, and count.
- **Organize**: scan the target area; present a plan; execute only after approval.

## References

- Read `references/folders.md` when choosing a destination folder.
- Read `references/style.md` before drafting or editing note content.
- Read `references/workflows.md` when the request needs detailed steps.
