from pathlib import Path
from docx import Document
from docx.text.paragraph import Paragraph
from docx.oxml import OxmlElement
from docx.shared import Inches, Pt

root = Path(r'C:\Users\MOHAMMAD ANOUF SAANI\Desktop\Carousels')
src = root / 'AI_Construction_Monitoring_Delay_Prediction_Paper_Ref_Formatted_BlankPageRemoved.docx'
out = root / 'AI_Construction_Monitoring_Delay_Prediction_Paper_With_UI_and_Output_Images.docx'

doc = Document(str(src))

# Build compact in-column figure groups if they do not already exist.
from PIL import Image, ImageOps, ImageDraw
compact_groups = {
    'ui_mobile_group_compact.jpg': [
        'WhatsApp Image 2026-06-29 at 4.24.32 PM (1).jpeg',
        'WhatsApp Image 2026-06-29 at 4.24.33 PM.jpeg',
        'WhatsApp Image 2026-06-29 at 4.24.33 PM (1).jpeg',
        'WhatsApp Image 2026-06-29 at 4.30.17 PM.jpeg',
    ],
    'ui_system_group_compact.jpg': [
        'WhatsApp Image 2026-06-29 at 4.24.32 PM.jpeg',
        'WhatsApp Image 2026-06-29 at 4.24.33 PM (2).jpeg',
        'WhatsApp Image 2026-06-29 at 4.30.19 PM.jpeg',
        'WhatsApp Image 2026-06-29 at 4.32.24 PM (1).jpeg',
    ],
    'output_group_compact.jpg': [
        'WhatsApp Image 2026-06-29 at 4.24.34 PM.jpeg',
        'WhatsApp Image 2026-06-29 at 4.32.24 PM.jpeg',
        'WhatsApp Image 2026-06-29 at 4.33.04 PM.jpeg',
    ],
}
for out_name, names in compact_groups.items():
    out_path = root / out_name
    if out_path.exists():
        continue
    imgs = [Image.open(root / n).convert('RGB') for n in names]
    cols = 2 if len(imgs) > 1 else 1
    rows = (len(imgs) + cols - 1) // cols
    cell_w, cell_h, margin, label_h = 520, 340, 18, 32
    sheet = Image.new('RGB', (cols * (cell_w + margin) + margin, rows * (cell_h + label_h + margin) + margin), 'white')
    draw = ImageDraw.Draw(sheet)
    for i, img in enumerate(imgs):
        thumb = ImageOps.contain(img, (cell_w, cell_h))
        x = margin + (i % cols) * (cell_w + margin)
        y = margin + (i // cols) * (cell_h + label_h + margin)
        bx = x + (cell_w - thumb.width) // 2
        by = y + (cell_h - thumb.height) // 2
        sheet.paste(thumb, (bx, by))
        draw.rectangle([x, y, x + cell_w, y + cell_h], outline='black', width=2)
        draw.text((x + 4, y + cell_h + 6), f'({chr(97+i)})', fill='black')
    sheet.save(out_path, quality=92)


def insert_paragraph_after(paragraph, text='', style=None):
    new_p = OxmlElement('w:p')
    paragraph._p.addnext(new_p)
    new_para = Paragraph(new_p, paragraph._parent)
    if style:
        new_para.style = style
    if text:
        new_para.add_run(text)
    return new_para


def insert_figure_after(paragraph, image_path, caption_text, note_text):
    fig_para = insert_paragraph_after(paragraph, style='Captioned Figure' if 'Captioned Figure' in [s.name for s in doc.styles] else None)
    fig_para.alignment = 1
    run = fig_para.add_run()
    run.add_picture(str(image_path), width=Inches(3.15))

    cap_para = insert_paragraph_after(fig_para, caption_text, style='Image Caption' if 'Image Caption' in [s.name for s in doc.styles] else None)
    cap_para.alignment = 1
    for r in cap_para.runs:
        r.font.name = 'Times New Roman'
        r.font.size = Pt(9)

    note_para = insert_paragraph_after(cap_para, note_text, style='Body Text' if 'Body Text' in [s.name for s in doc.styles] else None)
    note_para.paragraph_format.space_before = Pt(0)
    note_para.paragraph_format.space_after = Pt(0)
    return note_para

# Re-read indices from current document structure
paras = doc.paragraphs
p_58 = paras[58]
p_87 = paras[87]
p_159 = paras[159]

n1 = insert_figure_after(
    p_58,
    root / 'ui_mobile_group_compact.jpg',
    'Mobile Application Interfaces',
    'Representative mobile application screens used in the data-collection layer for task reporting, image submission, and field-side project monitoring.'
)

n2 = insert_figure_after(
    p_87,
    root / 'ui_system_group_compact.jpg',
    'System and Monitoring Screens',
    'Representative interface-level views of the integrated monitoring workflow, showing the operational screens used to capture and review progress information.'
)

n3 = insert_figure_after(
    p_159,
    root / 'output_group_compact.jpg',
    'Representative Output Screens',
    'Representative analytical and system-output views that complement the quantitative evaluation results reported in this section.'
)

# Harmonize inserted note paragraphs.
for para in (n1, n2, n3):
    para.paragraph_format.left_indent = Inches(0.118)
    para.paragraph_format.first_line_indent = Inches(0)
    para.paragraph_format.line_spacing = 1.08
    for run in para.runs:
        run.font.name = 'Times New Roman'
        run.font.size = Pt(11)

if out.exists():
    out.unlink()
doc.save(str(out))
print(out)
