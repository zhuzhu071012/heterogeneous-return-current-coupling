import sys,zipfile,win32com.client as com,re,os
from pathlib import Path
from lxml import etree as ET
D=Path(__file__).resolve().parent
def dct(f):
 with zipfile.ZipFile(f) as z:return {k:z.read(k) for k in z.namelist()}
a=dct(D/'template.vsdx');b=dct(D.parent/'Fig08/Fig08.vsdx')
k='visio/pages/page1.xml'
co='[Content_Types].xml'
pg='visio/pages/pages.xml'
wi='visio/windows.xml'
app=com.DispatchEx('Visio.InvisibleApp')
app.AlertResponse=1
def test(desc,d):
 f=D/'probeV.vsdx'
 with zipfile.ZipFile(f,'w',zipfile.ZIP_DEFLATED) as z:
  for n,v in d.items():z.writestr(n,v)
 try:
  doc=app.Documents.OpenEx(str(f),2|8|64|128)
  print('pass',desc,doc.Pages.Item(1).Shapes.Count,flush=True)
  doc.Close()
 except Exception as ex: print('FAIL',desc,ex.excepinfo[-1],flush=True)
try:
 ar='_rels/.rels';pr='visio/pages/_rels/page1.xml.rels';th='docProps/thumbnail.emf';png=b'<Default Extension="png" ContentType="image/png"/>'
 alt=b[co].replace(png,b'').replace(b'<Override PartName="/visio/document.xml"',png+b'<Override PartName="/visio/document.xml"')
 test('types',{**a,co:b[co]})
 test('alt',{**a,co:alt})
 test('fullpg only',{**a,k:b[k]})
 test('types+thumb',{**a,co:alt,ar:b[ar],'docProps/thumbnail.png':b['docProps/thumbnail.png']})
 test('nothumb',{**b,co:alt,ar:a[ar],th:a[th]})
 test('decl',{**b,co:alt,pr:b'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'+b[pr],k:b'<?xml version="1.0" encoding="UTF-8"?>\n'+b[k],ar:a[ar],th:a[th]})
 test('declthumb',{**b,co:alt,pr:b'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'+b[pr],k:b'<?xml version="1.0" encoding="UTF-8"?>\n'+b[k]})
 print(b[pr][:270])
finally:app.Quit()
