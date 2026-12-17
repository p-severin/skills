"""Regression cases for workflow ownership checks."""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import yaml

from check_scraping import check_scraping


class ScrapingChecks(unittest.TestCase):
    def check_file(self, role, content, filename="references/example.md"):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            file = root / "skills/scraping" / f"web-scraping-{role}" / filename
            file.parent.mkdir(parents=True)
            file.write_text(content)
            errors = []
            check_scraping(root, errors)
            return errors

    def test_only_ops_allows_automatic_selection(self):
        scraping = Path(__file__).resolve().parents[1] / "skills/scraping"
        automatic = []
        for skill in scraping.glob("*/SKILL.md"):
            meta = yaml.safe_load(skill.read_text().split("---", 2)[1])
            if not meta.get("disable-model-invocation"):
                automatic.append(skill.parent.name)
        self.assertEqual(automatic, ["web-scraping-ops"])

    def test_scrapy_code_belongs_in_build(self):
        for snippet in (
            "import scrapy",
            "from scrapy.http import Request",
            "yield scrapy.Request(url)",
        ):
            with self.subTest(snippet=snippet):
                text = f"```python\n{snippet}\n```"
                self.assertTrue(self.check_file("scout", text))
                self.assertEqual(self.check_file("build", text), [])

    def test_scout_allows_its_own_client_and_workflow_links(self):
        text = (
            "from scrapling import Fetcher\n[Build](../../web-scraping-build/SKILL.md)"
        )
        self.assertEqual(self.check_file("scout", text), [])

    def test_discovery_probe_stays_in_scout(self):
        text = "uv run ../web-scraping-references/scripts/probe_clients.py"
        self.assertEqual(self.check_file("scout", text), [])
        for role in ("build", "deploy", "ops"):
            with self.subTest(role=role):
                self.assertTrue(self.check_file(role, text))

    def test_library_has_no_workflow_requirements(self):
        self.assertEqual(self.check_file("references", "## Goal", "SKILL.md"), [])
        text = "## Goal\n../web-scraping-references/references/toolbox.md"
        self.assertTrue(self.check_file("deploy", text, "SKILL.md"))
