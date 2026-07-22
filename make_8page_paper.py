from pathlib import Path

from PIL import Image, ImageDraw, ImageOps
from docx import Document
from docx.enum.section import WD_SECTION_START
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt
from docx.text.paragraph import Paragraph


ROOT = Path(r"C:\Users\MOHAMMAD ANOUF SAANI\Desktop\Carousels")
SOURCE_DOC = ROOT / "AI_Construction_Monitoring_Delay_Prediction_Paper_Ref_Formatted_BlankPageRemoved.docx"
OUTPUT_DOC = ROOT / "AI_Construction_Monitoring_Delay_Prediction_Paper_8Pages_NewImages.docx"

JULY_IMAGES = [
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


def set_style_font(style, size, *, bold=None, italic=None, font_name="Times New Roman"):
    style.font.name = font_name
    style._element.rPr.rFonts.set(qn("w:ascii"), font_name)
    style._element.rPr.rFonts.set(qn("w:hAnsi"), font_name)
    style.font.size = Pt(size)
    if bold is not None:
        style.font.bold = bold
    if italic is not None:
        style.font.italic = italic


def build_panel_image(out_name: str, names: list[str], cols: int) -> Path:
    out_path = ROOT / out_name
    images = [Image.open(ROOT / name).convert("RGB") for name in names]
    rows = (len(images) + cols - 1) // cols
    cell_w, cell_h = 520, 320
    margin, label_h = 14, 26
    sheet = Image.new(
        "RGB",
        (cols * (cell_w + margin) + margin, rows * (cell_h + label_h + margin) + margin),
        "white",
    )
    draw = ImageDraw.Draw(sheet)
    for i, img in enumerate(images):
        thumb = ImageOps.contain(img, (cell_w, cell_h))
        x = margin + (i % cols) * (cell_w + margin)
        y = margin + (i // cols) * (cell_h + label_h + margin)
        bx = x + (cell_w - thumb.width) // 2
        by = y + (cell_h - thumb.height) // 2
        sheet.paste(thumb, (bx, by))
        draw.rectangle([x, y, x + cell_w, y + cell_h], outline="black", width=2)
        draw.text((x + 6, y + cell_h + 4), f"({chr(97 + i)})", fill="black")
    sheet.save(out_path, quality=90)
    return out_path


def insert_paragraph_after(paragraph: Paragraph, text: str = "", style_name: str | None = None) -> Paragraph:
    new_p = OxmlElement("w:p")
    paragraph._p.addnext(new_p)
    para = Paragraph(new_p, paragraph._parent)
    if style_name:
        para.style = style_name
    if text:
        para.add_run(text)
    return para


def insert_figure_block(paragraph: Paragraph, image_path: Path, caption: str, width_inches: float) -> Paragraph:
    fig_style = "Captioned Figure" if "Captioned Figure" in [s.name for s in paragraph.part.document.styles] else None
    cap_style = "Image Caption" if "Image Caption" in [s.name for s in paragraph.part.document.styles] else None

    fig_para = insert_paragraph_after(paragraph, style_name=fig_style)
    fig_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    fig_para.paragraph_format.space_before = Pt(2)
    fig_para.paragraph_format.space_after = Pt(1)
    run = fig_para.add_run()
    run.add_picture(str(image_path), width=Inches(width_inches))

    cap_para = insert_paragraph_after(fig_para, caption, style_name=cap_style)
    cap_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap_para.paragraph_format.space_before = Pt(0)
    cap_para.paragraph_format.space_after = Pt(1)
    for run in cap_para.runs:
        set_run_font(run, 6.5)
    return cap_para


def compact_document(doc: Document) -> None:
    for section in doc.sections:
        section.page_width = Inches(8.27)
        section.page_height = Inches(11.69)
        section.top_margin = Inches(0.3)
        section.bottom_margin = Inches(0.35)
        section.left_margin = Inches(0.32)
        section.right_margin = Inches(0.32)
        section.header_distance = Inches(0.2)
        section.footer_distance = Inches(0.2)

    styles = doc.styles
    for name in ("Normal", "Body Text", "First Paragraph", "List Paragraph"):
        if name in styles:
            set_style_font(styles[name], 7.2)
            pf = styles[name].paragraph_format
            pf.space_before = Pt(0)
            pf.space_after = Pt(0)
            pf.line_spacing = 0.92
            pf.first_line_indent = Inches(0.08 if name != "First Paragraph" else 0)
    if "Heading 1" in styles:
        set_style_font(styles["Heading 1"], 12.5, bold=True)
        styles["Heading 1"].paragraph_format.space_after = Pt(3)
    if "Heading 2" in styles:
        set_style_font(styles["Heading 2"], 7.8, bold=True)
        styles["Heading 2"].paragraph_format.space_before = Pt(2)
        styles["Heading 2"].paragraph_format.space_after = Pt(1)
    if "Heading 3" in styles:
        set_style_font(styles["Heading 3"], 7.2, bold=True)
        styles["Heading 3"].paragraph_format.space_before = Pt(1)
        styles["Heading 3"].paragraph_format.space_after = Pt(0)
    if "Image Caption" in styles:
        set_style_font(styles["Image Caption"], 6.5)
    if "Source Code" in styles:
        set_style_font(styles["Source Code"], 5.8, font_name="Courier New")

    for idx, para in enumerate(doc.paragraphs):
        text = " ".join(para.text.split())
        pf = para.paragraph_format
        pf.space_before = Pt(0)
        pf.space_after = Pt(0)
        pf.line_spacing = 0.92

        for run in para.runs:
            set_run_font(run, 7.2)

        if idx == 0:
            para.alignment = WD_ALIGN_PARAGRAPH.CENTER
            pf.space_after = Pt(2)
            for run in para.runs:
                set_run_font(run, 12.5, bold=True)
        elif idx in (2, 3, 4, 5):
            para.alignment = WD_ALIGN_PARAGRAPH.CENTER
            for run in para.runs:
                set_run_font(run, 7.2)
        elif text == "Abstract":
            para.alignment = WD_ALIGN_PARAGRAPH.CENTER
            for run in para.runs:
                set_run_font(run, 8.2, bold=True)
        elif text.startswith("Keywords:"):
            for run in para.runs[:3]:
                set_run_font(run, 7.0, bold=True)
        elif "Author for Correspondence" in text:
            for run in para.runs:
                set_run_font(run, 6.7, italic=("Author for Correspondence" in run.text), bold=("Author for Correspondence" in run.text))
        elif text == "References":
            para.alignment = WD_ALIGN_PARAGRAPH.LEFT
            pf.space_before = Pt(1)
            for run in para.runs:
                set_run_font(run, 7.5, bold=True)
        elif text.startswith("["):
            pf.first_line_indent = Inches(-0.12)
            pf.left_indent = Inches(0.12)
            pf.line_spacing = 0.88
            for run in para.runs:
                set_run_font(run, 5.8)
        elif text.startswith("Table "):
            para.alignment = WD_ALIGN_PARAGRAPH.CENTER
            for run in para.runs:
                set_run_font(run, 6.5, bold=True)
        elif para.style.name == "Image Caption":
            para.alignment = WD_ALIGN_PARAGRAPH.CENTER
            for run in para.runs:
                set_run_font(run, 6.5)
        elif text:
            if para.style.name in {"Body Text", "First Paragraph", "Normal"}:
                para.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

    # Remove excess blank paragraphs that waste space.
    for para in list(doc.paragraphs):
        if not para.text.strip():
            style = para.style.name
            if style in {"Normal", "Body Text", "First Paragraph"}:
                p = para._element
                p.getparent().remove(p)

    for table in doc.tables:
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        table.autofit = True
        for r_idx, row in enumerate(table.rows):
            for cell in row.cells:
                cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
                for para in cell.paragraphs:
                    para.paragraph_format.space_before = Pt(0)
                    para.paragraph_format.space_after = Pt(0)
                    para.paragraph_format.line_spacing = 0.9
                    for run in para.runs:
                        set_run_font(run, 5.6, bold=(r_idx == 0))


def main() -> None:
    ui_group = build_panel_image(
        "july_ui_group_compact.jpg",
        JULY_IMAGES[:5],
        cols=2,
    )
    output_group = build_panel_image(
        "july_output_group_compact.jpg",
        JULY_IMAGES[5:],
        cols=2,
    )

    doc = Document(str(SOURCE_DOC))
    compact_document(doc)

    # Insert new grouped images at relevant sections in the clean source doc.
    p1 = doc.paragraphs[58]
    p2 = doc.paragraphs[156]

    insert_figure_block(
        p1,
        ui_group,
        "Fig. UI-1. Representative application and monitoring interface screens.",
        3.05,
    )
    insert_figure_block(
        p2,
        output_group,
        "Fig. UI-2. Representative output, analytics, and result screens.",
        3.05,
    )

    if len(doc.sections) == 1:
        doc.add_section(WD_SECTION_START.CONTINUOUS)
    if OUTPUT_DOC.exists():
        OUTPUT_DOC.unlink()
    doc.save(str(OUTPUT_DOC))
    print(OUTPUT_DOC)


if __name__ == "__main__":
    main()
