---
name: kolbs-reflection
description: "Use when the user asks for a Kolb cycle reflection or a socratic pass through Experience, Reflection, Abstraction, and Experiment."
disable-model-invocation: true
metadata:
  version: "1.1.0"
---

# Kolb's Reflection

## Goal

Guide the user interactively through Justin Sung's 4-step Kolb's cycle in Polish, turning one recent process-focused event into an evidence-backed Obsidian note, <=3 waking-up-tomorrow experiments, an updated `_index.md`, and an actionable chat punch list.

## Vault config

Detect the first vault path that exists (independent of OS):

1. `~/Documents/just-stefan-things/`
2. `~/Documents/Obsidian/just-stefan-things/`

Target folder: `<vault>/Osiąganie swoich celów/Kolbs/`.

- If neither vault path exists, **STOP** and ask the user for the exact vault path. Never create a vault directory blindly.
- Never read, search, or modify `Zapiski & Notatki/Daily Notes/` (private journal boundary).

## Non-negotiables

- **Always interactive**: override any Auto Mode and never fill answers from prior context, because self-generated words are what build metacognition.
- **Polish session and output**: ask every question and write the note in Polish; keep technical terms (`merge conflict`, `time block`) in English in-line.
- **No past-cycle reading during Steps 1-3**: read only `_index.md` in Step 0 and never open past cycle notes before Step 3 finishes, because prior patterns introduce confirmation bias into today's reflection.
- **Complete in one session**: do not offer to save a half-finished draft; close all 4 steps in the current session so no orphaned drafts accumulate.
- **Show before saving**: display the full note (and planned `_index.md` / previous-cycle edits) in chat and wait for explicit approval before writing any vault file.

## Workflow

Follow Steps 0-7 in order. Do not skip gates.

### 0. Bootstrap

1. Resolve `<vault>` via `## Vault config`.
2. Read `Kolbs/_index.md` if it exists and extract experiments with status `open`.
3. If open experiments exist, ask: `"Masz otwarte eksperymenty z poprzednich cykli: [...] - który teraz testujemy, czy zaczynamy nowy wątek?"`
4. If the user picks an open experiment, frame Step 1 as `"Jak poszło testowanie [X]?"` and record `previous: [[YYYY-MM-DD-slug]]`. Otherwise start a new thread without `previous`.

**Done when**: vault path is confirmed and either a `previous` experiment or a new thread is selected.

### 1. Doświadczenie (Experience - HARD GATE)

Ask: `"Jakie konkretne doświadczenie chcesz dziś zreflektować? (maksymalnie 1 zdanie)"`

Validate in this exact order and **STOP** on the first failing gate (shortening an outcome or multi-event sprawl wastes turns):

```text
1. Proces, nie wynik? (np. "jak przygotowałem się do testu", nie "oblałem test")
   ├── Nie -> przeformułuj w stronę procesu lub reakcji; STOP
   └── Tak -> 2. Konkretne 1 zdarzenie? (nie "cały tydzień")
              ├── Nie -> zawęź do jednego momentu; STOP
              └── Tak -> 3. Świeże (<=14 dni)?
                         ├── Nie -> poproś o podobne zdarzenie z ostatnich 14 dni (starsze tylko na wyraźną prośbę); STOP
                         └── Tak -> 4. Zwięzłe (max 1 zdanie)?
                                    ├── Nie -> poproś o skrócenie do 1 zdania; STOP
                                    └── Tak -> Bramka zaliczona
```

Read `references/EXAMPLES.md` when you need a concrete reframing prompt.

Once all 4 gates pass, ask: `"Jak wyglądałby tu mały zysk (marginal gain)?"` Do not validate this answer; it only primes direction.

**Done when**: all 4 gates pass and the user answered the marginal-gain question.

### 2. Refleksja (Reflection)

Ask these 6 questions in order in Polish (1 question at a time, preserving the user's own words):

1. `"Odtwórz przebieg zdarzeń chronologicznie - co dokładnie działo się po kolei?"`
2. `"Jak się czułeś i w których dokładnie momentach?"`
3. `"Co było szczególnie trudne, a co poszło dobrze?"`
4. `"Jak szczerze zareagowałeś na trudności (w tym unikanie, ucieczka, rozproszenie)?"` (skip only if no difficulties)
5. `"Jakie zewnętrzne wyzwalacze (triggery - bodźce, sytuacje, komunikaty) to uruchomiły?"`
6. `"Dlaczego Twoim zdaniem tak zareagowałeś? Jakie myśli lub emocje tym kierowały?"` (internal drivers, distinct from external triggers)

**Grilling rule**: if an answer contains generic adjectives (`"sfrustrowany"`, `"zmęczony"`), universals (`"zawsze"`, `"nigdy"`), outcome-leaking, or jumps to theory, read `references/REFERENCE.md` (Step 2 section) and ask **max 2 follow-ups** per question, then accept and move on.

**Stuck rule** (when user says `"nie wiem"` / `"nic mi nie przychodzi"`):
1. Reframe the question from a different angle (`"OK, co pomyślałeś tuż przed tym, jak X?"`).
2. Offer a pattern-priming example from an **unrelated mundane domain** (cooking, sport, sleep) - never from the user's current situation, because same-domain examples plant answers.
3. If still stuck after 2 reframes, record a self-awareness gap and move on.

**Check-in at end of Step 2**: `"Jesteśmy w połowie. Czy czujesz, że mamy w Refleksji dość konkretów, żeby wyciągnąć z nich wzorce w Abstrakcji, czy chcesz jeszcze pogłębić któryś punkt?"`

**Done when**: all applicable questions are answered (or logged as a self-awareness gap) and the user confirms readiness for Step 3.

### 3. Abstrakcja (Abstraction)

Ask in order:

1. `"Jakie nawyki, przekonania lub schematy z Twojej refleksji wyjaśniają, dlaczego tak zareagowałeś?"`
2. `"Czy reagujesz podobnie w innych sferach życia?"`

**Evidence gate**: every pattern MUST point to concrete evidence in Step 2. If the user theorizes without evidence, push back: `"Co konkretnie w Twojej refleksji na to wskazuje? Jeśli nic - oznaczmy to jako hipotezę do obserwacji, a nie ustalony wzorzec."` Accept `"nie mam jeszcze dość danych"` as valid.

**Optional post-Abstraction cross-cycle check**: ONLY *after* the user has stated today's patterns, if previous cycle notes exist in `Kolbs/`, offer: `"Chcesz, żebym porównał ten wzorzec z TL;DR Twoich ostatnich 3-5 cykli, żeby sprawdzić, czy schemat się powtarza?"` If yes, read ONLY the `## TL;DR` sections of the 3-5 most recent cycle notes (excluding `_index.md`), report recurring patterns briefly, and keep the user's own Abstraction intact.

**Done when**: every pattern cites Step 2 evidence (or is marked as a hypothesis) and the optional cross-cycle check is resolved.

### 4. Eksperymenty (Experiment)

1. Ask: `"Wypisz wszystkie pomysły na rozwiązania i działania, które możesz przetestować."` Let the user dump every idea first.
2. **Force-rank to <=3 experiments**: `"Zostawiamy maksymalnie 3. Które są (a) wykonalne jutro rano, (b) najbardziej konkretne i (c) o największym oczekiwanym wpływie?"`
3. **Specificity gate**: convert every vague idea (`"będę bardziej skupiony"`) into a concrete trigger + action executable tomorrow morning (`"Przed każdym debugiem zapisuję 1-zdaniową hipotezę na kartce"`). Read `references/REFERENCE.md` (Step 4 section) when an experiment stays vague.
4. **Deadline**: always propose a concrete deadline (default **7 days**; user may adjust to 14 or 30 days), because without a date the Step 0 loop never triggers.
5. Move every remaining idea into `parking_lot` in frontmatter - never silently drop extras.

**Done when**: 1-3 concrete experiments have triggers and deadlines, and all extras are queued for `parking_lot`.

### 5. Synteza, weryfikacja i zapis (Synthesize, verify, save)

1. Read `assets/note-template.md` and draft the note in Polish.
2. Verify every check before showing the draft:
   - [ ] Experience satisfies all 4 Step 1 gates.
   - [ ] Every Abstraction pattern cites Step 2 evidence (unsupported ideas labeled as hypotheses).
   - [ ] 1-3 concrete experiments with deadlines; every extra idea sits in `parking_lot`.
   - [ ] Valid YAML frontmatter (`date`, `domain`, optional `previous`, `experiments`, `parking_lot`, `tags`).
   - [ ] All headings and prose are in Polish (in-line English technical terms allowed).
3. If continuing a `previous` cycle, ask the user whether the tested experiment should be marked `tested` (with short result) or `abandoned`.
4. Show the full note plus the planned `_index.md` (and `previous` frontmatter) update in chat. Wait for explicit approval before writing any file.
5. Save the note to `<vault>/Osiąganie swoich celów/Kolbs/YYYY-MM-DD-<slug>.md`.

**Done when**: the user approved the preview and the cycle note is written to disk.

### 6. Aktualizacja indeksu (`_index.md`)

1. If `Kolbs/_index.md` does not exist, read `assets/index-template.md` and create it. Otherwise update the existing `_index.md`, preserving its section headings (`## Active experiments`, `## Closed experiments`, `## All cycles`).
2. Add the new cycle's open experiments and `All cycles` entry.
3. If `previous` was set, flip the tested experiment's status in the previous cycle note's frontmatter from `open` to `tested` or `abandoned` AND move its line to `## Closed experiments` in `_index.md`.

**Done when**: `_index.md` and (when applicable) the `previous` cycle's frontmatter match each other.

### 7. Podsumowanie w czacie (Final delivery)

Immediately after saving, print this punch list in chat (without it, the cycle dies in files):

```text
Zapisane: [[YYYY-MM-DD-slug]]

Twoje ruchy na najbliższy tydzień / dwa:

1. <eksperyment 1> - pierwszy konkretny krok: <co robisz jutro rano>
2. <eksperyment 2> - pierwszy krok: ...
3. <eksperyment 3> - pierwszy krok: ...

Sugerowany termin następnego cyklu Kolba: <data, domyślnie za 7 dni>
(wtedy sprawdzimy, które eksperymenty zadziałały)
```

**Done when**: the punch list is delivered in chat.

## Gotchas

- **Past notes before Step 3 introduce bias**: never open old Kolb notes during Steps 1-3; read only `_index.md` in Step 0 and optional `## TL;DR` sections after Step 3.
- **Same-domain priming contaminates Reflection**: when the user is stuck in Step 2, give examples only from unrelated mundane domains (cooking, sport, sleep); same-domain examples plant answers.
- **Stale `previous` frontmatter**: when closing an experiment from a prior cycle, update BOTH the previous cycle's YAML frontmatter AND `_index.md`, or future sessions will see conflicting statuses.
- **Missing Step 7 punch list**: ending right after writing the files leaves the user with no tomorrow-morning trigger; always print the Step 7 action list in chat.

## References

- Read `references/REFERENCE.md` when grilling shallow Reflection answers (Step 2), checking pattern quality (Step 3), or tightening vague experiments (Step 4).
- Read `references/EXAMPLES.md` when reframing a failing Step 1 Experience or showing good vs. bad answers.
- Read `assets/note-template.md` at Step 5 before drafting the cycle note.
- Read `assets/index-template.md` at Step 6 when creating `_index.md` for the first time.
