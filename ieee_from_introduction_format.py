from copy import deepcopy
from pathlib import Path
import re

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt


ROOT = Path(r"C:\Users\MOHAMMAD ANOUF SAANI\Desktop\Carousels")
SRC = ROOT / "AI_Construction_Monitoring_Delay_Prediction_Paper_FINAL_8Pages.docx"
OUT = ROOT / "AI_Construction_Monitoring_Delay_Prediction_Paper_IEEE_From_Introduction_FINAL.docx"


ROMAN = {
    "1": "I",
    "2": "II",
    "3": "III",
    "4": "IV",
    "5": "V",
    "6": "VI",
    "7": "VII",
    "8": "VIII",
    "9": "IX",
}


def set_font(run, size=11, bold=None, italic=None, font="Times New Roman"):
    run.font.name = font
    run._element.rPr.rFonts.set(qn("w:ascii"), font)
    run._element.rPr.rFonts.set(qn("w:hAnsi"), font)
    run.font.size = Pt(size)
    if bold is not None:
        run.font.bold = bold
    if italic is not None:
        run.font.italic = italic


def clear_paragraph(para):
    for child in list(para._p):
        if child.tag != qn("w:pPr"):
            para._p.remove(child)


def replace_text(para, text, *, bold=False, italic=False, size=11):
    clear_paragraph(para)
    run = para.add_run(text)
    set_font(run, size=size, bold=bold, italic=italic)


def ensure_cols(sect_pr, num=None):
    cols = sect_pr.find(qn("w:cols"))
    if cols is None:
        cols = OxmlElement("w:cols")
        sect_pr.append(cols)
    if num is None:
        if qn("w:num") in cols.attrib:
            del cols.attrib[qn("w:num")]
    else:
        cols.set(qn("w:num"), str(num))
    cols.set(qn("w:space"), "720")


def ensure_continuous(sect_pr):
    typ = sect_pr.find(qn("w:type"))
    if typ is None:
        typ = OxmlElement("w:type")
        sect_pr.insert(0, typ)
    typ.set(qn("w:val"), "continuous")


def get_or_make_ppr(para):
    if para._p.pPr is None:
        para._p.insert(0, OxmlElement("w:pPr"))
    return para._p.pPr


def section_start_at_introduction(doc):
    paras = doc.paragraphs
    intro_idx = next(i for i, p in enumerate(paras) if p.text.strip().lower().endswith("introduction"))
    before_intro = paras[intro_idx - 1]

    # Reuse the existing two-column section properties from after the Introduction.
    existing = None
    for p in paras:
        if p._p.pPr is not None and p._p.pPr.sectPr is not None:
            existing = p._p.pPr.sectPr
            p._p.pPr.remove(existing)
            break

    if existing is None:
        existing = OxmlElement("w:sectPr")

    new_sect = deepcopy(existing)
    ensure_continuous(new_sect)
    # Paragraph-level sectPr describes the section that ends here. Keep the
    # title/abstract opening block one-column; the final sectPr controls the
    # two-column IEEE body section after this break.
    ensure_cols(new_sect, None)
    ppr = get_or_make_ppr(before_intro)
    if ppr.sectPr is not None:
        ppr.remove(ppr.sectPr)
    ppr.append(new_sect)

    # Final document section must remain two-column for IEEE body flow.
    ensure_cols(doc.sections[-1]._sectPr, 2)


def normalize_heading(text):
    text = " ".join(text.split())
    m = re.match(r"^(\d+)\s+(.+)$", text)
    if m:
        return f"{ROMAN.get(m.group(1), m.group(1))}. {m.group(2).upper()}"
    m = re.match(r"^(\d+)\.(\d+)\s+(.+)$", text)
    if m:
        # IEEE subsection labels are alphabetical; preserve the original sequence logically.
        label = chr(ord("A") + max(0, int(m.group(2)) - 1))
        return f"{label}. {m.group(3)}"
    return text


def format_from_introduction(doc):
    start = next(i for i, p in enumerate(doc.paragraphs) if p.text.strip().lower().endswith("introduction"))
    for i, p in enumerate(doc.paragraphs[start:], start):
        text = " ".join(p.text.split())
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.line_spacing = 1.0

        if p.style.name.startswith("Heading 2"):
            replace_text(p, normalize_heading(text), bold=True, size=11)
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(6)
            p.paragraph_format.space_after = Pt(3)
        elif p.style.name.startswith("Heading 3"):
            replace_text(p, normalize_heading(text), bold=True, italic=True, size=11)
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_before = Pt(4)
            p.paragraph_format.space_after = Pt(2)
        elif text.startswith("Fig."):
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            for run in p.runs:
                set_font(run, size=8)
        elif text.startswith("Table "):
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            for run in p.runs:
                set_font(run, size=11, bold=True)
        elif p.style.name == "Source Code" or text.startswith("Algorithm "):
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            for run in p.runs:
                set_font(run, size=11, font="Courier New" if p.style.name == "Source Code" else "Times New Roman")
        else:
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            for run in p.runs:
                set_font(run, size=11)


def polish_tables(doc):
    for table in doc.tables:
        table.autofit = True
        for row_i, row in enumerate(table.rows):
            for cell in row.cells:
                for p in cell.paragraphs:
                    p.alignment = WD_ALIGN_PARAGRAPH.CENTER if row_i == 0 else WD_ALIGN_PARAGRAPH.LEFT
                    p.paragraph_format.space_before = Pt(0)
                    p.paragraph_format.space_after = Pt(0)
                    p.paragraph_format.line_spacing = 1.0
                    for run in p.runs:
                        set_font(run, size=11, bold=(row_i == 0))


def main():
    doc = Document(str(SRC))
    for section in doc.sections:
        section.top_margin = Inches(0.2)
        section.bottom_margin = Inches(0.2)
        section.left_margin = Inches(0.2)
        section.right_margin = Inches(0.2)

    section_start_at_introduction(doc)
    format_from_introduction(doc)
    polish_tables(doc)

    if OUT.exists():
        OUT.unlink()
    doc.save(str(OUT))
    print(OUT)


if __name__ == "__main__":
    main()


