"""Digitize original raster figures only. No electromagnetic solves or fitting."""
from pathlib import Path
import json,csv,hashlib
import numpy as np
from PIL import Image
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT=Path(__file__).parent
# Native JPEG axes; decade ticks verified visually. y=-40..-110 dB.
CAL={k:dict(x1=189.,x2=1566.,y1=130.,y2=1326.) for k in ('fig6','fig7','fig8')}
CAL['fig9']=dict(x1=190.,x2=1575.,y1=131.,y2=1334.)
SPECS=[('fig8','free','green',8e5,3e7,'top'),
       ('fig8','gi','black',8e5,3e7,'top'),
       ('fig7','dg20','green',1.2e5,3e7,'top'),
       ('fig7','dg150','black',1.2e5,3e7,'top'),
       ('fig9','dg5000','green',1.2e5,3e7,'top'),
       ('fig9','dg50','red',1.2e5,3e7,'top')]

def pixel_to_data(x,y,cal):
    return 10**(5+3*(x-cal['x1'])/(cal['x2']-cal['x1'])), -40-70*(y-cal['y1'])/(cal['y2']-cal['y1'])

def mask_for(a,color):
    r,g,b=np.moveaxis(a.astype(float),-1,0)
    if color=='green':return (g-r>18)&(g-b>18)&(g>100)
    if color=='red':return (r-g>60)&(r-b>60)&(r>120)
    return (np.max(a,axis=2)<90)

def main():
    rows=[]
    for fig,model,color,fmin,fmax,selector in SPECS:
        a=np.asarray(Image.open(ROOT/'paper_images'/f'{fig}.jpeg').convert('RGB'))
        m=mask_for(a,color);m[:150]=False;m[1310:]=False
        if fig in ('fig7','fig8'):m[:(520 if fig=='fig7' else 370),:890]=False
        if fig=='fig9':m[975:,925:]=False
        for x in range(212,min(a.shape[1]-22,1745),12):
            indices=np.flatnonzero(m[:,x]);runs=np.split(indices,np.where(np.diff(indices)>1)[0]+1)
            runs=[t for t in runs if len(t)>=4]
            if not runs:continue
            chosen=runs[0]  # upper solid branch, independent of any calculated curve
            y=float((chosen[0]+chosen[-1])/2)
            f,db=pixel_to_data(x,y,CAL[fig])
            if not (fmin<=f<=fmax):continue
            rows.append(dict(figure=fig,model=model,color=color,x_px=x,y_px=y,f_Hz=f,NEXT_dB=db,
                line_span_px=len(chosen),half_linewidth_dB=len(chosen)*35/(CAL[fig]['y2']-CAL[fig]['y1'])))
    with (ROOT/'digitized_points.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    (ROOT/'digitization.json').write_text(json.dumps({'calibration':CAL,'specs':SPECS,
        'method':'color mask, first vertical run >=4 pixels; fixed masks and frequency windows; no model input',
        'axis_uncertainty_px':2,'counts':{f'{f}_{m}':sum(r['figure']==f and r['model']==m for r in rows) for f,m,*_ in SPECS}},indent=2))
    (ROOT/'sample_frequencies.json').write_text(json.dumps(sorted(set(r['f_Hz'] for r in rows)),indent=2))
    for fig in ['fig7','fig8','fig9']:
        a=np.asarray(Image.open(ROOT/'paper_images'/f'{fig}.jpeg'))
        fi,ax=plt.subplots(figsize=(8,7));ax.imshow(a)
        for spec in SPECS:
            if spec[0]!=fig:continue
            rr=[r for r in rows if r['figure']==fig and r['model']==spec[1]]
            ax.plot([r['x_px'] for r in rr],[r['y_px'] for r in rr],'.',ms=4,label=spec[1])
        ax.legend(loc='lower left');ax.set_axis_off();fi.tight_layout();fi.savefig(ROOT/'paper_images'/f'{fig}_digitization_check.png',dpi=150);plt.close(fi)
    print(json.dumps(json.loads((ROOT/'digitization.json').read_text())['counts']))

if __name__=='__main__':main()
