from pathlib import Path
import json,sys,win32com.client as com,zipfile,fitz,traceback
from lxml import etree as ET
D=Path(__file__).resolve().parent;R=D.parents[1]/'Figure_sources'
out=D/'Visio_previews';out.mkdir(exist_ok=True)
app=com.DispatchEx('Visio.InvisibleApp')
app.AlertResponse=1
try:
 for i in map(int,sys.argv[1:] or [8,9,1,4,2,3,5,6,7]):
  tag=f'Fig{i:02}'; f=R/tag/(tag+'.vsdx')
  with zipfile.ZipFile(f) as z:
   assert not z.testzip()
   t=ET.fromstring(z.read('visio/pages/page1.xml'))
   count=len(t.findall('.//{*}Shape'));texts=len(t.findall('.//{*}Text'));pictures=len(t.findall('.//{*}ForeignData'))
  doc=app.Documents.OpenEx(str(f),2|8|64|128)
  try:
   pg=doc.Pages.Item(1);print(tag,count,texts,pg.Shapes.Count,flush=True)
   assert doc.Pages.Count==1 and pg.Shapes.Count==count
   dst=out/(tag+'.pdf')
   doc.ExportAsFixedFormat(1,str(dst),1,0,1,1,False,False,False,False,True)
   with fitz.open(dst) as z:
    assert len(z)==1
    z[0].get_pixmap(matrix=fitz.Matrix(2,2)).save(out/(tag+'.png'))
   (out/(tag+'.json')).write_text(json.dumps(dict(Visio_opened=True,pages=1,shapes=count,texts=texts,pictures=pictures),indent=1))
  finally:doc.Close()
finally:app.Quit()
