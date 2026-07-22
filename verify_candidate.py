from docx import Document
from pathlib import Path
root = Path(r'C:\Users\MOHAMMAD ANOUF SAANI\Desktop\Carousels')
for p in root.glob('AI_Construction_Monitoring_Delay_Prediction_Paper_*NewImages*.docx'):
    doc = Document(str(p))
    print(p)
    print('paragraphs', len(doc.paragraphs), 'tables', len(doc.tables), 'inline_shapes', len(doc.inline_shapes), 'sections', len(doc.sections))
