from docx import Document
from pathlib import Path
p = Path(r'C:\Users\MOHAMMAD ANOUF SAANI\Desktop\Carousels\AI_Construction_Monitoring_Delay_Prediction_Paper_8Pages_NewImages.docx')
doc = Document(str(p))
for i, par in enumerate(doc.paragraphs):
    if par.style.name == 'Source Code':
        print(i, par.style.name, ' '.join(par.text.split())[:200])
