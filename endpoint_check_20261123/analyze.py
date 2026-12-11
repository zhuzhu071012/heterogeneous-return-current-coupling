"""Local postprocessing only: archived direct solves, no new field/MTL solve."""
from pathlib import Path
import json,hashlib
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
P=Path(__file__).resolve().parent;E=P/'evidence'
def z(d,key):return d[key+'_real'].to_numpy()+1j*d[key+'_imag'].to_numpy()
def db(a):return 20*np.log10(np.maximum(abs(a),1e-300))
def local(d):return d[(d.f_Hz>=690e6)&(d.f_Hz<=860e6)].sort_values('f_Hz')
def minimum(d,key='NEXT'):
    a=local(d);i=np.argmin(abs(z(a,key)))
    return dict(f_MHz=float(a.iloc[i].f_Hz/1e6),value_dB=float(db(z(a,key)[i])))

manifest=json.loads((E/'manifest.json').read_text())
bad=[p for p,h in manifest.items() if hashlib.sha256((E/p).read_bytes()).hexdigest()!=h]
assert not bad,bad
(P/'hash_verification.json').write_text(json.dumps(dict(verified=len(manifest),bad=bad),indent=2))
F=pd.concat([pd.read_csv(E/'feko_responses.csv'),pd.read_csv(E/'supplement_r165/feko_responses.csv')],ignore_index=True)
M=pd.concat([pd.read_csv(E/'mtl_responses.csv'),pd.read_csv(E/'supplement_r165/mtl_responses.csv')],ignore_index=True)
f=F[F.main_segments==64].copy();mins=[]
for v,g in f.groupby('variant'):mins.append(dict(method='FEKO',variant=v,**minimum(g)))
for (m,v),g in M.groupby(['method','variant']):mins.append(dict(method=m,variant=v,**minimum(g)))
mins=pd.DataFrame(mins);mins.to_csv(P/'sampled_minima.csv',index=False)
controls=[]
for _,r in F[F.main_segments==96].iterrows():
    a=f[(f.variant==r.variant)&(f.f_Hz==r.f_Hz)].iloc[0]
    for k in ('NEXT','FEXT','through','S21'):
        fine=complex(r[k+'_real'],r[k+'_imag']);base=complex(a[k+'_real'],a[k+'_imag'])
        controls.append(dict(variant=r.variant,f_MHz=r.f_Hz/1e6,channel=k,
            delta_dB=float(db(fine/base)),delta_phase_deg=float(np.angle(fine/base,deg=True)),absolute_complex_delta=abs(fine-base)))
pd.DataFrame(controls).to_csv(P/'mainline_mesh_sensitivity.csv',index=False)
rows=[]
for v in ('B9r55','B3r110','B3r165','B3r220'):
    a=f[f.variant=='B3r55'];b=f[f.variant==v]
    merged=a.merge(b,on='f_Hz',suffixes=('_base','_new'))
    for _,r in merged.iterrows():
        for k in ('NEXT','FEXT','through','S21','Zin'):
            aa=complex(r[k+'_real_base'],r[k+'_imag_base']);bb=complex(r[k+'_real_new'],r[k+'_imag_new'])
            rows.append(dict(variant=v,f_MHz=r.f_Hz/1e6,channel=k,delta_dB=float(db(bb/aa)),
                delta_phase_deg=float(np.angle(bb/aa,deg=True)),absolute_complex_delta=abs(bb-aa)))
pd.DataFrame(rows).to_csv(P/'endpoint_sensitivity.csv',index=False)
errs=[]
for (m,v),g in M.groupby(['method','variant']):
    target='B3r55' if v=='ideal' else v
    merged=f[f.variant==target].merge(g,on='f_Hz',suffixes=('_f','_m'))
    for band,mask in [('local',(merged.f_Hz>=700e6)&(merged.f_Hz<=850e6)),('probes',merged.f_Hz.isin(np.array([250,500,1000,1500,2000,2500])*1e6))]:
        a=merged[mask]
        for k in ('NEXT','FEXT','through','S21'):
            ref=a[k+'_real_f'].to_numpy()+1j*a[k+'_imag_f'].to_numpy()
            pred=a[k+'_real_m'].to_numpy()+1j*a[k+'_imag_m'].to_numpy()
            errs.append(dict(method=m,variant=v,band=band,channel=k,n=len(a),
                relative_complex_L2=float(np.linalg.norm(pred-ref)/np.linalg.norm(ref)),
                mean_absolute_dB=float(np.mean(abs(db(pred/ref)))),
                mean_absolute_phase_deg=float(np.mean(abs(np.angle(pred/ref,deg=True))))))
pd.DataFrame(errs).to_csv(P/'mtl_error_summary.csv',index=False)

# Baseline exact-frequency reproduction from original archived full sweep.
old=P.parent/'compare_2p5GHz_4boards_20261116/comparison_complex.csv'
orig=pd.read_csv(old);orig=orig[(orig.method=='FEKO')&(orig.kind=='AA')&(orig.f_Hz==2.5e9)].iloc[0]
new=f[(f.variant=='B3r55')&(f.f_Hz==2.5e9)].iloc[0]
repro={k:abs(complex(new[k+'_real'],new[k+'_imag'])-complex(orig[('drive_V' if k=='drive' else k)+'_real'],orig[('drive_V' if k=='drive' else k)+'_imag'])) for k in ('NEXT','FEXT','drive')}
(P/'baseline_reproduction.json').write_text(json.dumps(repro,indent=2))

plt.rcParams.update({'font.family':'Times New Roman','mathtext.fontset':'stix','font.size':10,'axes.grid':True,'grid.alpha':.25})
fig,axs=plt.subplots(2,2,figsize=(11,7),constrained_layout=True)
colors={'B3r55':'#111111','B9r55':'#009E73','B3r110':'#0072B2','B3r165':'#D55E00'}
for v in colors:
    a=local(f[f.variant==v]);axs[0,0].plot(a.f_Hz/1e6,db(z(a,'NEXT')),color=colors[v],marker='.',markersize=3,label=v)
axs[0,0].set_ylabel('NEXT (dB)');axs[0,0].legend(fontsize=9);axs[0,0].set_title('(a) FEKO endpoint controls')
for ax,k,title in [(axs[0,1],'NEXT','(b) Unfitted bridge-L diagnostic'),(axs[1,0],'FEXT','(c) FEXT near the cancellation region')]:
    a=local(f[f.variant=='B3r55']);ax.plot(a.f_Hz/1e6,db(z(a,k)),color='black',marker='.',markersize=3,label='FEKO B3r55')
    for m,c in [('DG-MTL','#0072B2'),('GI-MTL','#D55E00')]:
        for v,ls in [('ideal','--'),('B3r55','-')]:
            a=local(M[(M.method==m)&(M.variant==v)])
            ax.plot(a.f_Hz/1e6,db(z(a,k)),color=c,linestyle=ls,label=m+(' ideal' if v=='ideal' else ' + bridge L'))
    ax.set_ylabel(k+' (dB)');ax.set_title(title);ax.legend(fontsize=8)
ax=axs[1,1]
for m,c in [('DG-MTL','#0072B2'),('GI-MTL','#D55E00')]:
    for v,ls in [('ideal','--'),('B3r55','-')]:
        a=local(f[f.variant=='B3r55']).merge(local(M[(M.method==m)&(M.variant==v)]),on='f_Hz',suffixes=('_f','_m'))
        ref=a.through_real_f.to_numpy()+1j*a.through_imag_f.to_numpy();pred=a.through_real_m.to_numpy()+1j*a.through_imag_m.to_numpy()
        ax.plot(a.f_Hz/1e6,np.angle(pred/ref,deg=True),color=c,linestyle=ls,label=m+(' ideal' if v=='ideal' else ' + bridge L'))
ax.set_title('(d) Through-phase residual versus FEKO');ax.set_ylabel('Phase difference (deg)');ax.legend(fontsize=8)
for ax in axs.ravel():ax.set_xlabel('Frequency (MHz)')
fig.savefig(P/'endpoint_comparison.png',dpi=220);fig.savefig(P/'endpoint_comparison.pdf');plt.close(fig)
print('HASH',len(manifest));print(mins.to_string(index=False))
checks=json.loads((E/'mtl_zero_bridge_checks.json').read_text())
print('ZERO-BRIDGE max absolute complex delta',max(r[k] for r in checks for k in ('NEXT','FEXT')))
