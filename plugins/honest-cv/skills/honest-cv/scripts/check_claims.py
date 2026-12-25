"""Find claims in a tailored CV that aren't backed by the person's own files.

Usage:
  python check_claims.py --cv tailored.md --facts base_cv.md --facts verified_skills.md [--posting posting.md]

Looks at the numbers, names (tools, companies, titles), skills and links in the CV and
reports each one that appears in none of the --facts files. With --posting it marks the ones
that appear in the job posting, the usual sign of a claim copied from it. Anything under a
heading containing "NOT true" in a facts file is forbidden, not a fact.

Exit code: 0 nothing to confirm, 1 something to confirm, 2 a file couldn't be read.
Reads .md .txt .tex .html .docx, and .pdf if pdftotext is installed. Standard library only.

It compares words, not meaning: it can't catch an exaggerated verb, or a real tool
listed under the wrong job.
"""

import argparse
import html
import re
import shutil
import subprocess
import sys
import unicodedata
import zipfile
from pathlib import Path

LINK = re.compile(r"(?:https?://|mailto:|www\.)[^\s)>\]|]+|[\w.+-]+@[\w-]+\.[\w.-]+\w|\b(?:[\w-]+\.)+(?:com|org|net|io|dev|app|me|ai|co)\b(?:/[^\s)>\]|]*)?")
NUMBER = re.compile(r"\d+(?:[.,:]\d+)*")
NUMBER_SHOWN = re.compile(NUMBER.pattern + r"(?:%|\s+[^\W\d_]+)?")  # with its unit, for a readable report
WORD = re.compile(r"[^\W\d_][\w+#]*(?:[.&/-][\w+#]+)*")
SKILL_HEADING = re.compile(r"skill|technolog|tools|yetenek|beceri|teknoloji|yetkinlik", re.I)
TEX_LETTERS = {r"{\i}": "ı", r"\i{}": "ı", r"\.{I}": "İ", r"\u{g}": "ğ", r"\u{G}": "Ğ", r"\c{c}": "ç", r"\c{C}": "Ç",
               r"\c{s}": "ş", r"\c{S}": "Ş", r'\"{o}': "ö", r'\"{O}': "Ö", r'\"{u}': "ü", r'\"{U}': "Ü"}


def untex(text):
    text = text.split(r"\begin{document}", 1)[-1]
    text = re.sub(r"(?<!\\)%.*", "", text)
    for macro, letter in TEX_LETTERS.items():
        text = text.replace(macro, letter)
    text = re.sub(r"\\(?:vspace|hspace|begin|end|setlength|addtolength)\*?\{[^}]*\}(?:\{[^}]*\})?", " ", text)
    text = re.sub(r"\\(?:cv)?section\*?\{([^}]*)\}", r"\n## \1\n", text)
    text = re.sub(r"\\cventry\b", "\n### ", text)
    text = re.sub(r"\\(?:resumeItem|item)\b", "\n- ", text)
    text = re.sub(r"\\href\{([^}]*)\}", r" \1 ", text)
    text = re.sub(r"\\([%&$#_])", r"\1", text)
    text = re.sub(r"\\[a-zA-Z]+\*?(?:\[[^\]]*\])?|\\\\", " ", text)
    return re.sub(r"[{}$\\]", " ", text)


def load(path):
    path, kind = Path(path), Path(path).suffix.lower()
    if kind == ".pdf":
        if not shutil.which("pdftotext"):
            sys.exit(f"Can't read {path.name}: pdftotext isn't installed. Save the CV text as .md and use that.")
        run = subprocess.run(["pdftotext", "-layout", "-enc", "UTF-8", str(path), "-"], capture_output=True)
        text = run.stdout.decode("utf-8", "replace")
    elif kind == ".docx":
        with zipfile.ZipFile(path) as z:
            xml = z.read("word/document.xml").decode("utf-8")
        lines = []
        for para in re.findall(r"<w:p[ >].*?</w:p>", xml, re.S):
            mark = next((m for tag, m in (("Title", "# "), ("Heading1", "## "), ("Heading2", "### "), ("ListBullet", "- "))
                         if f'<w:pStyle w:val="{tag}"/>' in para), "- " if "<w:numPr>" in para else "")
            lines.append(mark + html.unescape(re.sub(r"<[^>]+>", "", re.sub(r"<w:(?:tab|br)/>", " | ", para))))
        text = "\n".join(lines)
    else:
        text = path.read_text(encoding="utf-8-sig", errors="replace")
        if kind == ".tex":
            text = untex(text)
        elif kind in (".html", ".htm"):
            text = re.sub(r"<(style|script).*?</\1>", "", text, flags=re.S | re.I)
            text = html.unescape(re.sub(r"<[^>]+>", " ", text))
    if not text.strip():
        raise OSError(f"no text found in {path.name}")
    return re.sub(r"<!--.*?-->", "", text, flags=re.S).replace("\u2019", "'")


def norm(text):
    """Lowercase without accents, so İstanbul = Istanbul = istanbul."""
    text = unicodedata.normalize("NFKD", text.replace("ı", "i").replace("İ", "I"))
    return "".join(c for c in text if not unicodedata.combining(c)).lower()


def norm_number(n):
    return re.sub(r"[.,](?=\d{3}(?!\d))", "", n).replace(",", ".")


def norm_link(link):
    return re.sub(r"^(?:https?://|mailto:)?(?:www\.)?", "", norm(link)).rstrip("/.,;")


def split_facts(text):
    """Separate what is true from what the person said is NOT true."""
    true, false, off_level = [], [], 0
    for line in text.splitlines():
        head = re.match(r"(#+)\s+(.*)", line)
        if head:
            if re.search(r"\bnot true\b", head[2], re.I):
                off_level = len(head[1])
            elif off_level and len(head[1]) <= off_level:
                off_level = 0
        if not off_level:
            true.append(line)
        elif re.match(r"\s*[-*]\s", line):
            false.append(re.split(r":|\s\(|\s-\s", re.sub(r"^\s*[-*]\s+|\*\*", "", line))[0].strip())
    return "\n".join(true), [f for f in false if f]


class Facts:
    def __init__(self, text):
        self.text = " " + re.sub(r"[^\w+#.]+", " ", norm(text)) + " "
        self.numbers = {norm_number(n) for n in NUMBER.findall(LINK.sub(" ", text))}
        self.links = {norm_link(m) for m in LINK.findall(text)}

    def has(self, phrase):
        words = re.sub(r"[^\w+#.]+", " ", norm(phrase)).strip(" .")
        return not words or re.search(r"(?<![\w+#])" + re.escape(words) + r"(?![\w+#])", self.text) is not None


def claims(text):
    """Yield (kind, claim, line number). Kinds: number, link, skill, name, opener."""
    in_skills = False
    for no, raw in enumerate(text.splitlines(), 1):
        line = raw.strip().replace("**", "").replace("`", "")
        if not line:
            continue
        for m in LINK.findall(line):
            yield "link", m, no
        line = LINK.sub(" | ", re.sub(r"\]\([^)]*\)", "]", line))
        if re.match(r"##\s", line):
            in_skills = bool(SKILL_HEADING.search(line))
            continue
        for m in NUMBER_SHOWN.findall(line):
            yield "number", m, no
        heading = line.startswith("#")
        body = re.sub(r"^(?:#+|[-*])\s+", "", line)
        if in_skills and not heading:
            for item in re.split(r"[,;|·•()]|\s/\s", re.sub(r"^[^:,]{1,40}:\s*", "", body)):
                if re.search(r"[^\W\d_]", item):
                    yield "skill", item.strip(" .[]"), no
            continue
        for m in WORD.finditer(body):
            word = m[0]
            if word.islower():
                continue
            first = m.start() == 0 or re.search(r"[.!?:]\s*$", body[:m.start()])
            ordinary = word[1:].islower() and word.isalpha()
            if first and ordinary and not heading:
                yield "opener", word, no
            elif len(word) > 1:
                yield "name", word, no


def main():
    ap = argparse.ArgumentParser(description="Flag CV claims that aren't in the person's own files")
    ap.add_argument("--cv", required=True)
    ap.add_argument("--facts", action="append", required=True)
    ap.add_argument("--posting")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        cv = load(args.cv)
        parts = [split_facts(load(f)) for f in args.facts]
        posting = Facts(load(args.posting)) if args.posting else None
    except (OSError, KeyError, zipfile.BadZipFile) as e:
        print("Can't read a file:", e, file=sys.stderr)
        sys.exit(2)

    facts = Facts("\n".join(p[0] for p in parts))
    whole_cv = Facts(cv)
    forbidden = [f for p in parts for f in p[1] if whole_cv.has(f)]
    found, openers, checked = {}, {}, 0
    for kind, claim, no in claims(cv):
        if kind == "number":
            ok = norm_number(NUMBER.match(claim)[0]) in facts.numbers
        elif kind == "link":
            ok = norm_link(claim) in facts.links
        else:
            ok = facts.has(claim) or (kind != "skill" and all(facts.has(p) for p in re.split(r"[/&-]", claim)))
        if kind == "opener":
            if not ok:
                openers.setdefault(claim, no)
            continue
        checked += 1
        if not ok and not any(norm(claim) == norm(f) for f in forbidden):
            found.setdefault((kind, claim), []).append(no)

    print(f"Checked {checked} numbers, names, skills and links in {Path(args.cv).name}\n")
    if forbidden:
        print("REMOVE (you said these are not true)")
        for f in forbidden:
            print(f"  - {f}")
        print()
    if found:
        print("NOT IN YOUR FILES (remove, or confirm it's true)")
        for (kind, claim), lines in found.items():
            in_posting = posting and kind != "link" and (norm_number(NUMBER.match(claim)[0]) in posting.numbers if kind == "number" else posting.has(claim))
            where = ", ".join(str(n) for n in dict.fromkeys(lines))
            print(f"  - {kind:<6} {claim}  (line {where}){'  <- from the posting' if in_posting else ''}")
        print()
    if openers:
        print("Sentence openers not in your files, usually just verbs: " + ", ".join(openers) + "\n")
    if forbidden or found:
        print(f"{len(forbidden) + len(found)} to fix or confirm.")
        sys.exit(1)
    print("Every number, name, skill and link is in your files.")
    print("Still read it yourself: this compares words, not meaning.")


if __name__ == "__main__":
    main()
