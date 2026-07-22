"""Convert manuscript.md to a journal-style Word document matching IJDDT format."""
from docx import Document
from docx.shared import Pt, Cm, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import re

SRC = r"C:/Users/MOHAMMAD ANOUF SAANI/Desktop/Research paper/manuscript.md"
DST = r"C:/Users/MOHAMMAD ANOUF SAANI/Desktop/Research paper/Manuscript_IJDDT.docx"

with open(SRC, "r", encoding="utf-8") as f:
    raw = f.read()

doc = Document()

# Set base font and margins
style = doc.styles["Normal"]
style.font.name = "Times New Roman"
style.font.size = Pt(10)

for section in doc.sections:
    section.top_margin = Cm(2.0)
    section.bottom_margin = Cm(2.0)
    section.left_margin = Cm(2.0)
    section.right_margin = Cm(2.0)

lines = raw.split("\n")

def add_para(text, bold=False, italic=False, align=None, size=None, space_after=4):
    p = doc.add_paragraph()
    if align is not None:
        p.alignment = align
    run = p.add_run(text)
    run.bold = bold
    run.italic = italic
    if size:
        run.font.size = Pt(size)
    p.paragraph_format.space_after = Pt(space_after)
    return p

def add_rich(p, text):
    """Parse simple markdown in text and add runs."""
    parts = re.split(r"(\*\*[^*]+\*\*|\*[^*]+\*|`[^`]+`)", text)
    for part in parts:
        if part.startswith("**") and part.endswith("**"):
            r = p.add_run(part[2:-2]); r.bold = True
        elif part.startswith("*") and part.endswith("*") and len(part) > 2:
            r = p.add_run(part[1:-1]); r.italic = True
        elif part.startswith("`") and part.endswith("`"):
            r = p.add_run(part[1:-1]); r.font.name = "Courier New"
        else:
            p.add_run(part)

def add_inline_para(text, bold=False, italic=False, align=None, size=None, space_after=4):
    p = doc.add_paragraph()
    if align is not None:
        p.alignment = align
    add_rich(p, text)
    if bold or italic:
        for run in p.runs:
            if bold: run.bold = True
            if italic: run.italic = True
    if size:
        for run in p.runs:
            run.font.size = Pt(size)
    p.paragraph_format.space_after = Pt(space_after)
    return p

def add_table_from_md(rows):
    """Add a markdown-style table to the doc. rows is a list of list-of-strings."""
    if not rows:
        return
    cols = max(len(r) for r in rows)
    table = doc.add_table(rows=len(rows), cols=cols)
    table.style = "Light Grid Accent 1"
    for ri, row in enumerate(rows):
        for ci in range(cols):
            text = row[ci].strip() if ci < len(row) else ""
            cell = table.rows[ri].cells[ci]
            cell.text = ""
            p = cell.paragraphs[0]
            r = p.add_run(text)
            if ri == 0:
                r.bold = True
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    return table

i = 0
n = len(lines)
in_code_block = False
code_buffer = []

while i < n:
    line = lines[i]
    s = line.strip()

    # Skip empty lines but ensure spacing
    if s == "":
        i += 1
        continue

    # Code block
    if s.startswith("```"):
        if not in_code_block:
            in_code_block = True
            code_buffer = []
        else:
            for cl in code_buffer:
                p = doc.add_paragraph()
                rr = p.add_run(cl)
                rr.font.name = "Courier New"
                rr.font.size = Pt(9)
                p.paragraph_format.space_after = Pt(0)
            in_code_block = False
        i += 1
        continue
    if in_code_block:
        code_buffer.append(line.rstrip("\n"))
        i += 1
        continue

    # Title (first # heading)
    if s.startswith("# ") and i == 0:
        title = s[2:].strip()
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(title)
        r.bold = True
        r.font.size = Pt(16)
        p.paragraph_format.space_after = Pt(6)
        i += 1
        continue

    # Author block (lines starting with **Author** or superscript)
    if s == "---":
        i += 1
        continue
    if s.startswith("**Author") or s.startswith("^") or s.startswith("¹") or s.startswith("²") or s.startswith("³") or s.startswith("*Department") or s.startswith("*Corresponding"):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        add_rich(p, s)
        p.paragraph_format.space_after = Pt(2)
        i += 1
        continue

    # Headings: ##, ###, ####
    if s.startswith("#### "):
        text = s[5:].strip()
        p = doc.add_paragraph()
        r = p.add_run(text)
        r.bold = True
        r.font.size = Pt(10)
        p.paragraph_format.space_before = Pt(6)
        p.paragraph_format.space_after = Pt(2)
        i += 1
        continue
    if s.startswith("### "):
        text = s[4:].strip()
        p = doc.add_paragraph()
        r = p.add_run(text)
        r.bold = True
        r.font.size = Pt(11)
        p.paragraph_format.space_before = Pt(8)
        p.paragraph_format.space_after = Pt(2)
        i += 1
        continue
    if s.startswith("## "):
        text = s[3:].strip()
        p = doc.add_paragraph()
        r = p.add_run(text)
        r.bold = True
        r.font.size = Pt(13)
        p.paragraph_format.space_before = Pt(10)
        p.paragraph_format.space_after = Pt(4)
        i += 1
        continue

    # Table detection: a line with | followed by separator line with ---
    if "|" in s and i + 1 < n and re.match(r"^\|?\s*:?-+:?\s*(\|\s*:?-+:?\s*)+\|?\s*$", lines[i+1].strip()):
        rows = []
        rows.append([c.strip() for c in s.strip().strip("|").split("|")])
        i += 2  # skip header separator
        while i < n and "|" in lines[i]:
            rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
            i += 1
        add_table_from_md(rows)
        # Add small space after table
        sp = doc.add_paragraph()
        sp.paragraph_format.space_after = Pt(2)
        continue

    # Figure / Table caption
    if s.startswith("**Fig.") or s.startswith("**Table") or s.startswith("**Algorithm"):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        add_rich(p, s)
        p.paragraph_format.space_after = Pt(6)
        i += 1
        continue

    # Bullet list
    if s.startswith("- "):
        text = s[2:]
        p = doc.add_paragraph(style="List Bullet")
        add_rich(p, text)
        p.paragraph_format.space_after = Pt(2)
        i += 1
        continue
    if re.match(r"^\d+\.\s", s):
        # numbered list (e.g., 1. 2. 3.)
        p = doc.add_paragraph(style="List Number")
        # remove leading number
        text = re.sub(r"^\d+\.\s*", "", s)
        add_rich(p, text)
        p.paragraph_format.space_after = Pt(2)
        i += 1
        continue

    # Default: paragraph
    p = doc.add_paragraph()
    add_rich(p, s)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.MULTIPLE
    p.paragraph_format.line_spacing = 1.15
    i += 1

doc.save(DST)
print(f"Saved: {DST}")