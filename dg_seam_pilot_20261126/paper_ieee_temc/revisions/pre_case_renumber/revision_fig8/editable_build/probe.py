from pathlib import Path
import win32com.client as com
from PIL import Image
P=Path(__file__).resolve().parent
app=com.DispatchEx("Visio.InvisibleApp")
try:
 app.AlertResponse=1
 doc=app.Documents.Add('')
 pg=doc.Pages.Item(1)
 pg.PageSheet.CellsU('PageWidth').FormulaU='7 in'
 pg.PageSheet.CellsU('PageHeight').FormulaU='3 in'
 for k in ['Top','Bottom','Left','Right']:pg.PageSheet.CellsU('Page'+k+'Margin').FormulaU='0 in'
 print("Visio",app.Version,doc.Fonts.Item("Times New Roman").ID)
 rec=pg.DrawRectangle(.1,.2,3,2)
 rec.Text='Probe'
 rec.CellsU('Char.Font').FormulaU=str(doc.Fonts.Item("Times New Roman").ID)
 rec.CellsU('Char.Size').FormulaU='8 pt'
 rec.CellsU('Char.Style').FormulaU='1'
 rec.CellsU('LineColor').FormulaU='RGB(255,0,12)'
 line=pg.DrawLine(0,0,5,1)
 shape=pg.Import(str(P.parents[1]/'figures/photos/exp_ferrites.jpg'))
 doc.SaveAs(str(P/'template.vsdx'))
 doc.Close()
 print('Visio saved')
finally:app.Quit()
a=com.DispatchEx("Origin.Application")
a.Visible=0
try:
 print('Origin',a.Evaluate('@V'))
 for i in range(a._oleobj_.GetTypeInfo().GetTypeAttr()[6]):
  ty=a._oleobj_.GetTypeInfo();names=ty.GetNames(ty.GetFuncDesc(i)[0])
  if any(v in names[0].lower() for v in ['matrix','evaluate','getworksheet','putworksheet','getlt','getpage']):print(names)
 assert a.NewProject()
 w=a.CreatePage(2,"DataA","Origin",2)
 print('wks',w,a.PutWorksheet(w,[[1.,3.,5.],[2.,4.,6.],[3.,5.,7.]],0,0))
 g=a.CreatePage(3,'TestA','Origin',2)
 print('plot',g,a.Execute(f'plotxy iy:=[{w}]1!(1,2) plot:=200 legend:=0 ogl:=[{g}]1!;'),a.Evaluate('layer.n'))
 print('save',a.Save(str(P/'probe.opju')))
 print('reopen',a.NewProject(),a.Load(str(P/'probe.opju')),a.GetWorksheet(w,0,0,2,2))
finally:a.Exit()
