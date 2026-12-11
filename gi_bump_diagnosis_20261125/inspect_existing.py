"""Postprocess archived data only; do not solve new networks locally."""
from pathlib import Path
import json
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
P=Path(__file__).resolve().parent;B=P.parent/'four_board_unified_20261125'
a=pd.read_csv(B/'results/unified_predictions.csv');feko=pd.read_csv(B/'results/feko_reused.csv');pure=pd.read_csv(B/'inputs/PEC_model.csv')
refs=json.loads((B/'inputs/material_references.json').read_text());zs=json.loads((B/'results/hybrid_Z_new.json').read_text());gs=json.loads((B/'inputs/dynamic_PEC_Z.json').read_text())
def cv(r,k):return complex(r[k+'_real'],r[k+'_imag'])
def mat(d,prefix=''):return np.array(d[prefix+'real'])+1j*np.array(d[prefix+'imag'])
rows=[]
for kind in ('CC','AC','CA'):
    d=a[(a.kind==kind)&(a['mode']=='CM')&(a.method=='GI-MTL')].set_index('index')
    ff=feko[(feko.kind==kind)&(feko['mode']=='CM')].set_index('index')
    for i,r in d.iterrows():
        g=mat(gs[str(i)]);z0=mat(refs[f'GI-MTL_{i}'],'reference_')
        delta=mat(zs[f'GI-MTL_{kind}_{i}'])-g if kind!='CC' else None
        # CC's full hybrid port matrix was saved at only three check indices.
        row=dict(kind=kind,index=i,f_Hz=r.f_Hz,GI_FEXT_dB=20*np.log10(abs(cv(r,'FEXT_c'))),FEKO_FEXT_dB=20*np.log10(abs(cv(ff.loc[i],'FEXT_c'))),drive_abs=abs(cv(r,'drive_c')),output_abs=abs((cv(r,'port7')+cv(r,'port8'))/2),reference_Z_norm=float(np.linalg.norm(z0)),PEC_Z_norm=float(np.linalg.norm(g)),delta_Z_norm=float(np.linalg.norm(delta)) if delta is not None else None)
        rows.append(row)
data=pd.DataFrame(rows);data.to_csv(P/'existing_diagnostic.csv',index=False)
print(data[(data.kind=='CC')&data['index'].isin([28,29,30,31,32,58,59,60,61,62,88,89,90,91,92])][['index','f_Hz','GI_FEXT_dB','FEKO_FEXT_dB','drive_abs','output_abs']].to_string(index=False))
print(data[(data.kind=='AC')&data['index'].isin([28,29,30,31,32,58,59,60,61,62,88,89,90,91,92])][['index','reference_Z_norm','PEC_Z_norm','delta_Z_norm']].to_string(index=False))
plt.rcParams.update({'font.family':'Times New Roman','mathtext.fontset':'stix','font.size':10})
fig,ax=plt.subplots(1,3,figsize=(11,3.4),sharey=True)
for k,(lo,hi) in enumerate(((.68,.85),(1.43,1.59),(2.18,2.35))):
    for method,color,label in [('FEKO','black','FEKO'),('GI-MTL','#D55E00','Dynamic PEC + GI'),('DG-MTL','#0072B2','Dynamic PEC + DG')]:
        d=(feko if method=='FEKO' else a);d=d[(d.kind=='CC')&(d['mode']=='CM')&(d.method==method)].sort_values('index');x=d.f_Hz.to_numpy()/1e9;v=d.FEXT_c_real.to_numpy()+1j*d.FEXT_c_imag.to_numpy();m=(x>=lo)&(x<=hi)
        ax[k].plot(x[m],20*np.log10(abs(v[m])),'o-',ms=3,lw=1.4,color=color,label=label)
    ax[k].set_xlabel('Frequency (GHz)');ax[k].grid(alpha=.25)
ax[0].set_ylabel('CM FEXT voltage transfer (dB)');ax[0].legend(fontsize=7);fig.tight_layout()
for ext in ('png','pdf'):fig.savefig(P/('CC_FEXT_bump_samples.'+ext),dpi=220,bbox_inches='tight')
plt.close(fig)
