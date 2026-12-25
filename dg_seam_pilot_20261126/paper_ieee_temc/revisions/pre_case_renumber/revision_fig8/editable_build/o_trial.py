import win32com.client as com
from pathlib import Path
import numpy as np
p=Path(__file__).resolve().parent
a=com.DispatchEx('Origin.Application');a.Visible=0
def lt(s):
 print(s[:60],a.Execute(s),flush=True)
def info():
 for s in ['layer.nplots','layer.n','layer.plot','page.nlayers','layer.x.type','layer.x.from','layer.x.to','layer.y.from','layer.y.to']:
  print(s,a.Evaluate(s))
try:
 assert a.NewProject()
 print('ver',a.Evaluate('@V'))
 ma=a.CreatePage(1,'FieldA','Origin',2); print('mat',ma)
 data=np.array([[2.,4.,3.],[5.,6.,8.],[9.,7.,11.],[3.,2.,1.]])
 print(a.PutMatrix(ma,data.tolist()))
 print('get',a.GetMatrix(ma))
 lt('matrix -ps X 10 230;matrix -ps Y -57 57;')
 lt('plotm im:=[FieldA]1!1 plot:=105 ogl:=[<new template:=heatmap>];')
 lt('win -r %H MapA; label -xb "x (mm)"; label -yl "y (mm)";')
 info()
 lt(f'expGraph type:=png path:="{p}" filename:="matrix" overwrite:=replace tr1.width:=850 tr1.unit:=2;')
 w=a.CreatePage(2,'DataA','Origin',2);a.PutWorksheet(w,[[.3,3.,5.],[2.,4.,6.],[30.,5.,7.],[300.,6.,7.5]],0,0)
 g=a.CreatePage(3,'GraphA','Origin',2)
 lt('win -a GraphA;layer.unit=1;layer.left=15;layer.top=9;layer.width=80;layer.height=75;')
 lt('plotxy iy:=[DataA]1!(1,2) plot:=200 color:=color(3,100,156) legend:=0 ogl:=[GraphA]1!;')
 lt('win -a GraphA; set %C -w 950;set %C -d 1;')
 lt('plotxy iy:=[DataA]1!(1,3) plot:=201 color:=color(170,48,6) legend:=0 ogl:=[GraphA]1!;')
 lt('win -a GraphA;set %C -k 2;set %C -kf 2;set %C -z 10;')
 lt('layer.x.type=1;layer.x.from=.28;layer.x.to=330;layer.x.inc=1;layer.y.from=0;layer.y.to=10;layer.y.inc=2;')
 lt('label -xb "Frequency (MHz)"; label -yl "NEXT (dB)"; label -n legend "\\l(1) C3 model\n\\l(2) Measured"; legend.fsize=16;legend.x1=250;legend.y1=190;')
 info()
 lt(f'expGraph type:=png path:="{p}" filename:="curves" overwrite:=replace tr1.width:=850 tr1.unit:=2;')
 print(a.Save(str(p/'test2.opju')))
 print('readback',a.NewProject(),a.Load(str(p/'test2.opju')))
 for x in ['GraphA','MapA']:
  lt('win -a '+x+';');info()
  try:print('DataPlots',a.GraphPages(x).Layers(0).DataPlots.Count)
  except Exception as ex:print(str(ex))
finally:
 a.Exit()
