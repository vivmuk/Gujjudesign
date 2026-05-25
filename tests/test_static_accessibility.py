from pathlib import Path
import re
import unittest


ROOT = Path(__file__).resolve().parents[1]
INDEX_HTML = ROOT / "index.html"


class StaticAccessibilityTests(unittest.TestCase):
    def test_style_modal_is_labelled_by_visible_title(self):
        html = INDEX_HTML.read_text(encoding="utf-8")
        match = re.search(r'<dialog\b[^>]*\bid="styleModal"[^>]*>', html)

        self.assertIsNotNone(match, "style modal dialog is missing")
        dialog_tag = match.group(0)
        self.assertIn('aria-labelledby="modalTitle"', dialog_tag)
        self.assertNotIn('aria-label=', dialog_tag)


if __name__ == "__main__":
    unittest.main()
