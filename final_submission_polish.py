from pathlib import Path

from docx import Document
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt
from docx.text.paragraph import Paragraph


ROOT = Path(r"C:\Users\MOHAMMAD ANOUF SAANI\Desktop\Carousels")
SRC = ROOT / "AI_Construction_Monitoring_Delay_Prediction_Paper_8Pages_11pt_SeparateImages_Final.docx"
OUT = ROOT / "AI_Construction_Monitoring_Delay_Prediction_Paper_FINAL_Submission.docx"


def set_run_font(run, size, *, bold=None, italic=None, font_name="Times New Roman"):
    run.font.name = font_name
    run._element.rPr.rFonts.set(qn("w:ascii"), font_name)
    run._element.rPr.rFonts.set(qn("w:hAnsi"), font_name)
    run.font.size = Pt(size)
    if bold is not None:
        run.font.bold = bold
    if italic is not None:
        run.font.italic = italic


def paragraph_text(paragraph):
    return " ".join(paragraph.text.split())


def clear_and_set(paragraph, text, *, size=11, bold=None, italic=None, style=None):
    paragraph.clear()
    if style:
        paragraph.style = style
    run = paragraph.add_run(text)
    set_run_font(run, size, bold=bold, italic=italic)


def remove_element(element):
    parent = element.getparent()
    if parent is not None:
        parent.remove(element)


def remove_paragraph(paragraph):
    remove_element(paragraph._element)


def insert_after(paragraph, text="", style=None):
    new_p = OxmlElement("w:p")
    paragraph._p.addnext(new_p)
    out = Paragraph(new_p, paragraph._parent)
    if style:
        out.style = style
    if text:
        out.add_run(text)
    return out


def paragraph_index(doc, prefix):
    for idx, paragraph in enumerate(doc.paragraphs):
        if paragraph_text(paragraph).startswith(prefix):
            return idx
    return None


def remove_paragraph_range(doc, start_prefix, end_prefix, *, keep_start=False, keep_end=True):
    start = paragraph_index(doc, start_prefix)
    end = paragraph_index(doc, end_prefix)
    if start is None or end is None or end <= start:
        return
    first = start + (1 if keep_start else 0)
    last = end if keep_end else end + 1
    for paragraph in list(doc.paragraphs[first:last]):
        remove_paragraph(paragraph)


def remove_table_after_caption(doc, caption_prefix):
    body = doc.element.body
    children = list(body)
    for i, child in enumerate(children):
        if child.tag == qn("w:p"):
            text = "".join(t.text or "" for t in child.findall(".//w:t", child.nsmap))
            text = " ".join(text.split())
            if text.startswith(caption_prefix):
                for candidate in children[i + 1 :]:
                    if candidate.tag == qn("w:tbl"):
                        remove_element(candidate)
                        return


def remove_paragraphs_starting(doc, prefixes):
    for paragraph in list(doc.paragraphs):
        text = paragraph_text(paragraph)
        if any(text.startswith(prefix) for prefix in prefixes):
            remove_paragraph(paragraph)


def style_all(doc):
    for section in doc.sections:
        section.page_width = Inches(8.27)
        section.page_height = Inches(11.69)
        section.top_margin = Inches(0.18)
        section.bottom_margin = Inches(0.18)
        section.left_margin = Inches(0.18)
        section.right_margin = Inches(0.18)
        section.header_distance = Inches(0.08)
        section.footer_distance = Inches(0.08)

    for paragraph in doc.paragraphs:
        text = paragraph_text(paragraph)
        pf = paragraph.paragraph_format
        pf.space_before = Pt(0)
        pf.space_after = Pt(0)
        pf.line_spacing = 0.78
        if text:
            paragraph.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

        if paragraph.style.name == "Source Code" or text.startswith("Algorithm "):
            paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT
            pf.left_indent = Inches(0.04)
            pf.first_line_indent = Inches(0)
            pf.line_spacing = 0.76
            for run in paragraph.runs:
                set_run_font(run, 11, font_name="Courier New" if paragraph.style.name == "Source Code" else "Times New Roman", bold=text.startswith("Algorithm "))
        elif text.startswith("["):
            paragraph.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            pf.left_indent = Inches(0.12)
            pf.first_line_indent = Inches(-0.12)
            pf.line_spacing = 0.72
            for run in paragraph.runs:
                set_run_font(run, 11)
        elif text.startswith("Table "):
            paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
            for run in paragraph.runs:
                set_run_font(run, 11, bold=True)
        elif paragraph.style.name == "Image Caption" or text.startswith("Fig."):
            paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
            pf.line_spacing = 0.76
            for run in paragraph.runs:
                set_run_font(run, 8)
        elif paragraph.style.name.startswith("Heading"):
            paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT if paragraph.style.name != "Heading 1" else WD_ALIGN_PARAGRAPH.CENTER
            pf.space_before = Pt(1)
            pf.space_after = Pt(0)
            for run in paragraph.runs:
                set_run_font(run, 11 if paragraph.style.name != "Heading 1" else 13, bold=True)
        elif text == "Abstract":
            paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
            for run in paragraph.runs:
                set_run_font(run, 11, bold=True)
        elif text.startswith("Keywords:") or "Author for Correspondence" in text:
            paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT
            for run in paragraph.runs:
                set_run_font(run, 11)
        elif text:
            for run in paragraph.runs:
                set_run_font(run, 11)

    for table in doc.tables:
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        table.autofit = True
        for row_idx, row in enumerate(table.rows):
            for cell in row.cells:
                cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
                for paragraph in cell.paragraphs:
                    paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT
                    paragraph.paragraph_format.space_before = Pt(0)
                    paragraph.paragraph_format.space_after = Pt(0)
                    paragraph.paragraph_format.line_spacing = 0.72
                    for run in paragraph.runs:
                        set_run_font(run, 11, bold=(row_idx == 0))


def resize_images(doc):
    # Order: five UI screenshots, architecture, result charts, five output screenshots.
    for idx, shape in enumerate(doc.inline_shapes):
        if idx <= 4:
            target = Inches(1.62)
        elif idx in (5, 6, 7, 8):
            target = Inches(2.15)
        else:
            target = Inches(1.62)
        ratio = float(shape.height) / float(shape.width)
        shape.width = target
        shape.height = int(target * ratio)


def main():
    doc = Document(str(SRC))

    # Condense literature review.
    idx = paragraph_index(doc, "2.1 Overview")
    if idx is not None and idx + 1 < len(doc.paragraphs):
        clear_and_set(
            doc.paragraphs[idx + 1],
            "Recent studies show that IoT sensing, BLE-based proximity tracking, BIM-IoT integration, and machine learning can improve construction monitoring and risk forecasting. However, most systems address either real-time site visibility or delay prediction in isolation, often requiring dedicated infrastructure or lacking deployable decision support for small and medium construction projects.",
        )
    remove_table_after_caption(doc, "Table 1:")
    remove_paragraph_range(doc, "Table 1:", "3 Research Gap", keep_start=False, keep_end=True)

    # Replace verbose mathematical derivation with a concise model summary.
    math_idx = paragraph_index(doc, "6 Mathematical Model")
    if math_idx is not None:
        clear_and_set(doc.paragraphs[math_idx], "6 Mathematical Model", bold=True, style="Heading 2")
        insert_after(
            doc.paragraphs[math_idx],
            "The mathematical model combines RSSI thresholding for worker presence detection with supervised binary classification for delay prediction. RSSI readings below the calibrated threshold indicate out-of-zone movement, while engineered features such as worker absence rate, issue frequency, task variance, and photo-upload gap are passed to an XGBoost classifier that estimates delay risk for the following week.",
            style="First Paragraph",
        )
        remove_paragraph_range(doc, "6 Mathematical Model", "7 Algorithms", keep_start=True, keep_end=True)

    # Replace long pseudocode blocks with short readable snippets.
    alg_idx = paragraph_index(doc, "7 Algorithms")
    if alg_idx is not None:
        clear_and_set(doc.paragraphs[alg_idx], "7 Algorithms", bold=True, style="Heading 2")
        p = insert_after(doc.paragraphs[alg_idx], "Algorithm 1: Bluetooth RSSI Zone Detection", style="Body Text")
        p = insert_after(p, "scan device -> compare RSSI threshold -> debounce state -> trigger alert -> log event", style="Source Code")
        p = insert_after(p, "Algorithm 2: Feature Generation", style="Body Text")
        p = insert_after(p, "merge daily reports + Bluetooth logs -> compute absence, issue, variance, photo-gap and lag features", style="Source Code")
        p = insert_after(p, "Algorithm 3: Delay Prediction", style="Body Text")
        insert_after(p, "train XGBoost with balanced samples -> evaluate metrics -> classify risk -> dispatch notification", style="Source Code")
        remove_paragraph_range(doc, "7.1 Bluetooth Zone Detection Algorithm", "8 Experimental Setup", keep_start=False, keep_end=True)

    # Condense comparison, limitations and future work.
    comp_idx = paragraph_index(doc, "10 Comparative Analysis")
    if comp_idx is not None:
        clear_and_set(doc.paragraphs[comp_idx], "10 Comparative Analysis", bold=True, style="Heading 2")
        insert_after(
            doc.paragraphs[comp_idx],
            "Compared with prior construction monitoring approaches, the proposed system is distinguished by combining low-cost Bluetooth presence sensing, mobile reporting, and delay prediction in one deployable workflow. The ablation results also support the central claim that worker absence rate and issue frequency are the strongest contributors to risk prediction.",
            style="First Paragraph",
        )
        remove_paragraph_range(doc, "10.1 Comparison with Existing Approaches", "11 Limitations", keep_start=False, keep_end=True)

    lim_idx = paragraph_index(doc, "11 Limitations")
    if lim_idx is not None:
        clear_and_set(doc.paragraphs[lim_idx], "11 Limitations and Future Work", bold=True, style="Heading 2")
        insert_after(
            doc.paragraphs[lim_idx],
            "The prototype is limited by RSSI variability, single-device monitoring per instance, and dependence on sufficient historical project data. Future work should extend multi-worker Bluetooth tracking, validate the model on live construction datasets, add SHAP-based explanations, and integrate BIM/ERP data for richer schedule intelligence.",
            style="First Paragraph",
        )
        remove_paragraph_range(doc, "Bluetooth Signal Variability.", "13 Conclusion", keep_start=False, keep_end=True)

    # Reduce reference list to the most relevant core references.
    keep_refs = 25
    for paragraph in list(doc.paragraphs):
        text = paragraph_text(paragraph)
        if text.startswith("["):
            try:
                ref_no = int(text.split("]", 1)[0].strip("["))
            except ValueError:
                continue
            if ref_no > keep_refs:
                remove_paragraph(paragraph)

    remove_paragraphs_starting(doc, ("Table 6:", "Table 7:"))
    resize_images(doc)
    style_all(doc)

    if OUT.exists():
        OUT.unlink()
    doc.save(str(OUT))
    print(OUT)


if __name__ == "__main__":
    main()
