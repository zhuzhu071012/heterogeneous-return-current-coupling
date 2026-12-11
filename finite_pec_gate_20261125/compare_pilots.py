"""Postprocess real pilot samples only; never label interpolants as solves."""
from pathlib import Path
import json,csv
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
P=Path(__file__).resolve().parent
def read(name):
    with (P/name).open(newline='') as h:return list(csv.DictReader(h))
def z(r,k):return complex(float(r[k+'_real']),float(r[k+'_imag']))
def find(rows,mode,f,variant=None):
    out=[r for r in rows if r['mode']==mode and float(r['f_Hz'])==f and (variant is None or r.get('variant')==variant)]
    assert len(out)==1,(mode,f,variant,len(out));return out[0]
def main():
    efie=read('slab_reference_responses.csv');cfie=read('slab_cfie_responses.csv') if (P/'slab_cfie_responses.csv').exists() else None
    models=[('Repaired static / coarse space',read('repaired_PEC_responses.csv'))]
    for folder,label in [('wire_refined','Refined wire / coarse plate'),('boundary_layers','Refined wire / thin boundary layers'),('plate_cached','Refined wire and plate'),('plate_finer','Finer plate (GHz samples only)')]:
        if (P/folder/'responses.csv').exists():models.append((label,read(folder+'/responses.csv')))
    # CFIE is a failed independent check, never silently selected as reference.
    ref=efie;frequencies=sorted({float(r['f_Hz']) for r in ref});rows=[];summary=[];mesh=[]
    for mode in ('DM','CM'):
        for ch in ('NEXT','FEXT'):
            k=ch+('_d' if mode=='DM' else '_c');rr=np.array([z(find(ref,mode,f,'M3'),k) for f in frequencies]);r2=np.array([z(find(ref,mode,f,'M2'),k) for f in frequencies])
            mesh.append(dict(mode=mode,channel=ch,max_dB=float(np.max(abs(20*np.log10(abs(r2/rr))))),max_deg=float(np.max(abs(np.angle(r2/rr,deg=True))))))
            for label,mm in models:
                ff=[f for f in frequencies if any(r['mode']==mode and float(r['f_Hz'])==f for r in mm)]
                aa=np.array([z(find(mm,mode,f),k) for f in ff]);rsel=np.array([z(find(ref,mode,f,'M3'),k) for f in ff]);de=20*np.log10(abs(aa/rsel));pe=np.angle(aa/rsel,deg=True)
                summary.append(dict(model=label,mode=mode,channel=ch,samples=len(ff),complex_relative_L2=float(np.linalg.norm(aa-rsel)/np.linalg.norm(rsel)),max_dB=float(max(abs(de))),max_deg=float(max(abs(pe)))))
                for f,a,r,d,p in zip(ff,aa,rsel,de,pe):rows.append(dict(model=label,mode=mode,channel=ch,f_Hz=f,model_dB=float(20*np.log10(abs(a))),reference_dB=float(20*np.log10(abs(r))),error_dB=float(d),error_deg=float(p)))
    with (P/'pilot_comparison.csv').open('w',newline='') as h:
        w=csv.DictWriter(h,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    (P/'pilot_gate.json').write_text(json.dumps(dict(reference='EFIE M3, not converged',model_errors=summary,reference_mesh_changes=mesh,CFIE_reference_rejected_as_unconverged=bool(cfie),PEC_gate_passed=False,material_stage_enabled=False,scope='four pilot samples; no full-band convergence claim'),indent=2))
    plt.rcParams.update({'font.family':'Times New Roman','mathtext.fontset':'stix','font.size':10})
    fig,ax=plt.subplots(2,2,figsize=(11,7),constrained_layout=True)
    for j,ch in enumerate(('NEXT','FEXT')):
        k=ch+'_c';x=np.array(frequencies)/1e9;rr=np.array([z(find(ref,'CM',f,'M3'),k) for f in frequencies])
        ax[0,j].plot(x,20*np.log10(abs(rr)),'ko',ms=6,label='Finite PEC FEKO EFIE M3 (unconverged)')
        for label,mm in models:
            ff=[f for f in frequencies if any(r['mode']=='CM' and float(r['f_Hz'])==f for r in mm)];xm=np.array(ff)/1e9
            a=np.array([z(find(mm,'CM',f),k) for f in ff]);rsel=np.array([z(find(ref,'CM',f,'M3'),k) for f in ff]);ax[0,j].plot(xm,20*np.log10(abs(a)),marker='x',ls='none',label=label)
            ax[1,j].plot(xm,np.angle(a/rsel,deg=True),marker='x',ls='none',label=label)
        ax[0,j].set(title='CM to CM '+ch,ylabel='Transfer (dB)');ax[1,j].set(ylabel='Phase error (deg)',xlabel='Frequency (GHz)');ax[1,j].axhline(0,color='k',lw=.6)
        for a in ax[:,j]:a.grid(alpha=.3)
    ax[0,0].legend(fontsize=8);fig.suptitle('Same 240 x 120 x 1.3 mm finite PEC: four pilot samples only')
    fig.savefig(P/'CM_PEC_pilot.png',dpi=220);plt.close(fig)
    print(json.dumps(dict(model_errors=summary,reference_mesh_changes=mesh),indent=2))
if __name__=='__main__':main()
