"""Paper Fig.6 FEKO solid-curve samples, extracted without any new field data."""
from pathlib import Path
import numpy as np,csv,json,shutil,hashlib
from PIL import Image
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
P=Path(__file__).parent
source=P.parent/'paper_reproduction_20261114/paper_images/fig6.jpeg'
dest=P/'paper_reference';dest.mkdir(exist_ok=True);shutil.copyfile(source,dest/'fig6.jpeg')
if (dest/'digitization_check.png').exists() and not (dest/'selection_v1').exists():
    old=dest/'selection_v1';old.mkdir()
    for name in ('digitization_check.png','digitized_feko.csv','definition.json'):
        shutil.copyfile(dest/name,old/name)
a=np.asarray(Image.open(source).convert('RGB'));r,g,b=np.moveaxis(a.astype(float),-1,0)
masks={'free':(g-r>18)&(g-b>18)&(g>100),'tds':a.max(axis=2)<90}
rows=[]
for model,mask in masks.items():
    mask[:150]=False;mask[1310:]=False;mask[:370,:890]=False
    # Image-only Hough inspection found marker centres at 189.5,234.5,...,
    # 1297.5,1342.5 pixels: period about 46.2, not the initial guessed 47.
    # Use the actual inter-marker gaps; no simulated response enters selection.
    for x in [round(189.5+(k+.5)*46.2) for k in range(25)]:
        ind=np.flatnonzero(mask[:,x]);runs=np.split(ind,np.where(np.diff(ind)>1)[0]+1);runs=[q for q in runs if len(q)>=4]
        if not runs:continue
        run=runs[-1] if model=='free' else max(runs,key=len)
        if len(run)>28:continue # unresolved circle / line merge, not guessed
        y=float((run[0]+run[-1])/2);f=10**(5+3*(x-189)/(1566-189));db=-40-70*(y-130)/(1326-130)
        if f>3e7:continue
        rows.append(dict(model=model,x_px=x,y_px=y,f_Hz=f,NEXT_dB=db,line_span_px=len(run)))
with (dest/'digitized_feko.csv').open('w',newline='') as h:
    w=csv.DictWriter(h,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
(dest/'definition.json').write_text(json.dumps({'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),
 'axes':{'x1':189,'x2':1566,'log10_f1':5,'log10_f2':8,'y1':130,'y2':1326,'dB1':-40,'dB2':-110},
 'selection':'Image-measured inter-marker columns (x=189.5+(k+0.5)*46.2); green lower solid branch, black longest run; skip >28-pixel merged marks. No model input. Initial 47-pixel selection was rejected visually and retained under selection_v1.',
 'counts':{k:sum(t['model']==k for t in rows) for k in masks}},indent=2))
fig,ax=plt.subplots(figsize=(8,7));ax.imshow(a)
for model in masks:
    rr=[q for q in rows if q['model']==model];ax.plot([q['x_px'] for q in rr],[q['y_px'] for q in rr],'o',ms=3,label=model)
ax.set_axis_off();ax.legend(loc='lower left');fig.tight_layout();fig.savefig(dest/'digitization_check.png',dpi=180,bbox_inches='tight');plt.close(fig)
print(json.dumps({'points':len(rows),'counts':{k:sum(t['model']==k for t in rows) for k in masks}}))
