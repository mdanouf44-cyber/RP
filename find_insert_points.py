from docx import Document
from pathlib import Path
p = Path(r'C:\Users\MOHAMMAD ANOUF SAANI\Desktop\Carousels\AI_Construction_Monitoring_Delay_Prediction_Paper_Ref_Formatted_BlankPageRemoved.docx')
doc = Document(str(p))
for i, par in enumerate(doc.paragraphs):
    txt = ' '.join(par.text.split())
    if txt.startswith(('4.1','5 System Architecture','9.1','9.2','9.4')) or txt in {'4 Proposed Methodology','5 System Architecture','9 Results and Discussion'}:
        print(i, par.style.name, txt)
