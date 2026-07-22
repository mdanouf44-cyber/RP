from docx import Document
from pathlib import Path
p = Path(r'C:\Users\MOHAMMAD ANOUF SAANI\Desktop\Carousels\AI_Construction_Monitoring_Delay_Prediction_Paper_With_UI_and_Output_Images.docx')
doc = Document(str(p))
print('paragraphs', len(doc.paragraphs), 'tables', len(doc.tables), 'inline_shapes', len(doc.inline_shapes))
for i, par in enumerate(doc.paragraphs):
    txt = ' '.join(par.text.split())
    if txt in {'Mobile Application Interfaces','System and Monitoring Screens','Representative Output Screens'}:
        print('caption', i, txt)
        for j in range(max(0, i-2), min(len(doc.paragraphs), i+3)):
            print(' ', j, doc.paragraphs[j].style.name, ' '.join(doc.paragraphs[j].text.split())[:140])
