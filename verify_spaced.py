from docx import Document
from pathlib import Path
p = Path(r'C:\Users\MOHAMMAD ANOUF SAANI\Desktop\Carousels\AI_Construction_Monitoring_Delay_Prediction_Paper_8Pages_Spaced.docx')
doc = Document(str(p))
for i, par in enumerate(doc.paragraphs[:15]):
    txt = ' '.join(par.text.split())
    pf = par.paragraph_format
    print(i, par.style.name, repr(txt[:100]), 'align', pf.alignment, 'before', pf.space_before, 'after', pf.space_after)
print('source code count', sum(1 for p in doc.paragraphs if p.style.name=='Source Code'))
