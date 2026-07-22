from pathlib import Path
from PIL import Image
root = Path(r'C:\Users\MOHAMMAD ANOUF SAANI\Desktop\Carousels')
for p in sorted(root.glob('WhatsApp Image 2026-07-16*.jpeg')):
    with Image.open(p) as img:
        print(f'{p.name}\t{img.size[0]}x{img.size[1]}\t{img.mode}')
