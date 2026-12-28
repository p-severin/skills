"""Check the rules and the concept map layout of draw-diagram."""

import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / "skills/learning/draw-diagram/scripts"))

import canvas  # noqa: E402
import chrome  # noqa: E402
import concept_map  # noqa: E402
import draw_diagram  # noqa: E402
import road  # noqa: E402
import scene  # noqa: E402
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

    def test_reports_an_empty_diagram(self) -> None:
        for kind in source.KINDS:
            self.assert_error(read(kind), "the diagram is empty")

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


    def test_main_road_must_not_branch(self) -> None:
        self.assert_error(read("steps", 'A["a"] ==>|yes| B["b"]', 'A ==>|no| C["c"]'), "one road")
        self.assertEqual(read("steps", 'A["a"] ==>|yes| B["b"]', 'A -->|no| C["c"]').errors, [])

    def test_most_map_arrows_must_stay_thin(self) -> None:
        self.assert_error(read("map", 'A["Memory"] ==>|needs| B["Sleep"]'), "none stands out")

    def test_reports_an_empty_area(self) -> None:
        lines = ['A["Memory"] -->|needs| B["Sleep"]', 'subgraph K["Night"]', "B", "end"]
        self.assert_error(read("map", *lines), "no box is defined inside")

    def test_two_arrows_between_the_same_boxes_must_merge(self) -> None:
        self.assert_error(read("steps", 'A["a"] -->|x| B["b"]', "A -->|y| B"), "Merge them")


class ConceptMap(unittest.TestCase):
    def draw(self, *lines: str) -> str:
        diagram = read("map", *lines)
        self.assertEqual(diagram.errors, [])
        return concept_map.draw(diagram, "x", 1200)

    def test_keeps_eleven_concepts_apart(self) -> None:
        lines = [f'R["Center"] -->|affects| N{i}["Concept {i}"]' for i in range(11)]
        self.assertIn("Concept 10", self.draw(*lines))

    def test_draws_an_arrow_between_the_only_two_branches(self) -> None:
        lines = ['M["Memory"] -->|fades through| F["Forgetting"]', 'M -->|grows through| R["Recall"]']
        self.assertIn("slows down", self.draw(*lines, "R -->|slows down| F"))

    def test_places_areas_and_the_main_road_within_the_width(self) -> None:
        picture = self.draw(
            'N["Learning"]',
            'subgraph Z["Understand"]',
            'N ==>|builds| W["Connections"]',
            'W -->|are guessed in| O["Preview of material"]',
            'W -->|fill| T["Notes"]',
            "end",
            'subgraph S["Check"]',
            'N ==>|is fixed through| P["Recall"]',
            'P ==>|reveals| L["Gaps"]',
            'P -->|schedules| R["Review"]',
            'P -->|for details uses| F["Flashcards"]',
            "end",
            'subgraph U["Use"]',
            'N -->|prepares for| C["Goal"]',
            "end",
            "C -->|defines| P",
            "L ==>|point to weak| W",
        )
        width = re.search(r'width="(\d+)"', picture)
        self.assertLessEqual(int(width[1]) if width else 9999, 1200)
        for title in ("Understand", "Check", "Use"):
            self.assertIn(title, picture)

    def test_explains_an_unreachable_concept(self) -> None:
        diagram = read("map", 'A["Center"]', 'B["Lost"] -->|affects| A')
        with self.assertRaisesRegex(concept_map.LayoutError, "Point arrows away"):
            concept_map.draw(diagram, "x", 1200)


class Pictures(unittest.TestCase):
    GUIDE = (ROOT / "skills/learning/draw-diagram/references/pictures.md").read_text(encoding="utf-8")

    def draw(self, body: str, title: str = "How does it work?") -> str:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp, "picture.py")
            path.write_text(f"# kind: picture\n# title: {title}\n{body}", encoding="utf-8")
            diagram = source.read(path)
            self.assertEqual(diagram.errors, [])
            return draw_diagram.draw(diagram)

    def assert_problem(self, body: str, text: str) -> None:
        with self.assertRaisesRegex(canvas.PictureError, text):
            self.draw(body)

    def test_draws_every_example_from_the_guide(self) -> None:
        examples = re.findall(r"```python\n(.+?)```", self.GUIDE, re.S)
        self.assertEqual(len(examples), 3)
        for example in examples:
            svg = self.draw(example)
            self.assertLessEqual(draw_diagram.size(svg)[0], draw_diagram.MAX_WIDTH)

    def test_guide_names_every_object(self) -> None:
        inner = {"align", "check", "svg"}
        objects = {name for name in vars(scene.Scene) | vars(canvas.Canvas) if not name.startswith("_")} - inner
        self.assertEqual(objects - set(re.findall(r"s\.(\w+)\(", self.GUIDE)), set())

    def test_every_object_draws(self) -> None:
        for name in ("cube", "cylinder", "sheet", "screen", "phone", "server", "person", "cloud", "house", "parcel", "lock", "key"):
            for tone in canvas.TONES:
                self.assertIn("thing", self.draw(f's.{name}(0, 0, "{tone}", label="thing")'))

    def test_reports_text_that_is_hard_to_read(self) -> None:
        self.assert_problem('s.house(0, 0)\ns.text(0, -70, "Home")', "hard to read")
        self.assert_problem('s.text(0, 0, "one")\ns.text(4, 4, "two")', "overlap")
        self.assert_problem('s.text(0, 0, "one")\ns.line([(-50, 0), (50, 0)])', "crosses")
        self.assert_problem('s.text(0, 0, "one")\ns.rect(0, 0, 80, 40, "gray")', "covers")
        self.assert_problem('s.block(0, 0, 40, 40, "blue", "library")', "does not fit")

    def test_reports_a_sheet_that_covers_a_text(self) -> None:
        self.assert_problem('s.text(0, 0, "address")\ns.sheet(56, 0, "yellow")', "covers 'address'")
        self.assert_problem('s.text(0, 0, "address")\ns.rect(0, 7, 200, 5, "gray")', "covers 'address'")
        self.draw('s.text(0, 0, "address")\ns.sheet(80, 0, "yellow")')

    def test_reports_too_many_words(self) -> None:
        self.assert_problem('for i in range(31):\n    s.text(0, i * 30, "two words")', "62 words")
        self.assert_problem('s.text(0, 0, "a label that is far too long")', "longer than 6")

    def test_an_address_is_one_word(self) -> None:
        self.draw('for i in range(16):\n    s.text(0, i * 30, "ask 203.0.113.7 shop.example")')
        self.assert_problem('for i in range(31):\n    s.text(0, i * 30, "shop.example 203.0.113.7")', "62 words")

    def heights(self, body: str) -> dict[str, str]:
        rows = re.findall(r'<tspan x="[^"]+" y="([^"]+)">([^<]+)</tspan>', self.draw(body))
        return {text: y for y, text in rows}

    def test_names_in_one_row_stand_on_one_line(self) -> None:
        heights = self.heights('s.server(0, 0, label="shop")\ns.screen(200, 0, label="you")\ns.sheet(400, 0, label="order")')
        self.assertEqual(len(set(heights.values())), 1, heights)

    def test_names_in_different_rows_stay_apart(self) -> None:
        heights = self.heights('s.server(0, 0, label="shop")\ns.server(200, 40, label="bank")')
        self.assertEqual(len(set(heights.values())), 2, heights)

    def test_reports_an_object_that_covers_a_moved_name(self) -> None:
        self.assert_problem('s.sheet(0, 0, label="order")\ns.rect(0, 74, 60, 14, "gray")\ns.screen(200, 0, label="you")', "covers 'order'")

    def test_scene_title_starts_at_x(self) -> None:
        self.assertRegex(self.draw('s.title(40, 0, "You order")'), r'text-anchor="start"><tspan x="40.0"')

    def test_text_may_lie_on_an_object_above_a_line(self) -> None:
        self.draw('s.line([(-90, 0), (90, 0)])\ns.rect(0, 0, 80, 40, "gray")\ns.text(0, 0, "one")')

    def test_reports_the_line_of_a_mistake(self) -> None:
        self.assert_problem('s.cube(0, 0, "pink")', "line 3: unknown color 'pink'")

    def test_moving_dots_stand_still_without_motion(self) -> None:
        svg = self.draw("s.arrow([(0, 0), (300, 0)], moving=True)")
        self.assertIn("prefers-reduced-motion:no-preference", svg)
        self.assertIn("offset-distance:50%", svg)


class Browser(unittest.TestCase):
    def run_as_root(self, stderr: str, code: int) -> tuple[list[str], str]:
        done = subprocess.CompletedProcess([], code, stdout="", stderr=stderr)
        with (
            mock.patch.object(chrome, "_find", return_value="chrome"),
            mock.patch.object(chrome.os, "geteuid", return_value=0, create=True),
            mock.patch.object(chrome.subprocess, "run", return_value=done) as run,
        ):
            try:
                chrome._run("page.html")
                message = ""
            except chrome.SetupError as error:
                message = str(error)
        return run.call_args.args[0], message

    def test_keeps_the_protection_of_chrome_for_root(self) -> None:
        command, _ = self.run_as_root("", 0)
        self.assertEqual([part for part in command if "sandbox" in part], [])

    def test_tells_root_to_use_a_normal_account(self) -> None:
        refusal = "Running as root without --no-sandbox is not supported."
        _, message = self.run_as_root(refusal, 1)
        self.assertIn("normal user", message)
        self.assertNotIn("sandbox", message)


class Library(unittest.TestCase):
    RULE = '"elk.nodeSize.constraints":"[MINIMUM_SIZE]","elk.nodeSize.minimum":`(${w}, 0)`'

    def test_removes_the_title_rule_and_nothing_else(self) -> None:
        library = "a={...w>0?{%s}:{}}"
        self.assertEqual(
            chrome.without_title_minimum(library % self.RULE), library % ""
        )

    def test_reports_a_library_without_the_rule(self) -> None:
        with self.assertRaises(chrome.SetupError):
            chrome.without_title_minimum("a={}")


class LabelRows(unittest.TestCase):
    def test_long_arrow_label_keeps_its_words_in_short_rows(self) -> None:
        label = "tests or CI failed, or the review found a blocking problem"
        drawn = chrome.fit_rows(f'A["a"] -->|{label}| B["b"]', flowchart=True)
        rows = drawn.split("|")[1].split("<br/>")
        self.assertEqual(" ".join(rows), label)
        self.assertLessEqual(max(map(len, rows)), 15)

    def test_message_may_be_as_long_as_its_arrow(self) -> None:
        people = (
            "participant A as Page\nparticipant B as Proxy\nparticipant C as Cloud\n"
        )
        text = "Asks for the keys to check the login"
        near = chrome.fit_rows(f"{people}A->>B: {text}", flowchart=False)
        far = chrome.fit_rows(f"{people}A->>C: {text}", flowchart=False)
        self.assertGreater(near.count("<br/>"), far.count("<br/>"))

    def test_long_participant_name_keeps_its_words_in_short_rows(self) -> None:
        name = "Weather program (weather-logging)"
        drawn = chrome.fit_rows(f"participant W as {name}", flowchart=False)
        rows = drawn.split(" as ")[1].split("<br/>")
        self.assertGreater(len(rows), 1)
        self.assertEqual("".join(rows).replace(" ", ""), "Weatherprogram#40;weather-logging#41;")


    def test_signs_that_mermaid_reads_as_syntax_become_codes(self) -> None:
        text = "participant A as Page\nopt ticket #158\nA->>A: Save; commit\nend"
        drawn = chrome.fit_rows(text, flowchart=False)
        self.assertIn("opt ticket #35;158", drawn)
        self.assertIn("Save#59; commit", drawn)
        arrow = chrome.fit_rows('A["a"] -->|main(args)| B["b"]', flowchart=True)
        self.assertIn("|main#40;args#41;|", arrow)


class Road(unittest.TestCase):
    STEPS = (
        'A["Order"] ==> B["Is it in stock?"]',
        'B ==>|yes| C["Shop packs it"]',
        'C ==> D["Courier delivers it"]',
        'B -->|no| E["You choose another"]',
        "E -->|new order| A",
        "class B ask",
    )

    def test_draws_exits_beside_a_road_in_both_directions(self) -> None:
        for down in (True, False):
            diagram = read("steps", *self.STEPS)
            self.assertEqual(diagram.errors, [])
            diagram.down = down
            picture = road.draw(diagram, "x", 1200) or ""
            for text in ("Order", "new order", "another"):
                self.assertIn(text, picture)

    def test_leaves_a_drawing_that_is_too_wide_to_mermaid(self) -> None:
        self.assertIsNone(road.draw(read("steps", *self.STEPS), "x", 200))


if __name__ == "__main__":
    unittest.main()
