from pathlib import Path
from PIL import Image, ImageOps
chars = ' .:-=+*#%@'
root = Path(r'C:\Users\MOHAMMAD ANOUF SAANI\Desktop\Carousels')
for p in sorted(root.glob('WhatsApp Image 2026-07-16*.jpeg')):
    img = Image.open(p).convert('L')
    img = ImageOps.autocontrast(img)
    w,h = img.size
    new_w = 60
    new_h = max(12, int(h / w * new_w * 0.35))
    img = img.resize((new_w, new_h))
    print('\nFILE:', p.name, f'({w}x{h})')
    for y in range(new_h):
        row = ''
        for x in range(new_w):
            v = img.getpixel((x,y))
            row += chars[v * (len(chars)-1) // 255]
        print(row)
