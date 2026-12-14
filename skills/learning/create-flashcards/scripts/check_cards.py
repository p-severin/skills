#!/usr/bin/env python3
"""Check flashcard form before a sample or export is shown.

Usage: check_cards.py cards.json
       check_cards.py --self-test

Input schema: {"topic": str, "cards": [{"question", "answer", "explanation"?}]}
Exit 0 when every card passes; otherwise print one line per problem, exit 1.
"""

import json
import re
import sys

MAX_FRONT_WORDS = 25
MAX_FRONT_SENTENCES = 2
MAX_BACK_WORDS = 20

# shortcut: PL/EN word lists only; extend when cards use another language.
YES_NO_OPENERS = {
    # "do" omitted: it collides with Polish "Do czego...?".
    "czy", "is", "are", "does", "did", "can", "could", "will",
    "would", "should", "has", "have", "was", "were",
}
BINARY_ANSWERS = {
    "tak", "nie", "yes", "no", "true", "false", "prawda", "fałsz",
    "więcej", "mniej", "bardziej", "wzrośnie", "spadnie", "rośnie",
    "maleje", "wzrosła", "wzrósł", "spadła", "spadł", "zwiększy",
    "zmniejszy", "more", "less", "higher", "lower", "increases",
    "decreases", "rises", "falls",
}
FORCED_CHOICE = re.compile(r"\b\w+,? (czy|or) \w+\?\s*$", re.IGNORECASE)


def strip_code(text):
    return re.sub(r"`[^`]*`", "CODE", text)


def words(text):
    return re.findall(r"\w+", strip_code(text))


def sentences(text):
    return len(re.findall(r"[.!?…](\s|$)", strip_code(text).strip()))


def check(data):
    cards = data.get("cards") if isinstance(data, dict) else None
    if not isinstance(cards, list) or not cards:
        return ["file: 'cards' must be a nonempty list"]
    problems, seen = [], set()
    for n, card in enumerate(cards, 1):
        q = str(card.get("question", "")).strip()
        a = str(card.get("answer", "")).strip()
        where = f"card {n}"
        if not q or not a:
            problems.append(f"{where}: question and answer must be nonempty")
            continue
        if q in seen:
            problems.append(f"{where}: duplicate question (Anki note identity)")
        seen.add(q)
        if q.count("?") != 1:
            problems.append(f"{where}: front needs exactly one question, has {q.count('?')} '?'")
        if len(words(q)) > MAX_FRONT_WORDS:
            problems.append(f"{where}: front has {len(words(q))} words, max {MAX_FRONT_WORDS}")
        if sentences(q) > MAX_FRONT_SENTENCES:
            problems.append(f"{where}: front has {sentences(q)} sentences, max {MAX_FRONT_SENTENCES}")
        if len(words(a)) > MAX_BACK_WORDS:
            problems.append(f"{where}: back has {len(words(a))} words, max {MAX_BACK_WORDS}; move the rest to explanation")
        last = re.split(r"(?<=[.!?])\s+", q)[-1]
        first_q = (words(last) or [""])[0].lower()
        first_a = (words(a) or [""])[0].lower()
        if first_q in YES_NO_OPENERS:
            problems.append(f"{where}: yes/no question; ask what, why, or how instead")
        if FORCED_CHOICE.search(q):
            problems.append(f"{where}: either/or question; ask for the effect or mechanism instead")
        if first_a in BINARY_ANSWERS:
            problems.append(f"{where}: binary answer '{first_a}'; make the mechanism the answer")
    return problems


def self_test():
    good = {"cards": [
        {"question": "Co to jest inflacja?", "answer": "Wzrost ogólnego poziomu cen."},
        {"question": "Do czego służy indeks w bazie danych?",
         "answer": "Przyspiesza wyszukiwanie wierszy."},
        {"question": "Co wyzwala bąbelki po otwarciu butelki z `CO2`?",
         "answer": "Spadek ciśnienia uwalnia rozpuszczony gaz."},
    ]}
    assert check(good) == [], check(good)
    bad = {"cards": [
        {"question": "Czy deps daje modelowi dostęp do bazy?", "answer": "Nie."},
        {"question": "Co rośnie: amplituda czy częstotliwość?", "answer": "Amplituda."},
        {"question": "Co to jest X i kiedy go użyć?  A Y?", "answer": "Coś."},
    ]}
    found = "\n".join(check(bad))
    for needle in ("yes/no", "binary answer 'nie'", "either/or", "exactly one question"):
        assert needle in found, (needle, found)
    assert check({"cards": []}) == ["file: 'cards' must be a nonempty list"]
    print("self-test ok")


def main():
    if sys.argv[1:] == ["--self-test"]:
        return self_test()
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    try:
        with open(sys.argv[1], encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, json.JSONDecodeError) as e:
        sys.exit(f"file: cannot read cards JSON: {e}")
    problems = check(data)
    for p in problems:
        print(p)
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
