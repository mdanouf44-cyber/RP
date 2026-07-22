from docx import Document
from pathlib import Path
p=Path(r'C:\Users\MOHAMMAD ANOUF SAANI\Desktop\Carousels\AI_Construction_Monitoring_Delay_Prediction_Paper_8Pages_11pt_SeparateImages_Final.docx')
doc=Document(str(p))
for i,p in enumerate(doc.paragraphs):
    t=' '.join(p.text.split())
    if t:
        if p.style.name.startswith('Heading') or t in ('Abstract','References') or t.startswith('Table ') or t.startswith('Fig.') or p.style.name=='Source Code':
            print(f'{i}\t{p.style.name}\t{t[:160]}')
print('tables', len(doc.tables), 'images', len(doc.inline_shapes), 'paragraphs', len(doc.paragraphs))
for ti,tbl in enumerate(doc.tables):
    print('TABLE',ti,'rows',len(tbl.rows),'cols',len(tbl.columns), 'head', ' | '.join(c.text[:30].replace('\n',' ') for c in tbl.rows[0].cells[:4]))
