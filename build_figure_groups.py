from pathlib import Path
from PIL import Image, ImageOps, ImageDraw
root = Path(r'C:\Users\MOHAMMAD ANOUF SAANI\Desktop\Carousels')

groups = {
    'ui_mobile_group_1.jpg': [
        'WhatsApp Image 2026-06-29 at 4.24.32 PM (1).jpeg',
        'WhatsApp Image 2026-06-29 at 4.24.33 PM.jpeg',
        'WhatsApp Image 2026-06-29 at 4.24.33 PM (1).jpeg',
        'WhatsApp Image 2026-06-29 at 4.30.17 PM.jpeg',
    ],
    'ui_system_group_2.jpg': [
        'WhatsApp Image 2026-06-29 at 4.24.32 PM.jpeg',
        'WhatsApp Image 2026-06-29 at 4.24.33 PM (2).jpeg',
        'WhatsApp Image 2026-06-29 at 4.30.19 PM.jpeg',
        'WhatsApp Image 2026-06-29 at 4.32.24 PM (1).jpeg',
    ],
    'output_group_3.jpg': [
        'WhatsApp Image 2026-06-29 at 4.24.34 PM.jpeg',
        'WhatsApp Image 2026-06-29 at 4.32.24 PM.jpeg',
        'WhatsApp Image 2026-06-29 at 4.33.04 PM.jpeg',
    ],
}

for out_name, names in groups.items():
    paths = [root / n for n in names]
    images = [Image.open(p).convert('RGB') for p in paths]
    cols = 2 if len(images) > 2 else len(images)
    rows = (len(images) + cols - 1) // cols
    cell_w, cell_h = 900, 620
    margin, label_h = 30, 55
    sheet = Image.new('RGB', (cols*(cell_w+margin)+margin, rows*(cell_h+label_h+margin)+margin), 'white')
    draw = ImageDraw.Draw(sheet)
    for i, img in enumerate(images):
        thumb = ImageOps.contain(img, (cell_w, cell_h))
        x = margin + (i % cols) * (cell_w + margin)
        y = margin + (i // cols) * (cell_h + label_h + margin)
        bx = x + (cell_w - thumb.width)//2
        by = y + (cell_h - thumb.height)//2
        sheet.paste(thumb, (bx, by))
        draw.rectangle([x, y, x+cell_w, y+cell_h], outline='black', width=2)
        label = f'({chr(97+i)})'
        draw.text((x, y+cell_h+12), label, fill='black')
    out = root / out_name
    sheet.save(out, quality=92)
    print(out)
