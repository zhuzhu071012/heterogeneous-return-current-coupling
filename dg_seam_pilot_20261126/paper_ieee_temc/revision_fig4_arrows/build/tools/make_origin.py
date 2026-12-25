
"""Native Origin projects, numeric readback and graph count checks. Run with external Python and a registered Origin installation."""
from pathlib import Path
import numpy as np, json, sys, math,traceback
import win32com.client as com
D=Path(__file__).resolve().parent
R=D.parents[1]/'Figure_sources'
prev=D/'Origin_previews';prev.mkdir(exist_ok=True)
nan=-1.23456789e-300
def lt(s):
 import time
 for delay in (0,.3,.6,1,1.5,2):
  time.sleep(delay)
  if app.Execute(s):return
 raise RuntimeError(s[:300])
def ws(n,v,labels,xc=(1,)):
 import time
 time.sleep(1)
 v=np.asarray(v,float)
 v=np.where(np.isfinite(v),v,nan)
 name=app.CreatePage(2,n,'Origin',2)
 assert name
 lt(f'win -a {name};wks.ncols={v.shape[1]};wks.nrows={v.shape[0]};')
 assert app.PutWorksheet(name,v.tolist(),0,0)
 time.sleep(.4)
 lt(f'win -a {name};')
 for k,title in enumerate(labels,1):
  lt(f'wks.col{k}.lname$="{title}";'+(f'wks.col{k}.type=4;' if k>1 and k in xc else ''))
 books[name]=v
 return name
def read(name):
 file=folder/'Data'/(name+'.csv')
 return np.loadtxt(file,delimiter=',',skiprows=1),file.read_text().splitlines()[0].split(',')
def xa(a,b):
 val=(b-a)/6
 q=10**math.floor(math.log10(val))
 return min([1,2,2.5,5,10],key=lambda x:abs(x-val/q))*q
def chart(g,p,count):
 x0,x1,y0,y1=p['limits'];log=p.get('log',False); typ=2 if log else 1
 if p['kind']=='bars':xlabel,ylabel='Bridge index','Bridge current (mA)'; dx=1
 else:xlabel,ylabel=p['xlabel'],p['ylabel'];dx=1 if log else xa(x0,x1)
 lt(f'win -a {g}; layer.unit=1;layer.left=13;layer.top=10;layer.width=58;layer.height=75;layer.x.type={typ};')
 lt(f'layer.x.from={x0}; layer.x.to={x1}; layer.x.inc={dx}; layer.y.from={y0};layer.y.to={y1};layer.y.inc={xa(y0,y1)};')
 lt(f'label -xb "{xlabel}";label -yl "{ylabel}";')
 lt('layer.x.rescale=1; layer.y.rescale=1; layer.x.postype=0;layer.y.postype=0;layer.x2.postype=0;layer.y2.postype=0;layer.x.showaxes=1;layer.y.showaxes=1;layer.x.showlabels=1;layer.y.showlabels=1;')
 lt(f'win -a {g};')
 lt('label -r legend;')
 entries='\n'.join(f'\\l({i}) {lab}' for i,lab in enumerate(labels,1))
 lt(f'label -p 105 23 -n legend "{entries}";legend.fsize=14;legend.font=font(Times New Roman);')
 lt(f'win -a {g};')
 lt(f'label -n panelid "Fig. {g[1:]}    {titles[g]}";panelid.fsize=16;panelid.font=font(Times New Roman);')
 cx=(x0*x1)**.5 if log else (x0+x1)*.5
 lt(f'panelid.x={cx};panelid.y={y1+.067*(y1-y0)};')
 meta[g]=[count,(x0,x1,y0,y1)]
def curve(p):
 global labels
 tag=p['tag'];ds=p['series'];labels=[s['label'] for s in ds]
 data=[];heads=[];xc=[];pairs=[];raw=[];rh=[]
 for s in ds:
  v,_=read(s['name'])
  ix=v[:,2]>0
  if not ix.all():
   if not raw:raw.append(v[:,0]);rh.append('MHz')
   raw.extend([v[:,1],v[:,2]]);rh.extend([s['label'],s['label']+' shown'])
  n=len(data)+1
  xc.append(n)
  data.extend([v[ix,0],v[ix,1]]);heads.extend(['MHz' if p['log'] else 'ns',s['label']])
  pairs.append((n,n+1))
 if raw:ws('Raw'+tag,np.column_stack(raw),rh)
 v=np.full((max(map(len,data)),len(data)),np.nan)
 for i,a in enumerate(data):v[:len(a),i]=a
 b=ws('D'+tag,v,heads,xc)
 g=app.CreatePage(3,tag,'Origin',2)
 for i,(s,(x,y)) in enumerate(zip(ds,pairs),1):
  rgb=','.join(str(j) for j in bytes.fromhex(s['color'][1:]))
  if tag in ('F7c','F7i') and 'FEKO' in s['label']:
   rgb='144,193,222' if 'Intact' in s['label'] else '237,154,155'
  kind=200 if s['kind']=='line' else 201
  lt(f'plotxy iy:=[{b}]1!({x},{y}) plot:={kind} color:=color({rgb}) legend:=0 ogl:=[{g}]1!;')
  if kind==200:
   style={'-':0,'--':1,':':2,'-.':3}.get(s['style'],0)
   fmt=f'set rr{i} -w {int(s["width"]*790)};set rr{i} -d {style};'
  else:
   k={'o':2,'^':3,'s':1}.get(s['marker'],2)
   fmt=f'set rr{i} -k {k};set rr{i} -kf 1;set rr{i} -z 8;'
  lt(f'win -a {g}; range rr{i}={i};set rr{i} -c color({rgb}); '+fmt)
 chart(g,p,len(ds))
def heat(p):
 tag=p['tag']
 for suf,pre in [('','Cells'),('_arrows','UV')]:
  v,h=read(tag+suf);ws(pre+tag,v,h)
 m=app.CreatePage(1,'Mat'+tag,'Origin',2)
 z=np.load(folder/'Data'/(tag+'_map.npy'))
 v=np.where(np.isfinite(z),np.log10(z),nan)
 assert app.PutMatrix(m,v.tolist())
 matrices[m]=v
 lt(f'win -a {m};matrix -ps X 0.25 239.75;matrix -ps Y -59.75 59.75;')
 lt(f'plotm im:=[{m}]1!1 plot:=105 ogl:=[<new template:=heatmap>];')
 lt(f'win -r %H {tag};')
 g=tag
 lt('layer.unit=1; layer.left=12;layer.top=16;layer.width=65;layer.height=48;')
 lt('layer.x.from=0;layer.x.to=240;layer.x.inc=40;layer.y.from=-60;layer.y.to=60;layer.y.inc=20;')
 lt('layer.cmap.zmin=-3.3979400087;layer.cmap.zmax=-0.096910013;layer.cmap.numMajorLevels=6;layer.cmap.numMinorLevels=9;layer.cmap.setlevels(1);layer.cmap.updatescale();')
 lt(f'win -a {tag};win -z {tag};')
 lt(f'expGraph type:=png path:="{prev}" filename:="initial{g}" overwrite:=replace tr1.width:=600 tr1.unit:=2;')
 lt(f'win -a {tag};')
 lt('label -xb "x (mm)";label -yl "y (mm)";')
 lt(f'win -a {tag};')
 lt(f'label -n panelid "Fig. {g[1:]}    {titles[g]}    log10(|Js| in A/m)";panelid.fsize=18;panelid.font=font(Times New Roman);')
 lt('layer.x.postype=0;layer.y.postype=0;layer.x2.postype=0;layer.y2.postype=0;layer.x.showaxes=1;layer.y.showaxes=1;layer.x.showlabels=1;layer.y.showlabels=1;panelid.x=120;panelid.y=79;')
 lt(f'win -a {tag};')
 lt('spectrum1.show=1;')
 lt('spectrum1.title=0;')
 lt(f'win -a {g};')
 lt(f'win -a {tag};')
 lt('spectrum1.x=120;')
 lt('spectrum1.y=-158;')
 if app.Evaluate('panelid.x')<-1e-305 or abs(app.Evaluate('panelid.x'))<1e-250:
  lt(f'label -n panelid "Fig. {g[1:]}    {titles[g]}    log10(|Js| in A/m)";panelid.fsize=18;panelid.font=font(Times New Roman);')
 lt('panelid.x=120;panelid.y=79;')
 print('before',g,[round(app.Evaluate(k),3) for k in ('spectrum1.x','spectrum1.y','panelid.x','panelid.y','layer.x.postype')],flush=True)
 meta[g]=[1,(0,240,-60,60)]
def bars(p):
 global labels
 tag=p['tag'];v,h=read(tag)
 b=ws('Bridges',v,h)
 g=app.CreatePage(3,tag,'Origin',2)
 lt(f'plotxy iy:=[{b}]1!(1,2:3) plot:=203 legend:=0 ogl:=[{g}]1!;')
 labels=p['labels']
 chart(g,p,2)
titles=dict(zip('F3a F3b F3c F3d F3e F3f F4a F4b F4c F4d F5a F5b F5c F6a F6b F7b F7c F7i F8e F9a F9b F9c F9d F9e F9f'.split(),[
 'S1 CM NEXT','S2 CM NEXT','M3 CM NEXT','S1 CM NEXT phase','M1 DM NEXT','M3 CM NEXT phase',
 'S1 FEKO at 100 MHz','S1 TC-DG-MTL at 100 MHz','M3 FEKO at 100 MHz','M3 TC-DG-MTL at 100 MHz',
 'M2 and M4','Change in CM NEXT','M2 (1-4) and M4 (5-8) at 100 MHz','CFRP conductivity','Bridge impedance','Power to CAN','Periodic reconstruction','Panel c inset with Seg-DG','Through transmission','NEXT magnitude','NEXT phase','NEXT edge minus center','FEXT magnitude','FEXT phase','FEXT edge minus center']))
def verify(v,r):
 got=np.asarray(r,dtype=float)
 assert got.shape==v.shape,(got.shape,v.shape)
 mask=v!=nan
 np.testing.assert_allclose(got[mask],v[mask],atol=1e-24,rtol=1e-13)
 assert np.all((~np.isfinite(got[~mask]))|(abs(got[~mask])<1e-290))
 return int(mask.sum())
def run(num):
 global folder,books,matrices,meta
 assert app.NewProject()
 folder=R/f'Fig{num:02}'
 panels=json.loads((folder/'Data/panels.json').read_text(encoding='utf8'))
 books={};matrices={};meta={}
 for p in panels:
  {'curves':curve,'bars':bars,'map':heat}[p['kind']](p)
 for g in reversed(meta):
  lt(f'win -a {g};win -z {g};')
  if num==4:
   import time
   time.sleep(.55)
   lt(f'win -a {g};')
   lt('layer.x.postype=0;layer.y.postype=0;layer.x2.postype=0;layer.y2.postype=0;layer.x.showaxes=1;layer.y.showaxes=1;layer.x.showlabels=1;layer.y.showlabels=1;')
   lt('spectrum1.x=120;spectrum1.y=-158;')
   time.sleep(.25)
   lt('layer.x.postype=0;layer.y.postype=0;')
 file=folder/(folder.name+'.opju')
 if num in (8,9):
  import time
  global labels
  warm=prev/f'round{num}.opju'
  assert app.Save(str(warm)) and app.NewProject() and app.Load(str(warm))
  for p in reversed(panels):
   g=p['tag']; ds=p['series'];labels=[s['label'] for s in ds]
   lt(f'win -a {g};')
   time.sleep(.24)
   lt(f'win -a {g};')
   app.Execute('label -r panelid;')
   for i,q in enumerate(ds,1):
    rgb=','.join(str(j) for j in bytes.fromhex(q['color'][1:]))
    if q['kind']=='line':
     style={'-':0,'--':1,':':2,'-.':3}.get(q['style'],0)
     fmt=f'set rr{i} -w {int(q["width"]*790)};set rr{i} -d {style};'
    else:
     k={'o':2,'^':3,'s':1}.get(q['marker'],2)
     fmt=f'set rr{i} -k {k};set rr{i} -kf 1;set rr{i} -z 8;'
    lt(f'win -a {g}; range rr{i}={i};set rr{i} -c color({rgb}); '+fmt)
   chart(g,p,len(ds))
   print(g,app.Evaluate('layer.x.postype'),app.Evaluate('panelid.x'),app.Evaluate('legend.x'))
 assert app.Save(str(file)),file
 assert app.NewProject() and app.Load(str(file))
 cr={}
 for g,(n,lim) in meta.items():
  lt('win -a '+g+';')
  actual=app.GraphPages(g).Layers(0).DataPlots.Count
  assert actual==n,(g,n,actual)
  axes=[app.Evaluate('layer.'+s) for s in ['x.from','x.to','y.from','y.to']]
  np.testing.assert_allclose(axes,lim,rtol=1e-6,atol=1e-8)
  lt(f'expGraph type:=png path:="{prev}" filename:="{g}" overwrite:=replace tr1.width:=900 tr1.unit:=2;')
  if num in (8,9):
   assert abs(app.Evaluate('panelid.x')-(lim[0]*lim[1])**.5)<.2 and app.Evaluate('panelid.y')>lim[3],g
   assert app.Evaluate('legend.x')>lim[1],g
  cr[g]=dict(plots=n,limits=axes)
  if num==4:
   print(g,[round(app.Evaluate(k),3) for k in ('spectrum1.x','spectrum1.y','panelid.x','panelid.y')],flush=True)
   cr[g]['log10_level_limits']=[app.Evaluate('layer.cmap.zmin'),app.Evaluate('layer.cmap.zmax')]
   np.testing.assert_allclose(cr[g]['log10_level_limits'],[-3.3979400087,-.096910013])
  assert app.Evaluate('layer.x.postype')==0,(g,app.Evaluate('layer.x.postype'))
 cells={}
 for name,v in books.items():
  cells[name]=verify(v,app.GetWorksheet(name,0,0,v.shape[0]-1,v.shape[1]-1))
 for name,v in matrices.items():
  cells[name]=verify(v,app.GetMatrix(name))
 print('PASS',num,cr.keys(),len(cells),'tables',sum(cells.values()),'numerics',flush=True)
 (prev/f'check_{num}.json').write_text(json.dumps(dict(graphs=cr,cells=cells,readback=True),indent=1))
app=com.DispatchEx('Origin.Application')
app.Visible=0
errors=[]
try:
 for num in map(int,sys.argv[1:] or [9,4,5,8,7,6,3]):
  try:run(num)
  except Exception:
   errors.append(num);print('ERROR',num,traceback.format_exc()[-340:],flush=True)
finally:app.Exit()
assert not errors,errors

