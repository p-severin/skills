---
name: lavish-check
description: "Use when an agent has opened an HTML page with lavish-axi and is about to give the user its link."
metadata:
  version: "1.0.0"
---

# Lavish Check

## Goal

The user never opens a Lavish page with invisible text, missing fonts or
missing images. The page passes the script and a look at its screenshot first.

## Workflow

1. Run `lavish-axi <file>` and copy the session URL it prints. Check before
   `lavish-axi poll`: closing the check's window can end a running poll.
2. Run the script from this skill's directory on the session URL:

   ```bash
   bash scripts/check.sh http://127.0.0.1:4387/session/<id>
   ```

   Check the session URL, not the file or your own server. Lavish shows the
   page in a sandboxed frame that blocks files which load elsewhere.
3. Fix every `FAIL` line in the HTML and rerun until the script exits 0.
   Exit 2 means the check did not run. Tell the user the page is unchecked.
4. Open the screenshot the script names. Fix text that is cut off, overlaps
   or is too small to read. If the page has tabs or steps, open each one in
   the frame and look again, because the script sees only the first view.

**Done when:** the script exits 0 on the final HTML and you have looked at a
screenshot of every view.

## Gotchas

- Lavish blocks local font files. Embed the font as a `data:` URI in
  `@font-face`, or use a system font.
- A page without its own background shows white in Lavish. Set both `color`
  and `background` on `body`.
