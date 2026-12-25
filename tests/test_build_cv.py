"""Run with: python -m unittest discover tests"""
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest import mock
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "plugins/honest-cv/skills/honest-cv/scripts"))
import build_cv  # noqa: E402

CV = """# Şule Öğün
İzmir · a_b@example.com · https://example.com/a?x=1&y=2

## Beceriler
C#, 100% & {x}
### Geliştirici, Örnek | 2024
- **Kalın** ve [site](https://example.com/q#a)
"""


class BuildCv(unittest.TestCase):
    def setUp(self):
        self.blocks = build_cv.parse(CV)

    def test_parse(self):
        self.assertEqual([b[0] for b in self.blocks], ["name", "contact", "section", "para", "entry", "bullet"])
        self.assertEqual(self.blocks[4][1:], ("Geliştirici, Örnek", "2024"))

    def test_docx_is_valid_xml_with_every_link(self):
        files = build_cv.to_docx(self.blocks, "CV", "tr")
        for xml in files.values():
            ElementTree.fromstring(xml.encode("utf-8"))
        self.assertEqual(files["word/_rels/document.xml.rels"].count("/hyperlink"), 3)
        self.assertIn("Şule Öğün", files["word/document.xml"])

    def test_tex_escapes_special_characters(self):
        tex = build_cv.to_tex(self.blocks)
        self.assertIn(r"C\#, 100\% \& \{x\}", tex)
        self.assertIn(r"\cventry{Geliştirici, Örnek}{2024}", tex)
        self.assertNotIn("%%BODY%%", tex)

    def test_html_escapes(self):
        self.assertIn("100% &amp; {x}", build_cv.to_html(self.blocks, "CV", "tr"))

    def test_without_a_browser(self):
        """No PDF, a clear message, and Word still works."""
        with tempfile.TemporaryDirectory() as d, mock.patch.object(build_cv, "find_browser", return_value=None), \
                mock.patch.object(sys, "stdout", mock.Mock()):
            cv = Path(d) / "cv.md"
            cv.write_text(CV, encoding="utf-8")
            with mock.patch.object(sys, "argv", ["build_cv.py", str(cv), "--to", "pdf"]), self.assertRaises(SystemExit) as e:
                build_cv.main()
            self.assertIn("Overleaf", str(e.exception))
            with mock.patch.object(sys, "argv", ["build_cv.py", str(cv), "--to", "docx"]):
                build_cv.main()
            self.assertIsNone(zipfile.ZipFile(Path(d) / "cv.docx").testzip())


if __name__ == "__main__":
    unittest.main()
