"""Postprocess independently solved GHz samples, no frequency interpolation."""
from pathlib import Path
import csv,json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
P=Path(__file__).resolve().parent
def read(n):return list(csv.DictReader((P/n).open()))
def z(rows,mode,f,k,variant=None):
    r=next(r for r in rows if r['mode']==mode and float(r['f_Hz'])==f and (variant is None or r.get('variant')==variant))
    return complex(float(r[k+'_real']),float(r[k+'_imag']))
def main():
    r4=read('slab_m4_responses.csv');r3=read('slab_isolation_responses.csv');co=read('plate_cached/responses.csv');fi=read('plate_finer/responses.csv')
    freq=(1.5e9,2.5e9);x=np.array(freq)/1e9
    plt.rcParams.update({'font.family':'Times New Roman','mathtext.fontset':'stix','font.size':11})
    fig,ax=plt.subplots(2,2,figsize=(10,7),constrained_layout=True)
    comparisons=[];metrics=[]
    for j,ch in enumerate(('NEXT','FEXT')):
        k=ch+'_c';r=np.array([z(r4,'CM',f,k) for f in freq]);a=np.array([z(fi,'CM',f,k) for f in freq]);b=np.array([z(co,'CM',f,k) for f in freq]);rr=np.array([z(r3,'CM',f,k,'M3fineW') for f in freq])
        for vals,m,c,label in [(rr,'D','0.6','FEKO M3, fixed wire'),(r,'o','k','FEKO M4, fixed wire'),(b,'x','#D55E00','New model: 1648 unknowns'),(a,'+','#0072B2','New model: 3456 unknowns')]:
            ax[0,j].plot(x,20*np.log10(abs(vals)),marker=m,color=c,ls='none',ms=9,mew=1.7,label=label)
        for vals,m,c,label in [(b,'x','#D55E00','1648 unknowns'),(a,'+','#0072B2','3456 unknowns')]:ax[1,j].plot(x,np.angle(vals/r,deg=True),marker=m,color=c,ls='none',ms=9,mew=1.7,label=label)
        ax[0,j].set(title='CM to CM '+ch,ylabel='Transfer (dB)');ax[1,j].set(ylabel='Phase difference from M4 (deg)',xlabel='Frequency (GHz)');ax[1,j].axhline(0,color='k',lw=.7)
        for v in ax[:,j]:v.set_xticks(x);v.set_xlim(1.3,2.7);v.grid(alpha=.25)
        metrics.append(dict(channel=ch,samples=2,complex_relative_L2=float(np.linalg.norm(a-r)/np.linalg.norm(r)),max_dB=float(np.max(abs(20*np.log10(abs(a/r))))),max_deg=float(np.max(abs(np.angle(a/r,deg=True))))))
    ax[0,0].legend(fontsize=8);fig.suptitle('Same finite PEC geometry: two GHz pilot samples; gate NOT passed')
    fig.savefig(P/'CM_GHz_PEC_gate.png',dpi=220);plt.close(fig)
    gate=dict(PEC_gate_passed=False,material_stage_enabled=False,scope='Four initial pilots, two further GHz refinements; not a 100-point sweep',finest_model_unknowns=3456,CM_vs_M4=metrics)
    (P/'final_PEC_status.json').write_text(json.dumps(gate,indent=2));print(json.dumps(gate,indent=2))
if __name__=='__main__':main()
