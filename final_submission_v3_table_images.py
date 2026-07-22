from pathlib import Path

from docx import Document
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Inches, Pt


ROOT = Path(r"C:\Users\MOHAMMAD ANOUF SAANI\Desktop\Carousels")
SRC = ROOT / "AI_Construction_Monitoring_Delay_Prediction_Paper_FINAL_Submission_v2.docx"
OUT = ROOT / "AI_Construction_Monitoring_Delay_Prediction_Paper_FINAL_Submission_v3.docx"


def set_run_font(run, size=11, *, bold=None, font_name="Times New Roman"):
    run.font.name = font_name
    run._element.rPr.rFonts.set(qn("w:ascii"), font_name)
    run._element.rPr.rFonts.set(qn("w:hAnsi"), font_name)
    run.font.size = Pt(size)
    if bold is not None:
        run.font.bold = bold


def style_table(table):
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = True
    for r_idx, row in enumerate(table.rows):
        for cell in row.cells:
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            for p in cell.paragraphs:
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
                p.paragraph_format.space_before = Pt(0)
                p.paragraph_format.space_after = Pt(0)
                p.paragraph_format.line_spacing = 0.9
                for run in p.runs:
                    set_run_font(run, 11, bold=(r_idx == 0))


def replace_crushed_comparison_table(doc):
    old = None
    for table in doc.tables:
        if len(table.columns) == 5 and len(table.rows) >= 8:
            old = table
            break
    if old is None:
        return

    new = doc.add_table(rows=1, cols=2)
    new.style = old.style
    new.rows[0].cells[0].text = "Dimension"
    new.rows[0].cells[1].text = "Readable Comparative Summary"
    rows = [
        ("Primary focus", "Existing systems usually isolate monitoring, tracking, or prediction. The proposed system combines real-time progress monitoring with delay prediction."),
        ("Hardware", "The prototype uses a laptop Bluetooth interface and worker smartphones, avoiding costly fixed BLE beacons or RFID infrastructure."),
        ("Real-time data", "Mobile reports, Bluetooth presence logs, issue reports, task completion, and uploaded site evidence are fused into one pipeline."),
        ("Machine learning", "XGBoost with SMOTE handles imbalanced delay data and outperforms Random Forest and the majority-class baseline."),
        ("Feature evidence", "Worker absence rate, rolling issue frequency, task completion variance, and photo-upload gap provide interpretable risk signals."),
        ("Deployment profile", "The low-cost design is practical for small and medium construction sites where high-infrastructure monitoring is difficult."),
    ]
    for left, right in rows:
        cells = new.add_row().cells
        cells[0].text = left
        cells[1].text = right
    style_table(new)

    old._tbl.addprevious(new._tbl)
    old._tbl.getparent().remove(old._tbl)


def adjust_images_and_spacing(doc):
    for section in doc.sections:
        section.top_margin = Inches(0.2)
        section.bottom_margin = Inches(0.2)
        section.left_margin = Inches(0.2)
        section.right_margin = Inches(0.2)

    for idx, shape in enumerate(doc.inline_shapes):
        if idx <= 4:
            target = Inches(2.05)
        elif idx in (5, 6, 7, 8):
            target = Inches(2.35)
        else:
            target = Inches(2.05)
        ratio = float(shape.height) / float(shape.width)
        shape.width = target
        shape.height = int(target * ratio)

    for p in doc.paragraphs:
        text = " ".join(p.text.split())
        if text.startswith("Fig.") or p.style.name == "Image Caption":
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(1)
            p.paragraph_format.space_after = Pt(2)
            for run in p.runs:
                set_run_font(run, 8)
        elif text.startswith("Table 6:"):
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(2)
            for run in p.runs:
                set_run_font(run, 11, bold=True)
        elif p.style.name == "Source Code" or text.startswith("Algorithm "):
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            for run in p.runs:
                set_run_font(run, 11, font_name="Courier New" if p.style.name == "Source Code" else "Times New Roman")


def main():
    doc = Document(str(SRC))
    replace_crushed_comparison_table(doc)
    adjust_images_and_spacing(doc)
    if OUT.exists():
        OUT.unlink()
    doc.save(str(OUT))
    print(OUT)


if __name__ == "__main__":
    main()
