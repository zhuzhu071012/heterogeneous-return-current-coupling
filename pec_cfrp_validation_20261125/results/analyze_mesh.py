"""Observed mesh changes are numerical indicators, not confidence bounds."""
from pathlib import Path
import numpy as np,pandas as pd,json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
P=Path(__file__).resolve().parent
plt.rcParams.update({'font.family':'Times New Roman','mathtext.fontset':'stix','font.size':9,'savefig.dpi':220})
b3=pd.read_csv(P/'stage2_B3_feko.csv');old=pd.read_csv(P.parent/'cm_repair_20261124/control_responses.csv');b2p=pd.concat([pd.read_csv(P/'stage2_B2_feko.csv'),old[old.plane=='finite_PEC']]);b2c=pd.read_csv(P.parent/'center_grounded_full_20261123/results/feko_responses.csv');b2c=b2c[(b2c.kind=='CC')&(b2c.variant=='M2')];pred=pd.read_csv(P/'stage2_models.csv');pure=pd.read_csv(P/'stage1_refined18_model.csv')
def sel(d):return d[d['mode']=='CM'].set_index('index').sort_index()
def z(d,k):return d[k+'_real'].to_numpy()+1j*d[k+'_imag'].to_numpy()
def s(d,ids):return 2*sum(z(d,'port'+str(i)) for i in ids)
def db(x):return 20*np.log10(np.maximum(abs(x),1e-16))
fp=sel(b3[b3.boundary=='finite_PEC']);fc=sel(b3[b3.boundary=='finite_CFRP']);idx=fc.index;cp=sel(b2p).loc[idx];cc=sel(b2c).loc[idx];pg=sel(pure).loc[idx];rows=[];mesh=[]
fig,ax=plt.subplots(2,2,figsize=(10,6.4),sharex=True)
for col,(name,ids) in enumerate([('Scc31',(5,6)),('Scc41',(7,8))]):
    truth=s(fc,ids)-s(fp,ids);truth0=s(cc,ids)-s(cp,ids);u=truth-truth0
    ax[0,col].plot(fc.f_Hz/1e9,db(truth0),'ko',ms=4,label='FEKO material delta, B2');ax[0,col].plot(fc.f_Hz/1e9,db(truth),'kx',ms=6,label='FEKO material delta, B3')
    ax[1,col].semilogy(fc.f_Hz/1e9,abs(u),'ko-',ms=4,label='Observed B3 - B2 delta change')
    for method,color in [('DG-MTL','#D55E00'),('GI-MTL','#009E73')]:
        d=sel(pred[pred.method==method]).loc[idx];v=s(d,ids)-s(pg,ids);e=v-truth
        ax[0,col].plot(fc.f_Hz/1e9,db(v),'--',color=color,label=method+' predicted delta');ax[1,col].semilogy(fc.f_Hz/1e9,abs(e),'s--',color=color,ms=3,label=method+' material error')
        for j,i in enumerate(idx):rows.append(dict(method=method,index=int(i),f_Hz=float(fc.f_Hz.iloc[j]),channel=name,material_delta_abs=float(abs(truth[j])),observed_delta_mesh_change=float(abs(u[j])),model_increment_error_abs=float(abs(e[j])),signal_over_grid_change=float(abs(truth[j])/max(abs(u[j]),1e-300)),error_over_grid_change=float(abs(e[j])/max(abs(u[j]),1e-300))))
    for boundary,coarse,fine in [('PEC',cp,fp),('CFRP',cc,fc)]:
        for ch in ('NEXT_c','FEXT_c'):
            r=z(fine,ch)/z(coarse,ch);mesh.append(dict(boundary=boundary,channel=ch,points=len(idx),max_abs_dB=float(max(abs(db(r)))),max_abs_phase_deg=float(max(abs(np.angle(r,deg=True)))),relative_complex_L2=float(np.linalg.norm(z(fine,ch)-z(coarse,ch))/np.linalg.norm(z(coarse,ch)))))
    ax[0,col].set_title('Paired material increment | '+name);ax[0,col].set_ylabel('|Delta Scc| (dB)');ax[1,col].set_ylabel('Complex absolute error / change');ax[1,col].set_xlabel('Frequency (GHz)')
for a in ax.flat:a.grid(alpha=.2)
ax[0,0].legend(fontsize=7);ax[1,0].legend(fontsize=7);fig.tight_layout()
for ext in ('png','pdf'):fig.savefig(P/'figures'/('material_error_vs_mesh.'+ext),bbox_inches='tight')
plt.close(fig);pd.DataFrame(rows).to_csv(P/'material_mesh_pointwise.csv',index=False);pd.DataFrame(mesh).drop_duplicates().to_csv(P/'finite_board_mesh_changes.csv',index=False)
print(pd.DataFrame(mesh).drop_duplicates().to_string(index=False))
