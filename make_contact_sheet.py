from pathlib import Path
from PIL import Image, ImageOps, ImageDraw
root = Path(r'C:\Users\MOHAMMAD ANOUF SAANI\Desktop\Carousels')
files = sorted(root.glob('*.jpeg'))
thumb_w, thumb_h = 260, 180
margin = 20
label_h = 38
cols = 2
rows = (len(files) + cols - 1) // cols
sheet = Image.new('RGB', (cols * (thumb_w + margin) + margin, rows * (thumb_h + label_h + margin) + margin), 'white')
draw = ImageDraw.Draw(sheet)
for idx, path in enumerate(files):
    img = Image.open(path).convert('RGB')
    thumb = ImageOps.contain(img, (thumb_w, thumb_h))
    x = margin + (idx % cols) * (thumb_w + margin)
    y = margin + (idx // cols) * (thumb_h + label_h + margin)
    bx = x + (thumb_w - thumb.width) // 2
    by = y + (thumb_h - thumb.height) // 2
    sheet.paste(thumb, (bx, by))
    draw.rectangle([x, y, x + thumb_w, y + thumb_h], outline='black', width=1)
    label = path.name.replace('WhatsApp Image ', '').replace('.jpeg','')
    draw.text((x, y + thumb_h + 6), label[:34], fill='black')
out = root / 'image_contact_sheet.jpg'
sheet.save(out, quality=90)
print(out)
