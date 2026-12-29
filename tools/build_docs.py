"""
Build the practical-file documentation.

    python tools/build_docs.py

Markdown (documentation/*.md) -> styled HTML (documentation/html/) -> A4 PDF
(documentation/pdf/) using headless Microsoft Edge, plus one combined
"Complete_Practical_File" with a cover page and every exercise.
"""
import re
from pathlib import Path

import markdown
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "documentation"
HTML_DIR, PDF_DIR = DOCS / "html", DOCS / "pdf"

ORDER = [
    "00_Project_Overview",
    "Exercise_1_Problem_Statement",
    "Exercise_2_SRS_Design_and_Testing",
    "Exercise_3A_Software_Configuration_Management",
    "Exercise_3B_Risk_Management",
    "Exercise_4_CASE_Tool_Study_Drawio",
    "Exercise_5_Design_Using_CASE_Tool",
    "Exercise_6_Unit_and_Integration_Testing",
    "Exercise_7_White_Box_and_Black_Box_Testing",
    "Exercise_8_Integration_and_Demonstration",
]

CSS = """
@page { size: A4; margin: 18mm 16mm 20mm 16mm; }
:root { --ink:#101828; --muted:#475467; --line:#d0d5dd; --brand:#2547d0; --soft:#eef2ff; }
* { box-sizing: border-box; }
body { font-family: "Segoe UI", "Calibri", Arial, sans-serif; color: var(--ink); font-size: 10.5pt;
       line-height: 1.55; max-width: 980px; margin: 0 auto; padding: 24px 28px 60px; background: #fff; }
h1 { font-size: 21pt; color: var(--brand); border-bottom: 3px solid var(--brand); padding-bottom: 6px; margin: 0 0 14px; }
h2 { font-size: 15pt; color: #1e3a8a; margin: 26px 0 10px; border-bottom: 1px solid var(--line); padding-bottom: 4px; }
h3 { font-size: 12.5pt; margin: 20px 0 8px; color: #1f2937; }
h4 { font-size: 11pt; margin: 16px 0 6px; }
p { margin: 0 0 9px; text-align: justify; }
a { color: var(--brand); }
table { border-collapse: collapse; width: 100%; margin: 10px 0 16px; font-size: 9.2pt; page-break-inside: auto; }
tr { page-break-inside: avoid; }
th { background: var(--soft); color: #1e3a8a; text-align: left; font-weight: 700; }
th, td { border: 1px solid var(--line); padding: 5px 7px; vertical-align: top; }
tbody tr:nth-child(even) td { background: #fafbff; }
code { font-family: Consolas, "Courier New", monospace; font-size: 9pt; background: #f2f4f7; padding: 1px 4px; border-radius: 3px; }
pre { background: #0f172a; color: #e2e8f0; padding: 12px 14px; border-radius: 6px; overflow-x: auto; font-size: 8.6pt;
      line-height: 1.45; page-break-inside: avoid; }
pre code { background: none; color: inherit; padding: 0; font-size: inherit; }
blockquote { margin: 10px 0; padding: 8px 14px; border-left: 4px solid var(--brand); background: var(--soft); color: #1f2937; }
img { max-width: 100%; height: auto; display: block; margin: 10px auto 4px; border: 1px solid #e4e7ec; border-radius: 4px;
      page-break-inside: avoid; }
p > img + em, p > em:only-child { display: block; }
p:has(> img) { text-align: center; page-break-inside: avoid; }
em { color: var(--muted); }
hr { border: 0; border-top: 1px solid var(--line); margin: 22px 0; }
ul, ol { margin: 0 0 10px 20px; padding: 0; }
li { margin: 2px 0; }
.doc-break { page-break-before: always; }
.cover { height: 250mm; display: flex; flex-direction: column; justify-content: center; text-align: center; page-break-after: always; }
.cover .badge { display: inline-block; margin: 0 auto 18px; background: var(--brand); color: #fff; padding: 6px 16px; border-radius: 99px; font-weight: 700; letter-spacing: .05em; font-size: 10pt; }
.cover h1 { border: 0; font-size: 30pt; margin-bottom: 6px; }
.cover .sub { font-size: 14pt; color: var(--muted); margin-bottom: 36px; }
.cover table { width: 70%; margin: 0 auto; font-size: 11pt; }
.toc { page-break-after: always; }
.toc ol { font-size: 12pt; line-height: 2; }
nav.top { font-size: 9.5pt; margin-bottom: 14px; color: var(--muted); }
@media print { nav.top { display: none; } body { padding: 0; max-width: none; } }
"""

COVER = """
<section class="cover">
  <span class="badge">SOFTWARE ENGINEERING PRACTICAL FILE</span>
  <h1>Online Course Reservation System</h1>
  <div class="sub">EduReserve &middot; Exercises 1 &ndash; 8</div>
  <table>
    <tr><th>Student Name</th><td>&nbsp;</td></tr>
    <tr><th>Roll / Enrolment No.</th><td>&nbsp;</td></tr>
    <tr><th>Class / Semester</th><td>&nbsp;</td></tr>
    <tr><th>Institution</th><td>&nbsp;</td></tr>
    <tr><th>Submitted To</th><td>&nbsp;</td></tr>
    <tr><th>Academic Year</th><td>2026 &ndash; 2027</td></tr>
  </table>
</section>
"""


def md_to_html(text: str) -> str:
    return markdown.markdown(text, extensions=["tables", "fenced_code", "sane_lists", "attr_list"])


def page(title: str, body: str, nav: str = "") -> str:
    return (f'<!doctype html><html lang="en"><head><meta charset="utf-8">'
            f'<meta name="viewport" content="width=device-width, initial-scale=1">'
            f"<title>{title}</title><style>{CSS}</style></head><body>{nav}{body}</body></html>")


def title_of(md_text: str) -> str:
    match = re.search(r"^# (.+)$", md_text, re.M)
    return match.group(1).strip() if match else "Document"


def fix_paths(html: str) -> str:
    # Markdown is written relative to documentation/; HTML lives one level deeper.
    return html.replace('src="../', 'src="../../')


def build():
    HTML_DIR.mkdir(exist_ok=True)
    PDF_DIR.mkdir(exist_ok=True)
    sources = [(name, (DOCS / f"{name}.md").read_text(encoding="utf-8")) for name in ORDER]

    index_items = []
    combined = [COVER, '<section class="toc"><h1>Contents</h1><ol>']
    for name, text in sources:
        combined.append(f"<li>{title_of(text)}</li>")
    combined.append("</ol></section>")

    for i, (name, text) in enumerate(sources):
        body = fix_paths(md_to_html(text))
        nav = '<nav class="top"><a href="index.html">&larr; Contents</a></nav>'
        (HTML_DIR / f"{name}.html").write_text(page(title_of(text), body, nav), encoding="utf-8")
        index_items.append(f'<li><a href="{name}.html">{title_of(text)}</a> &middot; '
                           f'<a href="../pdf/{name}.pdf">PDF</a></li>')
        combined.append(f'<div class="{"doc-break" if i else ""}">{body}</div>')

    index = (COVER.replace('class="cover"', 'class="cover" style="height:auto;padding:30px 0"')
             + '<h2>Documents</h2><ol>' + "".join(index_items) + "</ol>"
             + '<p><a href="../pdf/Complete_Practical_File.pdf">Download the complete practical file (PDF)</a></p>')
    (HTML_DIR / "index.html").write_text(page("EduReserve - Practical File", index), encoding="utf-8")
    (HTML_DIR / "Complete_Practical_File.html").write_text(
        page("EduReserve - Complete Practical File", "".join(combined)), encoding="utf-8")

    footer = ('<div style="font-size:8px;width:100%;padding:0 16mm;color:#667085;display:flex;justify-content:space-between">'
              '<span>Online Course Reservation System (EduReserve)</span>'
              '<span>Page <span class="pageNumber"></span> of <span class="totalPages"></span></span></div>')
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="msedge")
        pg = browser.new_page()
        for name in ORDER + ["Complete_Practical_File"]:
            pg.goto((HTML_DIR / f"{name}.html").as_uri())
            pg.wait_for_load_state("networkidle")
            pg.pdf(path=str(PDF_DIR / f"{name}.pdf"), format="A4", print_background=True,
                   display_header_footer=True, header_template="<span></span>", footer_template=footer,
                   margin={"top": "16mm", "bottom": "18mm", "left": "14mm", "right": "14mm"})
            print("built", name)
        browser.close()


if __name__ == "__main__":
    build()
