"""Existing-data audit only. Does not call an EM/MTL solver or fit parameters."""
from pathlib import Path
import csv,json,hashlib
import numpy as np,pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
P=Path(__file__).resolve().parent;ROOT=P.parent
plt.rcParams.update({'font.family':'Times New Roman','mathtext.fontset':'stix','font.size':9,'savefig.dpi':220})
F=P/'figures';F.mkdir(exist_ok=True)
files={'FEKO':ROOT/'center_grounded_full_20261123/results/feko_responses.csv','MTL':ROOT/'center_grounded_full_20261123/results/mtl_responses.csv','ablation':ROOT/'endpoint_return_audit_20261123/results/ablation_responses.csv'}
sources={k:hashlib.sha256(f.read_bytes()).hexdigest() for k,f in files.items()}
raw=pd.read_csv(files['FEKO']);fe=raw[(raw.kind=='AA')&(raw.variant=='M2')&(raw['mode']=='CM')].sort_values('index')
raw=pd.read_csv(files['MTL']);ab=pd.read_csv(files['ablation'])
data={'FEKO':fe}
for method in ('DG-MTL','GI-MTL'):
    data[method]=raw[(raw.kind=='AA')&(raw.variant=='geometry_L')&(raw['mode']=='CM')&(raw.method==method)].sort_values('index')
def z(d,key):return d[key+'_real'].to_numpy()+1j*d[key+'_imag'].to_numpy()
def db(z0):return 20*np.log10(np.maximum(abs(z0),1e-16))
def scalar(row,key):return complex(row[key+'_real'],row[key+'_imag'])
def phase(z0):
    p=np.angle(z0,deg=True);p[np.flatnonzero(abs(np.diff(p))>180)+1]=np.nan;return p
rows=[];windows=[];contrast=[]
for method in ('DG-MTL','GI-MTL'):
    mt=data[method]
    for i in (27,54,82):
        a=fe[fe['index']==i].iloc[0];b=mt[mt['index']==i].iloc[0]
        d0=ab[(ab.method==method)&(ab['mode']=='CM')&(ab['index']==i)&(ab.variant=='no_cross_pair_L')].iloc[0]
        for channel in ('NEXT_c','FEXT_c'):
            ha=scalar(a,channel);hb=scalar(b,channel);v0=scalar(d0,channel)*scalar(d0,'drive_c');v1=hb*scalar(b,'drive_c');dv=v1-v0
            rows.append(dict(method=method,index=i,f_Hz=a.f_Hz,channel=channel,FEKO_dB=db(ha),MTL_dB=db(hb),MTL_minus_FEKO_dB=db(hb/ha),phase_error_deg=np.angle(hb/ha,deg=True),drive_error_dB=db(scalar(b,'drive_c')/scalar(a,'drive_c')),drive_phase_error_deg=np.angle(scalar(b,'drive_c')/scalar(a,'drive_c'),deg=True),no_cross_pair_dB=db(scalar(d0,channel))))
            contrast.append(dict(method=method,index=i,f_Hz=a.f_Hz,channel=channel,contrast_over_no_cross_pair_abs=abs(dv/v0),contrast_over_no_cross_pair_phase_deg=np.angle(dv/v0,deg=True),full_victim_real_V=v1.real,full_victim_imag_V=v1.imag,no_cross_victim_real_V=v0.real,no_cross_victim_imag_V=v0.imag,ablation_difference_real_V=dv.real,ablation_difference_imag_V=dv.imag))
    for number,(lo,hi) in enumerate(((.5,.85),(1.2,1.55),(1.9,2.25)),1):
        for channel in ('NEXT_c','FEXT_c'):
            for label,d in [('FEKO',fe),(method,mt)]:
                m=(d.f_Hz>=lo*1e9)&(d.f_Hz<=hi*1e9);v=z(d,channel);indices=np.flatnonzero(m);j=indices[np.argmax(abs(v[indices]))]
                windows.append(dict(method=label,window=number,low_Hz=lo*1e9,high_Hz=hi*1e9,channel=channel,index=int(d['index'].iloc[j]),peak_frequency_MHz=d.f_Hz.iloc[j]/1e6,peak_dB=db(v[j])))
pd.DataFrame(rows).to_csv(P/'CM_at_FEKO_peaks.csv',index=False)
pd.DataFrame(windows).drop_duplicates().to_csv(P/'CM_window_peaks.csv',index=False)
pd.DataFrame(contrast).to_csv(P/'CM_ablation_cancellation.csv',index=False)
(P/'existing_source_hashes.json').write_text(json.dumps(sources,indent=2))
fig,ax=plt.subplots(2,2,figsize=(10.5,6.4),sharex=True)
colors={'FEKO':'black','DG-MTL':'#0072B2','GI-MTL':'#D55E00'}
for col,channel in enumerate(('NEXT_c','FEXT_c')):
    for method,d in data.items():
        v=z(d,channel);ax[0,col].plot(d.f_Hz/1e9,db(v),color=colors[method],label=method);ax[1,col].plot(d.f_Hz/1e9,phase(v),color=colors[method])
    for i in (27,54,82):
        j=int(np.flatnonzero(fe['index'].to_numpy()==i)[0]);ax[0,col].plot(fe.f_Hz.iloc[j]/1e9,db(z(fe,channel)[j]),'ko',ms=4)
    ax[0,col].set_title('AA | CM to CM | '+channel.split('_')[0]);ax[0,col].set_ylabel('Loaded-gap voltage transfer (dB)');ax[1,col].set_ylabel('Phase (deg)');ax[1,col].set_xlabel('Frequency (GHz)')
for a0 in ax.flat:a0.grid(alpha=.2)
ax[0,0].legend(fontsize=8);fig.tight_layout()
for ext in ('png','pdf'):fig.savefig(F/('CM_baseline_focus.'+ext),bbox_inches='tight')
plt.close(fig)
fig,ax=plt.subplots(2,1,figsize=(8,5),sharex=True)
for method,d in data.items():
    ax[0].plot(d.f_Hz/1e9,db(z(d,'drive_c')),color=colors[method],label=method)
    ax[1].plot(d.f_Hz/1e9,db(z(d,'NEXT_c')*z(d,'drive_c')),color=colors[method])
ax[0].set_ylabel('Drive common voltage (dBV)');ax[0].legend(fontsize=8)
ax[1].set_ylabel('Victim near common voltage (dBV)');ax[1].set_xlabel('Frequency (GHz)')
for a0 in ax:a0.grid(alpha=.2)
fig.tight_layout()
for ext in ('png','pdf'):fig.savefig(F/('CM_denominator_check.'+ext),bbox_inches='tight')
plt.close(fig)
print(pd.DataFrame(rows)[['method','index','channel','FEKO_dB','MTL_dB','no_cross_pair_dB','drive_error_dB']].to_string(index=False))
