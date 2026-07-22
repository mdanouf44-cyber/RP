from pathlib import Path
root = Path(r'C:\Users\MOHAMMAD ANOUF SAANI\Desktop\Carousels')
for p in sorted(root.glob('WhatsApp Image 2026-07-16*.jpeg')):
    print(p.name)
