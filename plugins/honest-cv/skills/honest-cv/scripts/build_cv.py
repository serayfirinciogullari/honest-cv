"""Turn a CV written in Markdown into a ready Word or PDF file, or a LaTeX file for Overleaf.

Usage:
  python build_cv.py --check                 what this computer can make
  python build_cv.py cv.md --to pdf          needs Chrome, Edge or Chromium
  python build_cv.py cv.md --to docx         needs nothing else
  python build_cv.py cv.md --to tex          for overleaf.com, if PDF isn't possible here
  options: --lang tr (language of the CV)    --out FILE

Layout it understands:

  # Full Name
  City · email · https://link          (lines right under the name: contact)

  ## Section
  ### Title, Company | 2023 - 2025     (text after the last | goes to the right)
  - bullet
  plain paragraph, **bold**, [text](https://url)

One column, real text, no images, no network requests. Standard library only.
"""

import argparse
import html
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

INLINE = re.compile(r"\*\*(?P<bold>.+?)\*\*"
                    r"|\[(?P<text>[^\]]+)\]\((?P<href>(?:https?://|mailto:)[^)\s]+)\)"
                    r"|(?P<url>https?://[^\s<>()]+[^\s<>().,;])"
                    r"|(?P<mail>[\w.+-]+@[\w-]+\.[\w.-]*\w)")


def runs(text):
    """Split a line into (text, bold, link) pieces."""
    out, pos = [], 0
    for m in INLINE.finditer(text):
        if m.start() > pos:
            out.append((text[pos:m.start()], False, None))
        if m["bold"]:
            out += [(t, True, link) for t, _, link in runs(m["bold"])]
        elif m["href"]:
            out.append((m["text"], False, m["href"]))
        elif m["url"]:
            out.append((m["url"].split("//", 1)[1].rstrip("/"), False, m["url"]))
        else:
            out.append((m["mail"], False, "mailto:" + m["mail"]))
        pos = m.end()
    if pos < len(text):
        out.append((text[pos:], False, None))
    return out


def parse(md):
    """Return a list of (kind, text, right-hand text)."""
    blocks, under_name = [], False
    for raw in re.sub(r"<!--.*?-->", "", md, flags=re.S).splitlines():
        line = raw.strip()
        if not line:
            continue
        if line.startswith("### "):
            left, bar, right = line[4:].rpartition("|")
            blocks.append(("entry", left.strip(), right.strip()) if bar else ("entry", line[4:].strip(), ""))
        elif line.startswith("## "):
            under_name = False
            blocks.append(("section", line[3:].strip(), ""))
        elif line.startswith("# "):
            under_name = True
            blocks.append(("name", line[2:].strip(), ""))
        elif line.startswith(("- ", "* ")):
            blocks.append(("bullet", line[2:].strip(), ""))
        else:
            blocks.append(("contact" if under_name else "para", line, ""))
    return blocks


# ---------- HTML and PDF

CSS = """
@page{size:A4;margin:14mm 16mm}
*{box-sizing:border-box}
body{margin:0;color:#1a1a1a;font:10.2pt/1.42 "Segoe UI",Calibri,Arial,"Liberation Sans",sans-serif}
h1{font-size:21pt;line-height:1.15;margin:0 0 3px}
.contact{color:#444;margin:0}
h2{font-size:11.5pt;margin:15px 0 5px;padding-bottom:2px;border-bottom:1px solid #999;break-after:avoid}
h3{font-size:10.4pt;margin:9px 0 2px;display:flex;justify-content:space-between;gap:16px;break-after:avoid}
h3 span+span{font-weight:400;color:#444;white-space:nowrap}
ul{margin:2px 0 0;padding-left:16px}
li{margin:1.5px 0}
p{margin:3px 0}
a{color:inherit}
"""


def to_html(blocks, title, lang):
    def inline(text):
        out = ""
        for t, bold, link in runs(text):
            t = html.escape(t)
            t = f'<a href="{html.escape(link)}">{t}</a>' if link else t
            out += f"<strong>{t}</strong>" if bold else t
        return out

    body, open_list = [], False
    for kind, text, right in blocks:
        if open_list and kind != "bullet":
            body.append("</ul>")
            open_list = False
        if kind == "bullet":
            if not open_list:
                body.append("<ul>")
                open_list = True
            body.append(f"<li>{inline(text)}</li>")
        elif kind == "entry":
            body.append(f"<h3><span>{inline(text)}</span>" + (f"<span>{inline(right)}</span>" if right else "") + "</h3>")
        else:
            tag, end = {"name": ("<h1>", "</h1>"), "section": ("<h2>", "</h2>"),
                        "contact": ('<p class="contact">', "</p>"), "para": ("<p>", "</p>")}[kind]
            body.append(tag + inline(text) + end)
    if open_list:
        body.append("</ul>")
    return (f'<!doctype html>\n<html lang="{html.escape(lang)}"><head><meta charset="utf-8"><title>{html.escape(title)}</title>'
            f"<style>{CSS}</style></head>\n<body>\n" + "\n".join(body) + "\n</body></html>\n")


def find_browser():
    for name in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "microsoft-edge", "chrome", "msedge"):
        if shutil.which(name):
            return shutil.which(name)
    places = ["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
              "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
              "/Applications/Chromium.app/Contents/MacOS/Chromium"]
    for var in ("PROGRAMFILES", "PROGRAMFILES(X86)", "LOCALAPPDATA"):
        base = os.environ.get(var)
        if base:
            places += [os.path.join(base, "Google", "Chrome", "Application", "chrome.exe"),
                       os.path.join(base, "Microsoft", "Edge", "Application", "msedge.exe")]
    return next((p for p in places if os.path.exists(p)), None)


def to_pdf(page_html):
    """Return the PDF bytes, or None. Headless browsers sometimes exit without writing, so try again."""
    browser = find_browser()
    for _ in range(3 if browser else 0):
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
            page, pdf = Path(d) / "cv.html", Path(d) / "cv.pdf"
            page.write_text(page_html, encoding="utf-8")
            try:
                subprocess.run([browser, "--headless", "--disable-gpu", "--no-first-run", "--no-pdf-header-footer",
                                f"--user-data-dir={Path(d) / 'profile'}", f"--print-to-pdf={pdf}", page.as_uri()],
                               stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=30)
            except (subprocess.TimeoutExpired, OSError):
                continue
            if pdf.exists() and pdf.stat().st_size:
                return pdf.read_bytes()
    return None


def count_pages(pdf):
    return len(re.findall(rb"/Type\s*/Page\b(?!s)", pdf))


# ---------- Word

W = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'
REL = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
HEAD = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
STYLES = f"""{HEAD}<w:styles {W}>
<w:docDefaults><w:rPrDefault><w:rPr><w:rFonts w:ascii="Calibri" w:hAnsi="Calibri" w:eastAsia="Calibri" w:cs="Calibri"/><w:color w:val="1A1A1A"/><w:sz w:val="21"/><w:lang w:val="LANG"/></w:rPr></w:rPrDefault>
<w:pPrDefault><w:pPr><w:spacing w:before="0" w:after="30" w:line="259" w:lineRule="auto"/></w:pPr></w:pPrDefault></w:docDefaults>
<w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/><w:qFormat/></w:style>
<w:style w:type="paragraph" w:styleId="Title"><w:name w:val="Title"/><w:basedOn w:val="Normal"/><w:qFormat/><w:pPr><w:spacing w:after="20" w:line="240" w:lineRule="auto"/></w:pPr><w:rPr><w:b/><w:sz w:val="42"/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="Heading1"><w:name w:val="heading 1"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:qFormat/><w:pPr><w:keepNext/><w:pBdr><w:bottom w:val="single" w:sz="6" w:space="1" w:color="999999"/></w:pBdr><w:spacing w:before="200" w:after="70"/><w:outlineLvl w:val="0"/></w:pPr><w:rPr><w:b/><w:sz w:val="24"/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="Heading2"><w:name w:val="heading 2"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:qFormat/><w:pPr><w:keepNext/><w:tabs><w:tab w:val="right" w:pos="10092"/></w:tabs><w:spacing w:before="100" w:after="20"/><w:outlineLvl w:val="1"/></w:pPr><w:rPr><w:b/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="ListBullet"><w:name w:val="List Bullet"/><w:basedOn w:val="Normal"/><w:qFormat/><w:pPr><w:numPr><w:numId w:val="1"/></w:numPr></w:pPr></w:style>
</w:styles>"""
NUMBERING = f"""{HEAD}<w:numbering {W}><w:abstractNum w:abstractNumId="0"><w:multiLevelType w:val="singleLevel"/><w:lvl w:ilvl="0"><w:start w:val="1"/><w:numFmt w:val="bullet"/><w:lvlText w:val="&#8226;"/><w:lvlJc w:val="left"/><w:pPr><w:ind w:left="284" w:hanging="227"/></w:pPr></w:lvl></w:abstractNum><w:num w:numId="1"><w:abstractNumId w:val="0"/></w:num></w:numbering>"""


def to_docx(blocks, title, lang):
    links = []

    def inline(text, props=""):
        out = ""
        for t, bold, link in runs(text):
            p = ("<w:b/>" if bold else "") + props + ('<w:u w:val="single"/>' if link else "")
            run = f"<w:r>{f'<w:rPr>{p}</w:rPr>' if p else ''}<w:t xml:space=\"preserve\">{html.escape(t, quote=False)}</w:t></w:r>"
            if link:
                links.append(link)
                run = f'<w:hyperlink r:id="link{len(links)}">{run}</w:hyperlink>'
            out += run
        return out

    style = {"name": "Title", "section": "Heading1", "entry": "Heading2", "bullet": "ListBullet"}
    body = ""
    for kind, text, right in blocks:
        body += "<w:p>" + (f'<w:pPr><w:pStyle w:val="{style[kind]}"/></w:pPr>' if kind in style else "")
        body += inline(text, '<w:color w:val="444444"/>' if kind == "contact" else "")
        if right:
            body += "<w:r><w:tab/></w:r>" + inline(right, '<w:b w:val="0"/><w:color w:val="444444"/>')
        body += "</w:p>"
    document = (f'{HEAD}<w:document {W} xmlns:r="{REL}"><w:body>{body}<w:sectPr><w:pgSz w:w="11906" w:h="16838"/>'
                '<w:pgMar w:top="794" w:right="907" w:bottom="794" w:left="907" w:header="0" w:footer="0" w:gutter="0"/>'
                "</w:sectPr></w:body></w:document>")
    pkg = "http://schemas.openxmlformats.org/package/2006"
    ctype = "application/vnd.openxmlformats-officedocument.wordprocessingml"
    rels = "".join(f'<Relationship Id="link{i}" Type="{REL}/hyperlink" Target="{html.escape(u)}" TargetMode="External"/>' for i, u in enumerate(links, 1))
    return {
        "[Content_Types].xml": f'{HEAD}<Types xmlns="{pkg}/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/>'
                               f'<Override PartName="/word/document.xml" ContentType="{ctype}.document.main+xml"/><Override PartName="/word/styles.xml" ContentType="{ctype}.styles+xml"/><Override PartName="/word/numbering.xml" ContentType="{ctype}.numbering+xml"/>'
                               '<Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/></Types>',
        "_rels/.rels": f'{HEAD}<Relationships xmlns="{pkg}/relationships"><Relationship Id="r1" Type="{REL}/officeDocument" Target="word/document.xml"/><Relationship Id="r2" Type="{pkg}/relationships/metadata/core-properties" Target="docProps/core.xml"/></Relationships>',
        "docProps/core.xml": f'{HEAD}<cp:coreProperties xmlns:cp="{pkg}/metadata/core-properties" xmlns:dc="http://purl.org/dc/elements/1.1/"><dc:title>{html.escape(title)}</dc:title></cp:coreProperties>',
        "word/_rels/document.xml.rels": f'{HEAD}<Relationships xmlns="{pkg}/relationships"><Relationship Id="s1" Type="{REL}/styles" Target="styles.xml"/><Relationship Id="s2" Type="{REL}/numbering" Target="numbering.xml"/>{rels}</Relationships>',
        "word/document.xml": document,
        "word/styles.xml": STYLES.replace("LANG", html.escape(lang)),
        "word/numbering.xml": NUMBERING,
    }


# ---------- LaTeX, for Overleaf

def to_tex(blocks):
    special = {"\\": r"\textbackslash{}", "~": r"\textasciitilde{}", "^": r"\textasciicircum{}", **{c: "\\" + c for c in "&%$#_{}"}}

    def esc(text):
        return "".join(special.get(c, c) for c in text)

    def inline(text):
        out = ""
        for t, bold, link in runs(text):
            t = esc(t)
            if link:
                t = "\\href{" + re.sub(r"([%#&_])", r"\\\1", link) + "}{" + t + "}"
            out += rf"\textbf{{{t}}}" if bold else t
        return out

    body, open_list = [], False
    for kind, text, right in blocks:
        if open_list and kind != "bullet":
            body.append(r"\end{itemize}")
            open_list = False
        if kind == "bullet":
            if not open_list:
                body.append(r"\begin{itemize}")
                open_list = True
            body.append(r"\item " + inline(text))
        elif kind == "entry":
            body.append(rf"\cventry{{{inline(text)}}}{{{inline(right)}}}")
        elif kind in ("name", "section"):
            body.append(rf"\cv{kind}{{{inline(text)}}}")
        else:
            body.append(inline(text) + r"\par")
    if open_list:
        body.append(r"\end{itemize}")
    template = (Path(__file__).resolve().parent.parent / "templates" / "cv.tex").read_text(encoding="utf-8")
    return template.replace("%%BODY%%", "\n".join(body))


def main():
    ap = argparse.ArgumentParser(description="Markdown CV to Word, PDF or LaTeX")
    ap.add_argument("cv", nargs="?")
    ap.add_argument("--to", choices=["pdf", "docx", "tex"])
    ap.add_argument("--check", action="store_true", help="say which formats this computer can make")
    ap.add_argument("--lang", default="en", help="language code of the CV, e.g. tr")
    ap.add_argument("--out")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")

    if args.check:
        browser = find_browser()
        print("docx: yes")
        print(f"pdf: yes ({Path(browser).stem})" if browser else "pdf: no (Chrome, Edge or Chromium not found)")
        print("tex: yes (to finish on overleaf.com)")
        return
    if not args.cv or not args.to:
        ap.error("give a CV file and --to pdf, docx or tex (or use --check)")

    src = Path(args.cv).resolve()
    blocks = parse(src.read_text(encoding="utf-8-sig"))
    title = next((t for k, t, _ in blocks if k == "name"), src.stem) + " - CV"
    out = Path(args.out).resolve() if args.out else src.with_suffix("." + args.to)
    if args.to == "tex":
        out.write_text(to_tex(blocks), encoding="utf-8")
        print("wrote", out.name)
        return
    pdf = to_pdf(to_html(blocks, title, args.lang))
    if args.to == "pdf":
        if not pdf:
            sys.exit("Can't make a PDF on this computer: Chrome, Edge or Chromium is missing or didn't answer. Use --to docx, or --to tex for Overleaf.")
        out.write_bytes(pdf)
    else:
        with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
            for name, xml in to_docx(blocks, title, args.lang).items():
                z.writestr(name, xml)
    print("wrote", out.name)
    pages = count_pages(pdf) if pdf else 0
    if pages:
        print(f"length: {pages} page{'' if pages == 1 else 's'}" + (" (estimate; Word may differ slightly)" if args.to == "docx" else ""))
    if pages > 1:
        print("More than one page: cut the least relevant bullets.")


if __name__ == "__main__":
    main()
