from copy import deepcopy
from pathlib import Path
from tempfile import NamedTemporaryFile
from zipfile import ZipFile

from docx import Document
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt
from lxml import etree


SOURCE = Path(r"C:\Users\MOHAMMAD ANOUF SAANI\Downloads\AI_Construction_Monitoring_Delay_Prediction_Paper.docx")
TARGET = Path(r"C:\Users\MOHAMMAD ANOUF SAANI\Desktop\Carousels\AI_Construction_Monitoring_Delay_Prediction_Paper_IEEE.docx")

W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
NSMAP = {"w": W_NS}


def configure_style(style, font_name, font_size, *, bold=False, italic=False):
    style.font.name = font_name
    style.font.size = Pt(font_size)
    style.font.bold = bold
    style.font.italic = italic
    style._element.rPr.rFonts.set(qn("w:ascii"), font_name)
    style._element.rPr.rFonts.set(qn("w:hAnsi"), font_name)


def set_run_font(run, font_name="Times New Roman", font_size=10, *, bold=None, italic=None):
    run.font.name = font_name
    run.font.size = Pt(font_size)
    run._element.rPr.rFonts.set(qn("w:ascii"), font_name)
    run._element.rPr.rFonts.set(qn("w:hAnsi"), font_name)
    if bold is not None:
        run.font.bold = bold
    if italic is not None:
        run.font.italic = italic


def remove_paragraph_borders(paragraph):
    p_pr = paragraph._p.get_or_add_pPr()
    borders = p_pr.find(qn("w:pBdr"))
    if borders is not None:
        p_pr.remove(borders)


def set_table_width(table, width_dxa):
    tbl_pr = table._tbl.tblPr
    tbl_w = tbl_pr.find(qn("w:tblW"))
    if tbl_w is None:
        tbl_w = OxmlElement("w:tblW")
        tbl_pr.append(tbl_w)
    tbl_w.set(qn("w:type"), "dxa")
    tbl_w.set(qn("w:w"), str(width_dxa))


def make_sect_pr(cols, *, continuous):
    sect_pr = etree.Element(qn("w:sectPr"))

    if continuous:
        sec_type = etree.SubElement(sect_pr, qn("w:type"))
        sec_type.set(qn("w:val"), "continuous")

    pg_sz = etree.SubElement(sect_pr, qn("w:pgSz"))
    pg_sz.set(qn("w:w"), "12240")
    pg_sz.set(qn("w:h"), "15840")

    pg_mar = etree.SubElement(sect_pr, qn("w:pgMar"))
    pg_mar.set(qn("w:top"), "780")
    pg_mar.set(qn("w:right"), "660")
    pg_mar.set(qn("w:bottom"), "780")
    pg_mar.set(qn("w:left"), "660")
    pg_mar.set(qn("w:header"), "420")
    pg_mar.set(qn("w:footer"), "420")
    pg_mar.set(qn("w:gutter"), "0")

    cols_el = etree.SubElement(sect_pr, qn("w:cols"))
    cols_el.set(qn("w:num"), str(cols))
    cols_el.set(qn("w:space"), "300")
    if cols == 1:
        cols_el.set(qn("w:sep"), "0")

    doc_grid = etree.SubElement(sect_pr, qn("w:docGrid"))
    doc_grid.set(qn("w:linePitch"), "360")
    return sect_pr


def set_paragraph_sect(paragraph_el, sect_pr):
    p_pr = paragraph_el.find(qn("w:pPr"))
    if p_pr is None:
        p_pr = etree.Element(qn("w:pPr"))
        paragraph_el.insert(0, p_pr)
    old = p_pr.find(qn("w:sectPr"))
    if old is not None:
        p_pr.remove(old)
    p_pr.append(deepcopy(sect_pr))


def insert_break_paragraph_after(parent, block_el, sect_pr):
    new_p = etree.Element(qn("w:p"))
    p_pr = etree.SubElement(new_p, qn("w:pPr"))
    p_pr.append(deepcopy(sect_pr))
    parent.insert(parent.index(block_el) + 1, new_p)


def restyle_docx(source: Path, target: Path):
    doc = Document(str(source))

    section = doc.sections[0]
    section.page_width = Inches(8.5)
    section.page_height = Inches(11)
    section.top_margin = Inches(0.54)
    section.bottom_margin = Inches(0.54)
    section.left_margin = Inches(0.46)
    section.right_margin = Inches(0.46)
    section.header_distance = Inches(0.3)
    section.footer_distance = Inches(0.3)

    styles = doc.styles
    configure_style(styles["Normal"], "Times New Roman", 10)
    if "Body Text" in styles:
        configure_style(styles["Body Text"], "Times New Roman", 10)
        styles["Body Text"].paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        styles["Body Text"].paragraph_format.first_line_indent = Inches(0.17)
        styles["Body Text"].paragraph_format.line_spacing = 1.0
        styles["Body Text"].paragraph_format.space_after = Pt(0)
        styles["Body Text"].paragraph_format.space_before = Pt(0)
    if "First Paragraph" in styles:
        configure_style(styles["First Paragraph"], "Times New Roman", 10)
        styles["First Paragraph"].paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        styles["First Paragraph"].paragraph_format.first_line_indent = Inches(0.0)
        styles["First Paragraph"].paragraph_format.line_spacing = 1.0
        styles["First Paragraph"].paragraph_format.space_after = Pt(0)
        styles["First Paragraph"].paragraph_format.space_before = Pt(0)
    if "Heading 1" in styles:
        configure_style(styles["Heading 1"], "Times New Roman", 18, bold=True)
        styles["Heading 1"].paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
        styles["Heading 1"].paragraph_format.space_after = Pt(10)
        styles["Heading 1"].paragraph_format.space_before = Pt(0)
    if "Heading 2" in styles:
        configure_style(styles["Heading 2"], "Times New Roman", 10, bold=True)
        styles["Heading 2"].paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
        styles["Heading 2"].paragraph_format.space_before = Pt(8)
        styles["Heading 2"].paragraph_format.space_after = Pt(4)
    if "Heading 3" in styles:
        configure_style(styles["Heading 3"], "Times New Roman", 10, italic=True)
        styles["Heading 3"].paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
        styles["Heading 3"].paragraph_format.space_before = Pt(6)
        styles["Heading 3"].paragraph_format.space_after = Pt(2)
    if "Image Caption" in styles:
        configure_style(styles["Image Caption"], "Times New Roman", 8)
        styles["Image Caption"].paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
        styles["Image Caption"].paragraph_format.space_before = Pt(3)
        styles["Image Caption"].paragraph_format.space_after = Pt(3)
    if "Source Code" in styles:
        configure_style(styles["Source Code"], "Courier New", 7)
        styles["Source Code"].paragraph_format.left_indent = Inches(0.1)
        styles["Source Code"].paragraph_format.space_before = Pt(3)
        styles["Source Code"].paragraph_format.space_after = Pt(3)
        styles["Source Code"].paragraph_format.line_spacing = 1.0

    body_width_dxa = 12240 - 660 - 660

    for idx, paragraph in enumerate(doc.paragraphs):
        text = paragraph.text.strip()
        if idx == 0:
            paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
            paragraph.paragraph_format.space_before = Pt(0)
            paragraph.paragraph_format.space_after = Pt(10)
            remove_paragraph_borders(paragraph)
            for run in paragraph.runs:
                set_run_font(run, font_size=18, bold=True)
        elif idx == 1:
            paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
            paragraph.paragraph_format.space_after = Pt(8)
            for run in paragraph.runs:
                set_run_font(run, font_size=10)
        elif text == "Abstract":
            paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT
            paragraph.paragraph_format.space_before = Pt(6)
            paragraph.paragraph_format.space_after = Pt(2)
            remove_paragraph_borders(paragraph)
            for run in paragraph.runs:
                set_run_font(run, font_size=9, bold=True)
        elif text.startswith("Keywords:"):
            paragraph.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            paragraph.paragraph_format.first_line_indent = Inches(0.0)
            paragraph.paragraph_format.space_before = Pt(3)
            for run in paragraph.runs:
                set_run_font(run, font_size=9)
        elif text.startswith("*Author for Correspondence"):
            paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT
            paragraph.paragraph_format.first_line_indent = Inches(0.0)
            paragraph.paragraph_format.space_before = Pt(4)
            paragraph.paragraph_format.space_after = Pt(4)
            for run in paragraph.runs:
                set_run_font(run, font_size=8)
        elif text == "References":
            paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
            paragraph.paragraph_format.space_before = Pt(8)
            paragraph.paragraph_format.space_after = Pt(6)
            for run in paragraph.runs:
                set_run_font(run, font_size=10, bold=True)
        elif text.startswith("Table "):
            paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
            paragraph.paragraph_format.first_line_indent = Inches(0)
            paragraph.paragraph_format.space_before = Pt(3)
            paragraph.paragraph_format.space_after = Pt(3)
            for run in paragraph.runs:
                set_run_font(run, font_size=8, bold=True)

    for table in doc.tables:
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        table.autofit = True
        set_table_width(table, body_width_dxa)
        for row_idx, row in enumerate(table.rows):
            for cell in row.cells:
                cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
                for paragraph in cell.paragraphs:
                    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER if len(row.cells) <= 4 else WD_ALIGN_PARAGRAPH.LEFT
                    paragraph.paragraph_format.space_before = Pt(0)
                    paragraph.paragraph_format.space_after = Pt(0)
                    paragraph.paragraph_format.line_spacing = 1.0
                    for run in paragraph.runs:
                        set_run_font(run, font_size=8, bold=row_idx == 0)

    for shape in doc.inline_shapes:
        if shape.width and shape.width > Inches(6.3):
            ratio = float(shape.height) / float(shape.width)
            shape.width = Inches(6.1)
            shape.height = int(shape.width * ratio)

    doc.save(str(target))


def apply_section_layout(target: Path):
    one_col = make_sect_pr(1, continuous=True)
    two_col = make_sect_pr(2, continuous=True)
    final_two_col = make_sect_pr(2, continuous=False)

    with ZipFile(target, "r") as zf:
        xml = zf.read("word/document.xml")
        root = etree.fromstring(xml)
        body = root.find("w:body", NSMAP)
        blocks = [child for child in body if child.tag in {qn("w:p"), qn("w:tbl")}]

        set_paragraph_sect(blocks[7], one_col)

        set_paragraph_sect(blocks[17], two_col)
        insert_break_paragraph_after(body, blocks[19], one_col)

        set_paragraph_sect(blocks[80], two_col)
        set_paragraph_sect(blocks[83], one_col)

        set_paragraph_sect(blocks[129], two_col)
        insert_break_paragraph_after(body, blocks[131], one_col)

        set_paragraph_sect(blocks[149], two_col)
        insert_break_paragraph_after(body, blocks[151], one_col)

        set_paragraph_sect(blocks[154], two_col)
        insert_break_paragraph_after(body, blocks[156], one_col)

        set_paragraph_sect(blocks[157], two_col)
        set_paragraph_sect(blocks[160], one_col)

        set_paragraph_sect(blocks[162], two_col)
        set_paragraph_sect(blocks[165], one_col)

        set_paragraph_sect(blocks[167], two_col)
        set_paragraph_sect(blocks[172], one_col)

        set_paragraph_sect(blocks[176], two_col)
        insert_break_paragraph_after(body, blocks[178], one_col)

        set_paragraph_sect(blocks[181], two_col)
        insert_break_paragraph_after(body, blocks[183], one_col)

        body_sect = body.find("w:sectPr", NSMAP)
        if body_sect is not None:
            body.remove(body_sect)
        body.append(final_two_col)

        updated_xml = etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone="yes")

    with NamedTemporaryFile(delete=False, suffix=".docx") as tmp:
        temp_path = Path(tmp.name)

    with ZipFile(target, "r") as src_zip, ZipFile(temp_path, "w") as dst_zip:
        for item in src_zip.infolist():
            data = updated_xml if item.filename == "word/document.xml" else src_zip.read(item.filename)
            dst_zip.writestr(item, data)

    temp_path.replace(target)


def main():
    restyle_docx(SOURCE, TARGET)
    apply_section_layout(TARGET)
    print(TARGET)


if __name__ == "__main__":
    main()
