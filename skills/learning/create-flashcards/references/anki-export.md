# Anki export

Use the converter in this skill. Read [export details](export.md) for field
mapping and note identity.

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

From this skill's directory, using absolute input and output paths:

```bash
python3 scripts/json_to_apkg.py /path/cards.json --output /path/cards.apkg
```

The converter requires `genanki`. If it is missing, install it in the active
Python environment only after the project context is clear. Report the actual
package path, deck name, and exported card count only after the conversion
succeeds. On failure, preserve the JSON and report the blocking error.

Do not hand-edit the `.apkg`. Change the JSON or `scripts/json_to_apkg.py`.
Do not edit `assets/` unless the user asks for a different card look.

## Media

The converter does not bundle images or GIFs. Keep media in Markdown. When
a card needs media, use an equivalent standalone text prompt and run the
shuffled review checks again. If no equivalent preserves the test, ask whether
to omit that card from the package or deliver it in Markdown only.
