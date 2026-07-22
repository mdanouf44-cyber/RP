from copy import deepcopy
from pathlib import Path

from docx import Document
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt


ROOT = Path(r"C:\Users\MOHAMMAD ANOUF SAANI\Desktop\Carousels")
SRC = ROOT / "AI_Construction_Monitoring_Delay_Prediction_Paper_FINAL_Submission.docx"
OUT = ROOT / "AI_Construction_Monitoring_Delay_Prediction_Paper_FINAL_Submission_v2.docx"


def text_of(paragraph):
    return " ".join(paragraph.text.split())


def set_run_font(run, size=11, *, bold=None, font_name="Times New Roman"):
    run.font.name = font_name
    run._element.rPr.rFonts.set(qn("w:ascii"), font_name)
    run._element.rPr.rFonts.set(qn("w:hAnsi"), font_name)
    run.font.size = Pt(size)
    if bold is not None:
        run.font.bold = bold


def get_or_add_ppr(paragraph):
    ppr = paragraph._p.find(qn("w:pPr"))
    if ppr is None:
        ppr = OxmlElement("w:pPr")
        paragraph._p.insert(0, ppr)
    return ppr


def move_section_break_after_intro(doc):
    source_idx = None
    intro_end_idx = None
    for idx, paragraph in enumerate(doc.paragraphs):
        if paragraph._p.find(qn("w:pPr")) is not None and paragraph._p.find(qn("w:pPr")).find(qn("w:sectPr")) is not None:
            source_idx = idx
            break
    for idx, paragraph in enumerate(doc.paragraphs):
        if text_of(paragraph).startswith("The contributions of this research are threefold"):
            intro_end_idx = idx
            break

    if source_idx is None or intro_end_idx is None:
        return

    source_ppr = get_or_add_ppr(doc.paragraphs[source_idx])
    sect = source_ppr.find(qn("w:sectPr"))
    if sect is None:
        return

    moved = deepcopy(sect)
    source_ppr.remove(sect)

    target_ppr = get_or_add_ppr(doc.paragraphs[intro_end_idx])
    old = target_ppr.find(qn("w:sectPr"))
    if old is not None:
        target_ppr.remove(old)
    target_ppr.append(moved)


def make_comparison_table(doc):
    table = doc.add_table(rows=1, cols=2)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = True
    table.style = doc.tables[0].style if doc.tables else None
    header = table.rows[0].cells
    header[0].text = "Comparison Dimension"
    header[1].text = "Proposed System Advantage"
    rows = [
        ("Primary focus", "Integrated progress monitoring with delay prediction."),
        ("Hardware required", "Laptop Bluetooth plus worker smartphones; no fixed BLE beacon grid."),
        ("Data continuity", "Combines mobile reports, Bluetooth logs, task status, issue reports, and image evidence."),
        ("ML algorithm", "XGBoost with SMOTE-based balancing for imbalanced delay events."),
        ("Feature evidence", "Worker absence rate and rolling issue frequency are the strongest predictive factors."),
        ("Deployment profile", "Low-cost prototype suited for small and medium construction sites."),
    ]
    for left, right in rows:
        cells = table.add_row().cells
        cells[0].text = left
        cells[1].text = right

    for r_idx, row in enumerate(table.rows):
        for cell in row.cells:
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            for paragraph in cell.paragraphs:
                paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT
                paragraph.paragraph_format.space_before = Pt(0)
                paragraph.paragraph_format.space_after = Pt(0)
                paragraph.paragraph_format.line_spacing = 0.85
                for run in paragraph.runs:
                    set_run_font(run, 11, bold=(r_idx == 0))
    return table


def replace_comparison_table(doc):
    caption_para = None
    for paragraph in doc.paragraphs:
        if text_of(paragraph).startswith("Table 6: Comparative Analysis"):
            caption_para = paragraph
            break
    if caption_para is None:
        return

    old_table = None
    for table in doc.tables:
        if len(table.columns) == 5 and len(table.rows) >= 8:
            old_table = table
            break
    if old_table is None:
        return

    new_table = make_comparison_table(doc)
    old_tbl = old_table._tbl
    old_parent = old_tbl.getparent()
    old_index = old_parent.index(old_tbl)
    old_parent.insert(old_index, new_table._tbl)
    old_parent.remove(old_tbl)

    # Remove the original end-position copy created by add_table().
    body = doc.element.body
    for child in list(body):
        if child is new_table._tbl and body.index(child) != old_index:
            body.remove(child)


def tidy_spacing_and_images(doc):
    for paragraph in doc.paragraphs:
        text = text_of(paragraph)
        paragraph.paragraph_format.space_before = Pt(0)
        paragraph.paragraph_format.space_after = Pt(0)
        if text == "1 Introduction":
            paragraph.paragraph_format.space_before = Pt(2)
        if paragraph.style.name == "Image Caption" or text.startswith("Fig."):
            paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
            for run in paragraph.runs:
                set_run_font(run, 8)
        elif paragraph.style.name == "Source Code" or text.startswith("Algorithm "):
            paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT
            for run in paragraph.runs:
                set_run_font(run, 11, font_name="Courier New" if paragraph.style.name == "Source Code" else "Times New Roman")
        elif text.startswith("[") or text.startswith("Table "):
            for run in paragraph.runs:
                set_run_font(run, 11, bold=text.startswith("Table "))

    # Make screenshots readable while keeping them separate.
    for idx, shape in enumerate(doc.inline_shapes):
        if idx <= 4 or idx >= 9:
            target = Inches(1.75)
        else:
            target = Inches(2.1)
        ratio = float(shape.height) / float(shape.width)
        shape.width = target
        shape.height = int(target * ratio)


def main():
    doc = Document(str(SRC))
    move_section_break_after_intro(doc)
    replace_comparison_table(doc)
    tidy_spacing_and_images(doc)
    if OUT.exists():
        OUT.unlink()
    doc.save(str(OUT))
    print(OUT)


if __name__ == "__main__":
    main()
