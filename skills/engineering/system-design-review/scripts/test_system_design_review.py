# /// script
# requires-python = ">=3.11"
# dependencies = [
#     "networkx==3.4.2",
#     "radon==6.0.1",
# ]
# ///
"""Self-test for the analyzer and the review validator.

Usage:
    uv run --script test_system_design_review.py
"""

import copy
import json
import re
import subprocess
import tempfile
import unittest
from pathlib import Path

from analyze import analyze
from validate_review import validate

HERE = Path(__file__).resolve().parent
EXAMPLE = re.search(
    r"```json\n(.*?)```",
    (HERE.parent / "references/evidence.md").read_text(encoding="utf-8"),
    re.DOTALL,
)


def write(root: Path, files: dict[str, str]) -> None:
    for name, body in files.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(body, encoding="utf-8")


def commit(root: Path, message: str) -> None:
    for args in (("add", "-A"), ("commit", "-qm", message)):
        subprocess.run(
            [
                "git",
                "-c",
                "user.name=t",
                "-c",
                "user.email=t@t",
                "-C",
                str(root),
                *args,
            ],
            check=True,
        )


class AnalyzerTest(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.repo = Path(self.tmp.name) / "repo"
        self.skills = Path(self.tmp.name) / "skills"
        write(self.skills, {"severin-principle-x/SKILL.md": "x"})
        write(
            self.repo,
            {
                "src/app/__init__.py": "",
                "src/app/orders.py": "from .payments import charge\nimport app.util.text\n",
                "src/app/payments.py": "from app import orders\n\ndef charge(x):\n    return x\n",
                "src/app/util/__init__.py": "",
                "src/app/util/text.py": "import os\n",
            },
        )
        subprocess.run(["git", "init", "-q", str(self.repo)], check=True)
        commit(self.repo, "one")
        write(
            self.repo,
            {
                "src/app/orders.py": "from .payments import charge\n\nx = 1\n",
                "src/app/payments.py": "from app import orders\n# 2\n",
            },
        )
        commit(self.repo, "two")

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_graph_history_and_principles(self) -> None:
        report = analyze(self.repo, ["src"], [self.skills], 10)
        self.assertTrue(report["complete"], report["errors"])
        self.assertEqual(report["principles"], ["severin-principle-x"])
        self.assertEqual(
            report["graph"]["cyclic_components"], [["app.orders", "app.payments"]]
        )
        targets = {
            edge["target"] for edge in report["modules"]["app.orders"]["imports"]
        }
        self.assertEqual(targets, {"app.payments"})
        self.assertEqual(report["history"]["commits"], 2)
        pair = report["history"]["cochange"][0]
        self.assertEqual(pair["files"], ["src/app/orders.py", "src/app/payments.py"])
        self.assertEqual(pair["commits"], 2)

    def test_syntax_error_is_reported_not_hidden(self) -> None:
        write(self.repo, {"src/app/broken.py": "def (:\n"})
        report = analyze(self.repo, ["src"], [self.skills], 10)
        self.assertFalse(report["complete"])
        self.assertTrue(any("broken.py" in error for error in report["errors"]))


class ValidatorTest(unittest.TestCase):
    def setUp(self) -> None:
        assert EXAMPLE, "references/evidence.md lost its JSON example"
        self.review = json.loads(EXAMPLE.group(1))
        self.evidence = {
            "schema_version": 1,
            "revision": self.review["revision"],
            "principles": ["severin-principle-boundaries"],
            "errors": [],
        }

    def errors(self, review: dict) -> list[str]:
        return validate(self.evidence, review)

    def test_documented_example_is_valid(self) -> None:
        self.assertEqual(self.errors(self.review), [])

    def test_rejects_incomplete_reviews(self) -> None:
        cases = {
            "coverage.severin-principle-boundaries: missing": lambda r: r[
                "coverage"
            ].clear(),
            "no migration step": lambda r: r["migration"].clear(),
            "critique": lambda r: r["decisions"][0].pop("critique"),
            "plain.example": lambda r: r["decisions"][0]["plain"].pop("example"),
            "plain: expected an object": lambda r: r["decisions"][0].pop("plain"),
            "unavailable check": lambda r: r["limitations"].clear(),
            "revision": lambda r: r.update(revision="other"),
            "dependency cycle": lambda r: r["migration"][0].update(after=["M1"]),
        }
        for expected, mutate in cases.items():
            review = copy.deepcopy(self.review)
            mutate(review)
            with self.subTest(expected):
                self.assertTrue(any(expected in e for e in self.errors(review)))

    def test_keep_only_review_needs_no_migration(self) -> None:
        review = copy.deepcopy(self.review)
        review["decisions"][0]["kind"] = "keep"
        del review["decisions"][0]["plain"]
        review["migration"] = []
        self.assertEqual(self.errors(review), [])


if __name__ == "__main__":
    unittest.main()
