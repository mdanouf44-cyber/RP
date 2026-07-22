from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Inches, Pt


ROOT = Path(r"C:\Users\MOHAMMAD ANOUF SAANI\Desktop\Carousels")
SRC = ROOT / "AI_Construction_Monitoring_Delay_Prediction_Paper_8Pages_NewImages.docx"
OUT = ROOT / "AI_Construction_Monitoring_Delay_Prediction_Paper_8Pages_Spaced.docx"


def set_run_font(run, size, *, bold=None, italic=None, font_name="Times New Roman"):
    run.font.name = font_name
    run._element.rPr.rFonts.set(qn("w:ascii"), font_name)
    run._element.rPr.rFonts.set(qn("w:hAnsi"), font_name)
    run.font.size = Pt(size)
    if bold is not None:
        run.font.bold = bold
    if italic is not None:
        run.font.italic = italic


doc = Document(str(SRC))

# Front page spacing and readability.
front = doc.paragraphs
if len(front) > 0:
    p = front[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.line_spacing = 1.0
    for run in p.runs:
        set_run_font(run, 12.5, bold=True)

for idx in (1, 2, 3, 4):
    if idx < len(front):
        p = front[idx]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.line_spacing = 1.0
        for run in p.runs:
            set_run_font(run, 7.3)

if len(front) > 5:
    p = front[5]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(3)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.line_spacing = 1.0
    for run in p.runs:
        set_run_font(run, 8.3, bold=True)

if len(front) > 6:
    p = front[6]
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.line_spacing = 0.96
    p.paragraph_format.left_indent = Inches(0.06)

if len(front) > 7:
    p = front[7]
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(1)
    p.paragraph_format.line_spacing = 0.96
    for i, run in enumerate(p.runs):
        set_run_font(run, 7.0, bold=(i < 3))

if len(front) > 8:
    p = front[8]
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.line_spacing = 0.96
    for run in p.runs:
        set_run_font(
            run,
            6.7,
            bold=("Author for Correspondence" in run.text),
            italic=("Author for Correspondence" in run.text),
        )

# Code / algorithm content should not be justified.
for para in doc.paragraphs:
    txt = " ".join(para.text.split())
    if para.style.name == "Source Code":
        para.alignment = WD_ALIGN_PARAGRAPH.LEFT
        para.paragraph_format.left_indent = Inches(0.05)
        para.paragraph_format.first_line_indent = Inches(0)
        para.paragraph_format.space_before = Pt(1)
        para.paragraph_format.space_after = Pt(1)
        para.paragraph_format.line_spacing = 0.9
        for run in para.runs:
            set_run_font(run, 5.8, font_name="Courier New")
    elif txt.startswith("Algorithm "):
        para.alignment = WD_ALIGN_PARAGRAPH.LEFT
        para.paragraph_format.left_indent = Inches(0)
        para.paragraph_format.first_line_indent = Inches(0)
        for run in para.runs:
            set_run_font(run, 6.5, bold=True)

if OUT.exists():
    OUT.unlink()
doc.save(str(OUT))
print(OUT)
