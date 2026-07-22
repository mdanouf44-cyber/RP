from docx import Document
from pathlib import Path
p = Path(r'C:\Users\MOHAMMAD ANOUF SAANI\Desktop\Carousels\AI_Construction_Monitoring_Delay_Prediction_Paper_Ref_Formatted_BlankPageRemoved.docx')
doc = Document(str(p))
for start in (55,81,149,153,165):
    print('--- around', start)
    for i in range(start, min(start+8, len(doc.paragraphs))):
        txt = ' '.join(doc.paragraphs[i].text.split())
        print(i, doc.paragraphs[i].style.name, txt[:180])
