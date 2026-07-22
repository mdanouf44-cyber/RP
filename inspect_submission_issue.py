from docx import Document
from pathlib import Path
from zipfile import ZipFile
from lxml import etree
from docx.oxml.ns import qn
p=Path(r'C:\Users\MOHAMMAD ANOUF SAANI\Desktop\Carousels\AI_Construction_Monitoring_Delay_Prediction_Paper_FINAL_Submission.docx')
doc=Document(str(p))
print('paragraphs',len(doc.paragraphs),'tables',len(doc.tables),'images',len(doc.inline_shapes),'sections',len(doc.sections))
for i,par in enumerate(doc.paragraphs[:35]):
    print(i,par.style.name,repr(' '.join(par.text.split())[:130]))
for ti,t in enumerate(doc.tables):
    head=' | '.join(' '.join(c.text.split())[:35] for c in t.rows[0].cells[:min(6,len(t.columns))]) if t.rows else ''
    print('TABLE',ti,'rows',len(t.rows),'cols',len(t.columns),'head',head)
with ZipFile(p) as zf:
    root=etree.fromstring(zf.read('word/document.xml'))
W='{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
body=root.find(f'{W}body')
for idx,child in enumerate(list(body)[:40]):
    if child.tag==qn('w:p'):
        txt=' '.join(''.join(t.text or '' for t in child.findall(f'.//{W}t')).split())
        sect=child.find(f'{W}pPr/{W}sectPr')
        if sect is not None:
            typ=sect.find(f'{W}type'); cols=sect.find(f'{W}cols')
            print('XML',idx,repr(txt[:80]),'SECT', typ.get(qn('w:val')) if typ is not None else None, cols.get(qn('w:num')) if cols is not None else None)
