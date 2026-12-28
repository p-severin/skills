"""Check that show_decision.py accepts its example and rejects unclear pages."""

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/productivity/step-by-step"
EXAMPLE = (SKILL / "assets/decision.html").read_text(encoding="utf-8")


class ShowDecisionTest(unittest.TestCase):
    def run_script(self, html: str) -> subprocess.CompletedProcess[str]:
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.source = Path(folder.name) / "example.html"
        self.source.write_text(html, encoding="utf-8")
        command = [sys.executable, str(SKILL / "scripts/show_decision.py")]
        # An empty PATH and CHROME_PATH keep Linux from starting a browser.
        env = {**os.environ, "PATH": "", "CHROME_PATH": ""}
        return subprocess.run(
            [*command, str(self.source)], capture_output=True, text=True, env=env
        )

    def assert_rejected(self, old: str, new: str, message: str) -> None:
        self.assertIn(old, EXAMPLE)
        result = self.run_script(EXAMPLE.replace(old, new, 1))
        self.assertEqual(result.returncode, 1)
        self.assertIn(message, result.stderr)

    def test_example_becomes_a_page(self) -> None:
        result = self.run_script(EXAMPLE)
        self.assertEqual(result.returncode, 0, result.stderr)
        page = self.source.with_suffix(".page.html").read_text(encoding="utf-8")
        self.assertIn('<symbol id="pin"', page)
        self.assertIn(".options", page)

    def test_missing_part(self) -> None:
        self.assert_rejected('class="loss"', 'class="other"', "option 1 has no loss")
        self.assert_rejected("<h1>", "<h4>", "<h1> must appear once")

    def test_recommended_option_comes_first(self) -> None:
        self.assert_rejected("option recommended", "option", "only the first option")

    def test_caption(self) -> None:
        caption = "</div><p>The numbers are estimates.</p></section></main>"
        page = EXAMPLE.replace("</div>\n</section>\n</main>", caption)
        self.assertNotEqual(page, EXAMPLE)
        result = self.run_script(page)
        self.assertIn("delete the caption: \"The numbers", result.stderr)

    def test_wall_of_text(self) -> None:
        sentence = "Every parish is on the map right away."
        self.assert_rejected(sentence, "word " * 15, "15 words, at most 14")
        self.assert_rejected("<h2>What", "<h2>" + "word " * 15, "at most 14")


if __name__ == "__main__":
    unittest.main()
