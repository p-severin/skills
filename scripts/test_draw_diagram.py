"""Check the rules and the concept map layout of draw-diagram."""

import re
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / "skills/learning/draw-diagram/scripts"))

import concept_map  # noqa: E402
import source  # noqa: E402


def read(kind: str, *lines: str, title: str = "What happens?") -> source.Diagram:
    header = "sequenceDiagram" if kind == "messages" else "flowchart TD"
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp, "diagram.mmd")
        path.write_text("\n".join([f"%% kind: {kind}", f"%% title: {title}", header, *lines]), encoding="utf-8")
        return source.read(path)


class SourceRules(unittest.TestCase):
    def assert_error(self, diagram: source.Diagram, text: str) -> None:
        self.assertTrue(any(text in error for error in diagram.errors), diagram.errors)

    def test_accepts_every_example_from_the_skill(self) -> None:
        text = (ROOT / "skills/learning/draw-diagram/SKILL.md").read_text(encoding="utf-8")
        examples = [block for block in text.split("```text\n") if block.startswith("%% kind")]
        self.assertEqual(len(examples), 3)
        with tempfile.TemporaryDirectory() as tmp:
            for example in examples:
                path = Path(tmp, "example.mmd")
                path.write_text(example.split("```")[0], encoding="utf-8")
                self.assertEqual(source.read(path).errors, [])

    def test_title_must_be_a_question(self) -> None:
        self.assert_error(read("steps", 'A["a"] --> B["b"]', title="Architecture"), "ending with '?'")

    def test_limits_boxes_to_twelve(self) -> None:
        boxes = [f'N{i}["n{i}"] --> N{i + 1}["n{i + 1}"]' for i in range(12)]
        self.assertEqual(read("steps", *boxes[:11]).errors, [])
        self.assert_error(read("steps", *boxes), "13 boxes")

    def test_branch_needs_labels(self) -> None:
        self.assert_error(read("steps", 'A["a"] --> B["b"]', 'A -->|no| C["c"]'), "leaves a branch")

    def test_bare_number_is_not_a_condition(self) -> None:
        self.assert_error(read("steps", 'A["a"] -->|0 lub 1| B["b"]'), "full question")
        self.assertEqual(read("steps", 'A["a"] -->|after 30 seconds| B["b"]').errors, [])

    def test_repeated_arrows_need_a_frame(self) -> None:
        lines = ['A["a"] --> B["b"] --> C["c"]', *(f"{n} -->|error| D" for n in "ABC"), 'D["d"] --> E["e"]']
        self.assert_error(read("steps", *lines), "one subgraph")

    def test_reports_unknown_syntax_with_its_line(self) -> None:
        self.assert_error(read("steps", 'A{"Why?"} --> B["b"]'), "line 4")

    def test_map_needs_short_names_and_verbs(self) -> None:
        diagram = read("map", 'A["Memory"] --> B["a long description of it"]')
        self.assert_error(diagram, "longer than 3 words")
        self.assert_error(diagram, "needs a verb")


class ConceptMap(unittest.TestCase):
    def test_keeps_eleven_concepts_apart(self) -> None:
        names = {"R": "Center"} | {f"N{i}": f"Concept {i}" for i in range(11)}
        links = [("R", "affects", f"N{i}") for i in range(11)]
        self.assertIn("Concept 10", concept_map.draw(names, links, "x", 1200))

    def test_draws_an_arrow_between_the_only_two_branches(self) -> None:
        names = {"M": "Memory", "F": "Forgetting", "R": "Recall"}
        links = [("M", "fades through", "F"), ("M", "grows through", "R"), ("R", "slows down", "F")]
        self.assertIn("slows down", concept_map.draw(names, links, "x", 1200))

    def test_searches_for_an_arrangement_within_the_width(self) -> None:
        names = {"N": "Learning", "C": "Goal", "W": "Connections", "P": "Recall", "O": "Preview of material"}
        names |= {"T": "Notes", "L": "Gaps", "R": "Review", "F": "Flashcards"}
        links = [("N", "prepares for", "C"), ("N", "builds", "W"), ("N", "is fixed through", "P"), ("C", "defines", "P")]
        links += [("W", "are guessed in", "O"), ("W", "fill", "T"), ("P", "reveals", "L"), ("P", "schedules", "R")]
        links += [("P", "for details uses", "F"), ("L", "point to weak", "W")]
        width = re.search(r'width="(\d+)"', concept_map.draw(names, links, "x", 1200))
        self.assertLessEqual(int(width[1]) if width else 9999, 1200)

    def test_explains_an_unreachable_concept(self) -> None:
        with self.assertRaisesRegex(concept_map.LayoutError, "Point arrows away"):
            concept_map.draw({"A": "Center", "B": "Lost"}, [("B", "affects", "A")], "x", 1200)


if __name__ == "__main__":
    unittest.main()
