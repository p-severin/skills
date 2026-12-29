# Review page

## Build

Read `assets/case.html` to see how it works, then copy it to
`~/.agents/skill-refine/<skill>/index.html`. Use one
`<section class="aspect" data-tab="...">` per flaw, so the user can review
several at once. Add `data-answered` to a finished one.

Each tab is in the user's language, has at most 60 visible words and shows:

1. the problem
2. the shared steps, with quotes
3. what happens now, in red
4. what happens after the fix, in green
5. gain and loss
6. one question; when it offers ways to fix, the radio options are the ways
   plus "none"

Label text that is not a real result as a preview. For a visual fault, use a
crop of the real screen. Check desktop and phone widths before you show it.

## Show

Without `lavish-axi`, open the file and take the answer in chat; the form hides
itself. With it:

1. `lavish-axi <file>` opens the page for the user.
2. Run `lavish-axi poll <file>` as a tracked background job. It exits after one
   answer, so start it again after each one while the page is open. Otherwise
   the user sees "Your agent is not listening".
3. Read every finished poll before you reply in chat or close the page, and
   never kill a poll without reading its output. An answer was once lost this
   way and the user was asked again.
4. After the last answer, run `lavish-axi end <file>`. If they closed the
   page themselves, do not reopen it.
