from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Inches, Pt


ROOT = Path(r"C:\Users\MOHAMMAD ANOUF SAANI\Desktop\Carousels")
SRC = ROOT / "AI_Construction_Monitoring_Delay_Prediction_Paper_8Pages_11pt_SeparateImages.docx"
OUT = ROOT / "AI_Construction_Monitoring_Delay_Prediction_Paper_8Pages_11pt_SeparateImages_Final.docx"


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

for section in doc.sections:
    section.top_margin = Inches(0.16)
    section.bottom_margin = Inches(0.16)
    section.left_margin = Inches(0.16)
    section.right_margin = Inches(0.16)
    section.header_distance = Inches(0.08)
    section.footer_distance = Inches(0.08)

# Keep each screenshot separate, but reduce all figures enough to meet the page limit.
for shape in doc.inline_shapes:
    if shape.width > Inches(0.92):
        ratio = float(shape.height) / float(shape.width)
        shape.width = Inches(0.92)
        shape.height = int(shape.width * ratio)

for para in doc.paragraphs:
    text = " ".join(para.text.split())
    pf = para.paragraph_format
    pf.space_before = Pt(0)
    pf.space_after = Pt(0)

    if para.style.name == "Image Caption" or text.startswith("Fig."):
        para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        pf.line_spacing = 0.68
        for run in para.runs:
            set_run_font(run, 4.8)
    elif para.style.name == "Source Code" or text.startswith("Algorithm "):
        para.alignment = WD_ALIGN_PARAGRAPH.LEFT
        pf.line_spacing = 0.62
        pf.left_indent = Inches(0.02)
        pf.first_line_indent = Inches(0)
        for run in para.runs:
            set_run_font(run, 4.8, font_name="Courier New" if para.style.name == "Source Code" else "Times New Roman")
    elif text.startswith("["):
        para.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        pf.line_spacing = 0.62
        pf.left_indent = Inches(0.08)
        pf.first_line_indent = Inches(-0.08)
        for run in para.runs:
            set_run_font(run, 4.9)
    elif text.startswith("Table "):
        para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        pf.line_spacing = 0.68
        for run in para.runs:
            set_run_font(run, 5.6, bold=True)
    elif text == "References":
        pf.line_spacing = 0.75
        for run in para.runs:
            set_run_font(run, 8.0, bold=True)
    elif text:
        # Main body remains 11 pt as requested.
        pf.line_spacing = 0.78

for table in doc.tables:
    for row_idx, row in enumerate(table.rows):
        for cell in row.cells:
            for para in cell.paragraphs:
                para.paragraph_format.space_before = Pt(0)
                para.paragraph_format.space_after = Pt(0)
                para.paragraph_format.line_spacing = 0.58
                for run in para.runs:
                    set_run_font(run, 4.3, bold=(row_idx == 0))

if OUT.exists():
    OUT.unlink()
doc.save(str(OUT))
print(OUT)
