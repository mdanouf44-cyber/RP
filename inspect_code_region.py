from docx import Document
from pathlib import Path
p = Path(r'C:\Users\MOHAMMAD ANOUF SAANI\Desktop\Carousels\AI_Construction_Monitoring_Delay_Prediction_Paper_8Pages_NewImages.docx')
doc = Document(str(p))
for i in range(80, 130):
    if i < len(doc.paragraphs):
        par = doc.paragraphs[i]
        txt = ' '.join(par.text.split())
        if txt:
            print(i, par.style.name, txt[:180])
