from docx import Document
from pathlib import Path
p = Path(r'C:\Users\MOHAMMAD ANOUF SAANI\Desktop\Carousels\AI_Construction_Monitoring_Delay_Prediction_Paper_8Pages_11pt_SeparateImages_Final.docx')
doc = Document(str(p))
print('paragraphs', len(doc.paragraphs), 'tables', len(doc.tables), 'inline_shapes', len(doc.inline_shapes), 'sections', len(doc.sections))
for i, par in enumerate(doc.paragraphs[:14]):
    txt = ' '.join(par.text.split())
    print(i, par.style.name, txt[:120])
print('source_code_alignments', [(i, p.alignment) for i,p in enumerate(doc.paragraphs) if p.style.name == 'Source Code'])
