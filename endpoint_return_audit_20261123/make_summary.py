"""Plot audited CSVs only; no field solve, parameter extraction or fitting."""
from pathlib import Path
import hashlib, json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

P=Path(__file__).resolve().parent
plt.rcParams.update({'font.family':'Times New Roman','mathtext.fontset':'stix','font.size':9,'savefig.dpi':200})
c=pd.read_csv(P/'endpoint_charge.csv');s=pd.read_csv(P/'surface_current_metrics.csv')
a=pd.read_csv(P/'ablation_metrics.csv');power=pd.read_csv(P/'power_split.csv')
r=pd.read_csv(P/'results/field_responses.csv');rows=[]
for i in (26,82):
    lo=r[(r['index']==i)&(r.ground_segments==3)].iloc[0]
    hi=r[(r['index']==i)&(r.ground_segments==6)].iloc[0]
    for channel in ('drive_c','NEXT_c','FEXT_c'):
        z0=complex(lo[channel+'_real'],lo[channel+'_imag'])
        z1=complex(hi[channel+'_real'],hi[channel+'_imag'])
        rows.append(dict(index=i,f_Hz=lo.f_Hz,channel=channel,change_dB=20*np.log10(abs(z1/z0)),change_phase_deg=np.angle(z1/z0,deg=True),relative_complex_change=abs(z1-z0)/abs(z1)))
pd.DataFrame(rows).to_csv(P/'ground_mesh_port_changes.csv',index=False)

fig,ax=plt.subplots(2,2,figsize=(10,6.4))
for b,label in [(8,'Drive near'),(9,'Drive far'),(10,'Victim near'),(11,'Victim far')]:
    d=c[(c.branch==b)&(c.ground_segments==3)].sort_values('index')
    ax[0,0].semilogy(d.f_Hz/1e9,100*d.charge_current_over_branch_current,'o-',ms=3,label=label)
ax[0,0].set_ylabel(r'$\omega|Q|/|\bar I|$ (%)');ax[0,0].set_title('(a) Ground-lead charging scale')
ax[0,0].legend(fontsize=7,ncol=2)
variants=['full_L','no_cross_end_L','no_cross_pair_L','self_only_L']
labels=['Full L','No cross-end M','No cross-pair M','Self L only']
x=np.arange(len(variants))
for j,(method,channel,label) in enumerate([('DG-MTL','NEXT_c','DG NEXT'),('DG-MTL','FEXT_c','DG FEXT'),('GI-MTL','NEXT_c','GI NEXT'),('GI-MTL','FEXT_c','GI FEXT')]):
    d=a[(a.method==method)&(a['mode']=='CM')&(a.channel==channel)].set_index('variant').loc[variants]
    ax[0,1].bar(x+(j-1.5)*.18,d.relative_complex_L2_vs_FEKO,width=.18,label=label)
ax[0,1].set_xticks(x,labels,fontsize=7);ax[0,1].set_ylabel('Relative complex L2 error')
ax[0,1].set_title('(b) Diagnostic ablations; not repairs');ax[0,1].legend(fontsize=7,ncol=2)
for region,h,label in [('central_40_to_200mm',4,'Central'),('end_regions',4,'Ends, exclude 4 mm'),('end_regions',8,'Ends, exclude 8 mm')]:
    d=s[(s.ground_segments==3)&(s.region==region)&(s.excluded_contact_radius_mm==h)].sort_values('index')
    ax[1,0].plot(d.f_Hz/1e9,100*d.transverse_spatial_L2_fraction,'o-',ms=3,label=label)
ax[1,0].set_ylabel(r'Spatial $\eta_y$ (%)');ax[1,0].set_title('(c) Transverse plate current; not power')
ax[1,0].legend(fontsize=7)
d=power[(power.ground_segments==3)&(power['index']!=0)].sort_values('index')
ax[1,1].plot(d.f_Hz/1e9,100*d.radiated_over_available,'o-',label='Radiated')
ax[1,1].plot(d.f_Hz/1e9,100*d.ohmic_over_available,'s-',label='Plate ohmic')
ax[1,1].set_ylabel('Power / available source power (%)');ax[1,1].set_title('(d) Energy channels at selected frequencies')
ax[1,1].legend(fontsize=7)
for i,j in [(0,0),(1,0),(1,1)]:ax[i,j].set_xlabel('Frequency (GHz)')
for a0 in ax.flat:a0.grid(alpha=.2,axis='y');a0.set_axisbelow(True)
fig.tight_layout()
for ext in ('png','pdf'):fig.savefig(P/'figures'/('audit_summary.'+ext),bbox_inches='tight')
plt.close(fig)

# Separate postprocessed manifest; never overwrite the raw evidence manifest.
paths=sorted([q for q in P.iterdir() if q.suffix in ('.csv','.md','.py','.json') and q.name not in ('analysis_manifest.json',)]+list((P/'figures').glob('*')))
manifest={q.relative_to(P).as_posix():hashlib.sha256(q.read_bytes()).hexdigest() for q in paths if q.is_file()}
(P/'analysis_manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf8')
print(json.dumps({'postprocessed_files_hashed':len(manifest),'ground_mesh_max_abs_dB':max(abs(q['change_dB']) for q in rows if q['channel']!='drive_c'),'ground_mesh_max_abs_phase_deg':max(abs(q['change_phase_deg']) for q in rows if q['channel']!='drive_c')},indent=2))
