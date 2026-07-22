from docx import Document
from collections import Counter
from pathlib import Path
p = Path(r'C:\Users\MOHAMMAD ANOUF SAANI\Desktop\Carousels\AI_Construction_Monitoring_Delay_Prediction_Paper_8Pages_NewImages.docx')
doc = Document(str(p))
print('styles', Counter(par.style.name for par in doc.paragraphs if par.text.strip()).most_common(10))
for i, par in enumerate(doc.paragraphs[:40]):
    txt = ' '.join(par.text.split())
    pf = par.paragraph_format
    print(i, par.style.name, repr(txt[:120]), 'align', pf.alignment, 'before', pf.space_before, 'after', pf.space_after, 'line', pf.line_spacing)
