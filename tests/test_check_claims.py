"""Run with: python -m unittest discover tests"""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "plugins/honest-cv/skills/honest-cv/scripts/check_claims.py"
EX = ROOT / "examples"
JOB = EX / "applications/northpine"


def run(cv, *facts, posting=None):
    cmd = [sys.executable, str(SCRIPT), "--cv", str(cv)]
    for f in facts:
        cmd += ["--facts", str(f)]
    if posting:
        cmd += ["--posting", str(posting)]
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
    return r.returncode, r.stdout


class CheckClaims(unittest.TestCase):
    def check(self, cv, facts, name="cv.md"):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / name).write_text(cv, encoding="utf-8")
            (Path(d) / "facts.md").write_text(facts, encoding="utf-8")
            return run(Path(d) / name, Path(d) / "facts.md")

    def test_honest_example_passes(self):
        code, _ = run(JOB / "cv.md", EX / "base_cv.md", EX / "verified_skills.md")
        self.assertEqual(code, 0)

    def test_inventions_are_caught(self):
        code, out = run(JOB / "cv_with_inventions.md", EX / "base_cv.md", EX / "verified_skills.md", posting=JOB / "posting.md")
        self.assertEqual(code, 1)
        for claim in ("Kubernetes", "Senior", "95", "AWS"):
            self.assertIn(claim, out)
        self.assertRegex(out, r"number 1 .*from the posting")

    def test_not_true_section_ends_at_next_heading(self):
        code, out = self.check("## Skills\nGo, Rust", "## Confirmed NOT true\n- Rust: no\n\n## Verified\n- Go: work")
        self.assertEqual(code, 1)
        self.assertIn("Rust", out)
        self.assertNotIn("- Go", out)

    def test_similar_names_are_different(self):
        _, out = self.check("## Skills\nJava, C", "JavaScript and C++")
        self.assertIn("Java ", out)
        self.assertIn("C ", out)

    def test_turkish_letters_and_number_formats(self):
        code, _ = self.check("- İstanbul ofisinde 1.200 kullanıcı, %40 artış", "Istanbul, 1200 kullanıcı, 40% artış")
        self.assertEqual(code, 0)

    def test_latex_and_subdomain_links(self):
        tex = r"\documentclass{x}\begin{document}\section{Skills}\resumeItem{Python, SQL \\ } \href{https://testflight.apple.com/join/Ab1}{app}"
        code, out = self.check(tex, "Python SQL https://testflight.apple.com/join/Ab1 app", "cv.tex")
        self.assertEqual(code, 0, out)


if __name__ == "__main__":
    unittest.main()
