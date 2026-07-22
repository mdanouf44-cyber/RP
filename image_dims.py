from pathlib import Path
from PIL import Image
root = Path(r'C:\Users\MOHAMMAD ANOUF SAANI\Desktop\Carousels')
for p in sorted(root.glob('*.jpeg')):
    try:
        with Image.open(p) as img:
            print(f'{p.name}\t{img.size[0]}x{img.size[1]}\t{img.mode}')
    except Exception as e:
        print(f'{p.name}\tERROR\t{e}')
