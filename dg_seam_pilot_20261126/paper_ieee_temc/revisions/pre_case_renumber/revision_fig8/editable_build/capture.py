"""Collect numerical data from the plotting programs before display. The original figure PDFs are read-only here."""
import re,sys,json,io,hashlib,shutil,contextlib
from pathlib import Path
import fitz
import numpy as np
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.figure import Figure
from matplotlib.colors import to_hex
work=Path(__file__).resolve().parent
root=work.parents[1]/'Figure_sources'
P=root.parent
sys.path.insert(0,str(P))
files=[P/a for a in re.findall(r'\\includegraphics.*?\{(figures/[^}]+)\}',(P/'main_10page.tex').read_text(encoding='utf8'))]
assert len(files)==9
tmp=work/'rerender'
tmp.mkdir(exist_ok=True)
selected={int(n) for n in sys.argv[1:]} or set(range(1,10))
if 9 in selected:selected.add(8)
for i,path in enumerate(files,1):
 if i not in selected:continue
 out=root/f'Fig{i:02}'
 out.mkdir(exist_ok=True)
 shutil.copyfile(path,out/f'Fig{i:02}.pdf')
 with fitz.open(path) as d:
  d[0].get_pixmap(matrix=fitz.Matrix(2.5,2.5)).save(out/f'Fig{i:02}.png')
def write(a,columns,arr):
 np.savetxt(folder/(a+'.csv'),np.asarray(arr),fmt='%.17g',delimiter=',',header=','.join(columns),comments='')
def getnames(no,part):
 if no==3:
  return ['Seg-DG','No Ly','Diagonal Ly','Full TC-DG-MTL','FEKO MoM'] if part in 'ad' else ['Seg-DG','Full TC-DG-MTL','FEKO MoM']
 if no==5:
  return {'a':['M2 TC-DG','M2 FEKO','M4 TC-DG','M4 FEKO','M2 Seg-DG','M4 Seg-DG'],'b':['Seg-DG','TC-DG-MTL','FEKO MoM']}[part]
 if no==6:
  return {'a':['Iso 2 kS/m','UD 90 deg','Iso 16.5 kS/m','UD 0 deg','Iso 40 kS/m','FEKO 2 kS/m','FEKO 16.5 kS/m','FEKO 40 kS/m'],'b':['Ideal Al','Sheet 50 mOhm','500 mOhm 0 nH','500 mOhm 2 nH','FEKO 0 mOhm','FEKO 50 mOhm','FEKO 500 mOhm']}[part]
 if no==7:
  return {'b':['Intact Seg-DG','Open Seg-DG','Intact TC-DG','Open TC-DG','Intact FEKO','Open FEKO'],'c':['Intact FEKO','Intact TC-DG','Open FEKO','Open TC-DG'],'i':['Open Seg-DG','Intact Seg-DG','Open FEKO','Intact FEKO']}[part]
 if no==8 or part in 'abde':
  return [case+' '+s for case in (['C3','C4'] if part in 'be' and no==9 else ['C1','C3','C4']) for s in ['TC-DG-MTL','measured']]+(['Thru check'] if no==8 else [])
 return ['Self only','Full TC-DG-MTL','Measured']
def axis_export(ax,no,part):
 tag=f'F{no}{part}'
 if no==5 and part=='c':
  dat=np.array([[j+1,*[bar.patches[j].get_height() for bar in ax.containers],2 if j<4 else 4,1 if j%4<2 else 2,[-40,40,-40,40,-40,40,-10,10][j]] for j in range(8)])
  write(tag,['Index','FEKO_mA','TC_mA','CaseM','Seam','y_mm'],dat)
  return dict(tag=tag,kind='bars',limits=[.5,8.5,0.,5.95],labels=['FEKO MoM','TC-DG-MTL'])
 labels=getnames(no,part)
 lines=[v for v in ax.get_lines() if len(v.get_xdata())>2]
 assert len(lines)==len(labels),(no,part,len(lines),len(labels))
 series=[]
 for i,(line,label) in enumerate(zip(lines,labels)):
  x,y=line.get_data(orig=False)
  dat=np.column_stack((x,y))
  sym=line.get_marker()
  kind='line' if sym in ('None','',None,'none') else 'scatter'
  ids=np.arange(len(x))
  if line.get_markevery() is not None:ids=ids[line.get_markevery()]
  name=tag+f'_{i+1:02}'
  write(name,['Time_ns' if no==7 and part!='b' else 'Frequency_MHz','Y','Display'],np.column_stack([dat,np.isin(np.arange(len(x)),ids)]))
  series.append(dict(name=name,label=label,kind=kind,marker=str(sym),color=to_hex(line.get_color()),style=line.get_linestyle(),width=line.get_linewidth(),N=len(x),visible=len(ids)))
 freq=not (no==7 and part in 'ci')
 if no==9:
  ylabel=['NEXT magnitude (dB)','NEXT phase (deg)','NEXT edge - center (dB)','FEXT magnitude (dB)','FEXT phase (deg)','FEXT edge - center (dB)']['abcdef'.index(part)]
 elif no==8:ylabel='S21 magnitude (dB)'
 elif no==7:ylabel='CM transfer (dB)' if freq else 'CAN CM voltage (V)'
 elif no==5 and part=='b':ylabel='M4 - M2 CM NEXT (dB)'
 elif no==3 and part in 'df':ylabel='CM NEXT phase (deg)'
 elif no==3 and part=='e':ylabel='DM NEXT (dB)'
 else:ylabel='CM NEXT (dB)'
 return dict(tag=tag,kind='curves',limits=[*ax.get_xlim(),*ax.get_ylim()],log=ax.get_xscale()=='log',xlabel='Frequency (MHz)' if freq else 'Time (ns)',ylabel=ylabel,title=ax.get_title(),series=series)
orig=Figure.savefig
maps=[]
def capture(fig,path,**kw):
 result=orig(fig,path,**kw)
 if num==4:return result
 if num==8:axes={'e':fig.axes[-1]}
 elif num==7:axes={'b':fig.axes[1],'c':fig.axes[2],'i':fig.axes[2].child_axes[0]}
 else:axes=dict(zip('abcdef',fig.axes))
 panels.extend(axis_export(ax,num,part) for part,ax in axes.items())
 return result
Figure.savefig=capture
import export_10page_figures as paper
paper.OUT=tmp
fn=paper.base.plot_current_panel
def collect_map(ax,xe,ye,x,y,jx,jy,*a,**kw):
 im=fn(ax,xe,ye,x,y,jx,jy,*a,**kw)
 tag='F4'+'abcd'[len(panels)]
 x,y=np.asarray(x),np.asarray(y)
 xe,ye=np.asarray(xe),np.asarray(ye)
 X,Y=np.meshgrid(x,y,indexing='ij')
 lm=np.asarray(im.get_array().filled(np.nan)).reshape(len(y),len(x))
 J=np.sqrt(abs(jx)**2+abs(jy)**2)
 assert np.allclose(J.T[np.isfinite(lm)],lm[np.isfinite(lm)])
 x0,y0=np.meshgrid(xe[:-1],ye[:-1],indexing='ij')
 x1,y1=np.meshgrid(xe[1:],ye[1:],indexing='ij')
 cols=['x_mm','y_mm','x0_mm','x1_mm','y0_mm','y1_mm','Jx_re','Jx_im','Jy_re','Jy_im','Js_Apm']
 write(tag,cols,np.column_stack([v.flatten() for v in (X,Y,x0,x1,y0,y1,jx.real,jx.imag,jy.real,jy.imag,J)]))
 q=next(c for c in ax.collections if type(c).__name__=='Quiver')
 write(tag+'_arrows',['x_mm','y_mm','U_display','V_display'],np.column_stack((q.X,q.Y,q.U,q.V)))
 # Uniform display grid, evaluated as a step function at cell centres. Missing areas stay missing.
 xx,yy=np.arange(.25,240,.5),np.arange(-59.75,60,.5)
 ix=np.searchsorted(xe,xx)-1;iy=np.searchsorted(ye,yy)-1
 assert ix.min()>=0 and iy.min()>=0 and ix.max()<len(x) and iy.max()<len(y)
 z=lm[np.ix_(iy,ix)]
 np.save(folder/(tag+'_map.npy'),z)
 panels.append(dict(tag=tag,kind='map',title=ax.get_title(),shape=list(z.shape),n=len(X.flatten()),xmin=float(xe[0]),xmax=float(xe[-1])))
 return im
paper.base.plot_current_panel=collect_map
def compare(n):
 with fitz.open(files[n-1]) as d,fitz.open(tmp/files[n-1].name) as m:
  p,q=d[0],m[0]
  same=(p.get_pixmap(matrix=fitz.Matrix(1.5,1.5)).digest==q.get_pixmap(matrix=fitz.Matrix(1.5,1.5)).digest)
  print('Fig',n,len(panels),'panels',same,'same text',p.get_text()==q.get_text(),flush=True)
  if not same:print('old vs new',p.rect,q.rect)
  return same
results=json.loads((work/'replot.json').read_text()) if (work/'replot.json').exists() else {}
for num in [3,4,5,6,7,8,9]:
 if num not in selected:continue
 folder=root/f'Fig{num:02}'/'Data'
 folder.mkdir(exist_ok=True)
 panels=[]
 if num in (3,4,5,6):
  {3:paper.make_master_validation,4:paper.make_currents_2x2,5:paper.make_causal_m2m4,6:paper.make_anisotropy_zc}[num]()
 elif num==7:
  mpl.rcdefaults()
  import export_power_10page as power
  power.OUT=tmp
  with contextlib.redirect_stdout(io.StringIO()):power.main()
 else:
  if num==8:
   mpl.rcdefaults()
   import export_exp_figures as exp
   exp.OUT_FIG=tmp
   shutil.copytree(P/'figures/photos',tmp/'photos',dirs_exist_ok=True)
   exp.setup()
  else:exp.validation()
 (folder/'panels.json').write_text(json.dumps(panels,indent=2),encoding='utf8')
 results[str(num)]=compare(num)
 assert results[str(num)]
(work/'replot.json').write_text(json.dumps(results))
