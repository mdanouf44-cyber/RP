from pathlib import Path

from docx import Document
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt
from docx.text.paragraph import Paragraph


ROOT = Path(r"C:\Users\MOHAMMAD ANOUF SAANI\Desktop\Carousels")
SOURCE = ROOT / "AI_Construction_Monitoring_Delay_Prediction_Paper_Ref_Formatted_BlankPageRemoved.docx"
OUTPUT = ROOT / "AI_Construction_Monitoring_Delay_Prediction_Paper_8Pages_11pt_SeparateImages.docx"

IMAGES = [
    "WhatsApp Image 2026-07-16 at 7.52.45 PM.jpeg",
    "WhatsApp Image 2026-07-16 at 7.52.45 PM (1).jpeg",
    "WhatsApp Image 2026-07-16 at 7.52.46 PM.jpeg",
    "WhatsApp Image 2026-07-16 at 7.52.46 PM (1).jpeg",
    "WhatsApp Image 2026-07-16 at 7.52.46 PM (2).jpeg",
    "WhatsApp Image 2026-07-16 at 7.52.47 PM.jpeg",
    "WhatsApp Image 2026-07-16 at 7.52.47 PM (1).jpeg",
    "WhatsApp Image 2026-07-16 at 7.52.47 PM (2).jpeg",
    "WhatsApp Image 2026-07-16 at 7.52.48 PM.jpeg",
    "WhatsApp Image 2026-07-16 at 7.52.48 PM (1).jpeg",
]


def set_run_font(run, size, *, bold=None, italic=None, font_name="Times New Roman"):
    run.font.name = font_name
    run._element.rPr.rFonts.set(qn("w:ascii"), font_name)
    run._element.rPr.rFonts.set(qn("w:hAnsi"), font_name)
    run.font.size = Pt(size)
    if bold is not None:
        run.font.bold = bold
    if italic is not None:
        run.font.italic = italic


def set_style(style, size, *, bold=None, italic=None, font_name="Times New Roman"):
    style.font.name = font_name
    style._element.rPr.rFonts.set(qn("w:ascii"), font_name)
    style._element.rPr.rFonts.set(qn("w:hAnsi"), font_name)
    style.font.size = Pt(size)
    if bold is not None:
        style.font.bold = bold
    if italic is not None:
        style.font.italic = italic


def insert_after(paragraph: Paragraph, text="", style=None) -> Paragraph:
    new_p = OxmlElement("w:p")
    paragraph._p.addnext(new_p)
    out = Paragraph(new_p, paragraph._parent)
    if style:
        out.style = style
    if text:
        out.add_run(text)
    return out


def add_single_figure(anchor: Paragraph, image_path: Path, caption: str, width: float) -> Paragraph:
    fig_p = insert_after(anchor, style="Captioned Figure" if "Captioned Figure" in [s.name for s in anchor.part.document.styles] else None)
    fig_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    fig_p.paragraph_format.space_before = Pt(1)
    fig_p.paragraph_format.space_after = Pt(0)
    fig_p.add_run().add_picture(str(image_path), width=Inches(width))

    cap_p = insert_after(fig_p, caption, style="Image Caption" if "Image Caption" in [s.name for s in anchor.part.document.styles] else None)
    cap_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap_p.paragraph_format.space_before = Pt(0)
    cap_p.paragraph_format.space_after = Pt(1)
    cap_p.paragraph_format.line_spacing = 0.9
    for run in cap_p.runs:
        set_run_font(run, 7.0)
    return cap_p


def compact_11pt_layout(doc: Document):
    for section in doc.sections:
        section.page_width = Inches(8.27)
        section.page_height = Inches(11.69)
        section.top_margin = Inches(0.22)
        section.bottom_margin = Inches(0.22)
        section.left_margin = Inches(0.22)
        section.right_margin = Inches(0.22)
        section.header_distance = Inches(0.12)
        section.footer_distance = Inches(0.12)

    styles = doc.styles
    for name in ("Normal", "Body Text", "First Paragraph"):
        if name in styles:
            set_style(styles[name], 11)
            pf = styles[name].paragraph_format
            pf.space_before = Pt(0)
            pf.space_after = Pt(0)
            pf.line_spacing = 0.82
            pf.first_line_indent = Inches(0.05 if name == "Body Text" else 0)
    if "Heading 1" in styles:
        set_style(styles["Heading 1"], 13, bold=True)
    if "Heading 2" in styles:
        set_style(styles["Heading 2"], 11, bold=True)
    if "Heading 3" in styles:
        set_style(styles["Heading 3"], 11, bold=True)
    if "Source Code" in styles:
        set_style(styles["Source Code"], 7, font_name="Courier New")
    if "Image Caption" in styles:
        set_style(styles["Image Caption"], 7)

    for idx, para in enumerate(doc.paragraphs):
        text = " ".join(para.text.split())
        pf = para.paragraph_format
        pf.space_before = Pt(0)
        pf.space_after = Pt(0)
        pf.line_spacing = 0.82
        if text:
            para.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        for run in para.runs:
            set_run_font(run, 11)

        if idx == 0:
            para.alignment = WD_ALIGN_PARAGRAPH.CENTER
            pf.space_after = Pt(4)
            pf.line_spacing = 0.95
            for run in para.runs:
                set_run_font(run, 13, bold=True)
        elif idx in (1, 2, 3, 4):
            para.alignment = WD_ALIGN_PARAGRAPH.CENTER
            pf.space_after = Pt(1)
        elif text == "Abstract":
            para.alignment = WD_ALIGN_PARAGRAPH.CENTER
            pf.space_before = Pt(2)
            pf.space_after = Pt(1)
            for run in para.runs:
                set_run_font(run, 11, bold=True)
        elif text.startswith("Keywords:") or "Author for Correspondence" in text:
            para.alignment = WD_ALIGN_PARAGRAPH.LEFT
        elif text == "References":
            para.alignment = WD_ALIGN_PARAGRAPH.LEFT
            for run in para.runs:
                set_run_font(run, 11, bold=True)
        elif text.startswith("["):
            pf.left_indent = Inches(0.1)
            pf.first_line_indent = Inches(-0.1)
            pf.line_spacing = 0.72
            for run in para.runs:
                set_run_font(run, 6.2)
        elif text.startswith("Table "):
            para.alignment = WD_ALIGN_PARAGRAPH.CENTER
            for run in para.runs:
                set_run_font(run, 8, bold=True)
        elif text.startswith("Algorithm ") or para.style.name == "Source Code":
            para.alignment = WD_ALIGN_PARAGRAPH.LEFT
            pf.left_indent = Inches(0.03)
            pf.first_line_indent = Inches(0)
            pf.line_spacing = 0.72
            for run in para.runs:
                set_run_font(run, 6.2, font_name="Courier New" if para.style.name == "Source Code" else "Times New Roman")

    # Remove empty paragraphs to keep page 2 content flowing from page 1.
    for para in list(doc.paragraphs):
        if not para.text.strip() and para.style.name in {"Normal", "Body Text", "First Paragraph"}:
            para._element.getparent().remove(para._element)

    for table in doc.tables:
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        table.autofit = True
        for row_idx, row in enumerate(table.rows):
            for cell in row.cells:
                cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
                for para in cell.paragraphs:
                    para.paragraph_format.space_before = Pt(0)
                    para.paragraph_format.space_after = Pt(0)
                    para.paragraph_format.line_spacing = 0.72
                    para.alignment = WD_ALIGN_PARAGRAPH.LEFT
                    for run in para.runs:
                        set_run_font(run, 5.2, bold=(row_idx == 0))


def main():
    doc = Document(str(SOURCE))
    compact_11pt_layout(doc)

    # Methodology/UI figures after the Cloud Processing paragraph.
    anchor1 = doc.paragraphs[58]
    for i, name in enumerate(IMAGES[:5], start=1):
        anchor1 = add_single_figure(anchor1, ROOT / name, f"Fig. UI-{i}. Application interface screenshot.", 1.25)

    # Output/result figures after model-result discussion.
    anchor2 = doc.paragraphs[156]
    for j, name in enumerate(IMAGES[5:], start=6):
        anchor2 = add_single_figure(anchor2, ROOT / name, f"Fig. UI-{j}. Output and result screenshot.", 1.25)

    if OUTPUT.exists():
        OUTPUT.unlink()
    doc.save(str(OUTPUT))
    print(OUTPUT)


if __name__ == "__main__":
    main()
