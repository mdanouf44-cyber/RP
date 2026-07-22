from docx import Document
from pathlib import Path
p=Path(r'C:\Users\MOHAMMAD ANOUF SAANI\Desktop\Carousels\AI_Construction_Monitoring_Delay_Prediction_Paper_FINAL_Submission.docx')
doc=Document(str(p))
print('paragraphs', len(doc.paragraphs), 'tables', len(doc.tables), 'inline_shapes', len(doc.inline_shapes), 'sections', len(doc.sections))
for i,p in enumerate(doc.paragraphs):
    t=' '.join(p.text.split())
    if i < 16 or t in ('References','11 Limitations and Future Work') or t.startswith('Fig. UI') or p.style.name=='Source Code':
        print(i, p.style.name, t[:140].encode('ascii','ignore').decode())
print('ref count', sum(1 for p in doc.paragraphs if ' '.join(p.text.split()).startswith('[')))
for i,s in enumerate(doc.inline_shapes):
    print('shape', i, s.width, s.height)
