# Anki export

Use the existing converter in the sibling `anki-flashcards` directory. Read
[export details](../../anki-flashcards/references/export.md) for field mapping
and note identity. Use the converter, not the sibling skill's drafting rules.
If the sibling is unavailable, return the JSON and say why no package exists.

Use the cards JSON that passed `scripts/check_cards.py`. Its schema:

```json
{
  "topic": "Deck name",
  "cards": [
    {
      "question": "Standalone question",
      "answer": "Minimum correct answer",
      "explanation": "Optional explanation"
    }
  ]
}
```

The converter uses the question as the note identity and renders fields as
HTML. Escape literal HTML in text.

From the `create-flashcards` directory, using absolute input and output paths:

```bash
python3 ../anki-flashcards/scripts/json_to_apkg.py /path/cards.json --output /path/cards.apkg
```

The converter requires `genanki`. Report the actual package path, deck name,
and exported card count only after the conversion succeeds. On failure,
preserve the JSON and report the blocking error.

## Media

The converter does not bundle images or GIFs. Keep media in Markdown. When
a card needs media, use an equivalent standalone text prompt and run the
shuffled review checks again. If no equivalent preserves the test, ask whether
to omit that card from the package or deliver it in Markdown only.
