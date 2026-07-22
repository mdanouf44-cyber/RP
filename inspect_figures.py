from docx import Document
from pathlib import Path
p=Path(r'C:\Users\MOHAMMAD ANOUF SAANI\Desktop\Carousels\AI_Construction_Monitoring_Delay_Prediction_Paper_8Pages_11pt_SeparateImages_Final.docx')
doc=Document(str(p))
print('inline shapes', len(doc.inline_shapes))
for i,s in enumerate(doc.inline_shapes):
    print(i, s.width, s.height)
for i,p in enumerate(doc.paragraphs):
    t=' '.join(p.text.split())
    if t.startswith('Fig') or p.style.name=='Image Caption':
        print('cap', i, t[:120].encode('ascii','ignore').decode())
