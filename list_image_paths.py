from pathlib import Path
root = Path(r'C:\Users\MOHAMMAD ANOUF SAANI\Desktop\Carousels')
for p in sorted(root.glob('*.jpeg')):
    print(p)
