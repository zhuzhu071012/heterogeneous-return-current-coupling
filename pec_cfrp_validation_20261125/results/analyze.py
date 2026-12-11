"""Postprocess only: separate PEC accuracy, total CFRP error, material increment."""
from pathlib import Path
import json
import numpy as np,pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
P=Path(__file__).resolve().parent;F=P/'figures';F.mkdir(exist_ok=True)
plt.rcParams.update({'font.family':'Times New Roman','mathtext.fontset':'stix','font.size':9,'savefig.dpi':220})
oldff=pd.read_csv(P.parent/'center_grounded_full_20261123/results/feko_responses.csv');cc=oldff[(oldff.kind=='CC')&(oldff.variant=='M2')]
oldpec=pd.read_csv(P.parent/'cm_repair_20261124/control_responses.csv');pec=pd.concat([pd.read_csv(P/'stage2_B2_feko.csv'),oldpec[oldpec.plane=='finite_PEC']])
wire=pd.read_csv(P/'stage1_refined18_model.csv');hy=pd.read_csv(P/'stage2_models.csv');refnew=pd.read_csv(P/'stage1_new_feko.csv')
def sel(d,mode='CM'):return d[d['mode']==mode].sort_values('index')
def z(d,k):return d[k+'_real'].to_numpy()+1j*d[k+'_imag'].to_numpy()
def scc(d,k):
    ids={'Scc11':(1,2),'Scc21':(3,4),'Scc31':(5,6),'Scc41':(7,8)}[k]
    return 2*sum(z(d,'port'+str(i)) for i in ids)-(1 if k=='Scc11' else 0)
def value(d,k):return scc(d,k) if k.startswith('Scc') else z(d,k)
def db(v):return 20*np.log10(np.maximum(abs(v),1e-16))
def phase(v):
    p=np.angle(v,deg=True);p[np.flatnonzero(abs(np.diff(p))>180)+1]=np.nan;return p
def metric(a,b):
    return dict(relative_complex_L2=float(np.linalg.norm(a-b)/np.linalg.norm(b)),median_abs_dB=float(np.median(abs(db(a/b)))),max_abs_dB=float(max(abs(db(a/b)))),median_abs_phase_deg=float(np.median(abs(np.angle(a/b,deg=True)))),max_abs_phase_deg=float(max(abs(np.angle(a/b,deg=True)))))
def savefig(fig,name):
    fig.tight_layout()
    for ext in ('png','pdf'):fig.savefig(F/(name+'.'+ext),bbox_inches='tight')
    plt.close(fig)
sets={'Pure dynamic PEC':wire,'Dynamic PEC + DG':hy[hy.method=='DG-MTL'],'Dynamic PEC + GI':hy[hy.method=='GI-MTL']}
total=[];increments=[];decomp=[];bands=[('full',0,3e9),('1-250MHz',0,250e6),('250-1000MHz',250e6,1e9),('1-2.5GHz',1e9,3e9)]
for mode in ('CM','DM'):
    a=sel(cc,mode);b=sel(pec,mode);g=sel(wire,mode);assert len(a)==len(b)==len(g)==100
    for label,frame in sets.items():
        d=sel(frame,mode)
        for band,lo,hi in bands:
            mask=(a.f_Hz.to_numpy()>lo)&(a.f_Hz.to_numpy()<=hi)
            for ch in (('NEXT_c','FEXT_c','Scc11','Scc21','Scc31','Scc41') if mode=='CM' else ('NEXT_d','FEXT_d')):
                total.append(dict(method=label,mode=mode,band=band,points=int(sum(mask)),channel=ch,**metric(value(d,ch)[mask],value(a,ch)[mask])))
            if mode=='CM' and label!='Pure dynamic PEC':
                for ch in ('Scc31','Scc41','NEXT_c','FEXT_c'):
                    truth=(value(a,ch)-value(b,ch))[mask];pred=(value(d,ch)-value(g,ch))[mask]
                    e0=(value(g,ch)-value(b,ch))[mask];ed=pred-truth;et=(value(d,ch)-value(a,ch))[mask]
                    increments.append(dict(method=label,band=band,points=int(sum(mask)),channel=ch,relative_increment_L2=float(np.linalg.norm(ed)/np.linalg.norm(truth)),signal_norm=float(np.linalg.norm(truth)),predicted_norm=float(np.linalg.norm(pred)),pass_increment_target=bool(np.linalg.norm(ed)/np.linalg.norm(truth)<=.3)))
                    decomp.append(dict(method=label,band=band,channel=ch,PEC_background_error_norm=float(np.linalg.norm(e0)),material_error_norm=float(np.linalg.norm(ed)),total_error_norm=float(np.linalg.norm(et)),error_cancellation_cosine=float(np.real(np.vdot(e0,ed))/max(np.linalg.norm(e0)*np.linalg.norm(ed),1e-300)),decomposition_residual=float(np.linalg.norm(et-e0-ed))))
pd.DataFrame(total).to_csv(P/'total_errors.csv',index=False);pd.DataFrame(increments).to_csv(P/'material_increment_errors.csv',index=False);pd.DataFrame(decomp).to_csv(P/'error_decomposition.csv',index=False)
colors={'FEKO CFRP':'black','Pure dynamic PEC':'#0072B2','Dynamic PEC + DG':'#D55E00','Dynamic PEC + GI':'#009E73'}
fig,ax=plt.subplots(2,2,figsize=(10.5,6.5),sharex=True)
for col,ch in enumerate(('NEXT_c','FEXT_c')):
    for (label,frame),ls in zip([('FEKO CFRP',cc)]+list(sets.items()),('-',':','--','-.')):
        d=sel(frame);v=z(d,ch);ax[0,col].plot(d.f_Hz/1e9,db(v),ls=ls,color=colors[label],label=label.replace('FEKO CFRP','FEKO CFRP (B2)'));ax[1,col].plot(d.f_Hz/1e9,phase(v),ls=ls,color=colors[label])
    ax[0,col].set_title('Isotropic CFRP | CM '+ch.split('_')[0]);ax[0,col].set_ylabel('Loaded-gap voltage transfer (dB)');ax[1,col].set_ylabel('Phase (deg)');ax[1,col].set_xlabel('Frequency (GHz)')
for a0 in ax.flat:a0.grid(alpha=.2)
ax[0,0].legend(fontsize=7);savefig(fig,'CFRP_total_comparison')
fig,ax=plt.subplots(2,2,figsize=(10.5,6.5),sharex=True)
a,b,g=sel(cc),sel(pec),sel(wire)
for col,ch in enumerate(('Scc31','Scc41')):
    truth=scc(a,ch)-scc(b,ch);ax[0,col].plot(a.f_Hz/1e9,db(truth),'k',label='FEKO CFRP - finite PEC');ax[1,col].plot(a.f_Hz/1e9,phase(truth),'k')
    for label in ('Dynamic PEC + DG','Dynamic PEC + GI'):
        d=sel(sets[label]);pred=scc(d,ch)-scc(g,ch);ax[0,col].plot(d.f_Hz/1e9,db(pred),'--',color=colors[label],label=label+' increment');ax[1,col].plot(d.f_Hz/1e9,phase(pred),'--',color=colors[label])
    ax[0,col].set_title('Material increment | '+ch);ax[0,col].set_ylabel('|Delta Scc| (dB)');ax[1,col].set_ylabel('Delta Scc phase (deg)');ax[1,col].set_xlabel('Frequency (GHz)')
for a0 in ax.flat:a0.grid(alpha=.2)
ax[0,0].legend(fontsize=7);savefig(fig,'CFRP_material_increment')
fig,ax=plt.subplots(2,2,figsize=(10.5,6.5),sharex=True)
for col,ch in enumerate(('NEXT_c','FEXT_c')):
    for label,frame,ls in [('FEKO PEC 96',pd.concat([refnew[refnew.main_segments==96],oldpec[(oldpec.plane=='infinite_PEC')&(oldpec.variant=='M3')]]),'--'),('FEKO PEC 108',refnew[refnew.main_segments==108],'-'),('Dynamic PEC refined18',wire,'-.')]:
        d=sel(frame);v=z(d,ch);ax[0,col].plot(d.f_Hz/1e9,db(v),ls,label=label);ax[1,col].plot(d.f_Hz/1e9,phase(v),ls)
    ax[0,col].set_title('Stage 1 | infinite PEC | '+ch.split('_')[0]);ax[0,col].set_ylabel('Transfer (dB)');ax[1,col].set_ylabel('Phase (deg)');ax[1,col].set_xlabel('Frequency (GHz)')
for a0 in ax.flat:a0.grid(alpha=.2)
ax[0,0].legend(fontsize=8);savefig(fig,'PEC_independent_validation')
print(pd.DataFrame(increments).query("band=='full' and channel in ['Scc31','Scc41']").to_string(index=False))
print(pd.DataFrame(decomp).query("band=='full' and channel in ['Scc31','Scc41']").to_string(index=False))
