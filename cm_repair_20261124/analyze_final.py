"""Compare complete complex data without changing any model parameters."""
from pathlib import Path
import json,hashlib
import numpy as np,pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
P=Path(__file__).resolve().parent;F=P/'figures';F.mkdir(exist_ok=True)
plt.rcParams.update({'font.family':'Times New Roman','mathtext.fontset':'stix','font.size':9,'savefig.dpi':230})
oldf=pd.read_csv(P.parent/'center_grounded_full_20261123/results/feko_responses.csv')
oldm=pd.read_csv(P.parent/'center_grounded_full_20261123/results/mtl_responses.csv')
fe=oldf[(oldf.kind=='AA')&(oldf.variant=='M2')].sort_values(['mode','index'])
baseline=oldm[(oldm.kind=='AA')&(oldm.variant=='geometry_L')]
new=pd.read_csv(P/'matched_sweep_r1.csv');wire=pd.read_csv(P/'wire_sweep_r1.csv');wr0=pd.read_csv(P/'wire_sweep.csv');ctrl=pd.read_csv(P/'control_responses.csv')
inf=ctrl[(ctrl.plane=='infinite_PEC')&(ctrl.variant=='M2')]
def z(d,k):return d[k+'_real'].to_numpy()+1j*d[k+'_imag'].to_numpy()
def db(v):return 20*np.log10(np.maximum(abs(v),1e-16))
def phase(v):
    p=np.angle(v,deg=True);p[np.flatnonzero(abs(np.diff(p))>180)+1]=np.nan;return p
def finish(fig,name):
    fig.tight_layout()
    for ext in ('png','pdf'):fig.savefig(F/(name+'.'+ext),bbox_inches='tight')
    plt.close(fig)
def get(frame,mode='CM'):return frame[frame['mode']==mode].sort_values('index')
sets={'FEKO':fe,'DG original':baseline[baseline.method=='DG-MTL'],'GI original':baseline[baseline.method=='GI-MTL'],'DG + dynamic Green':new[new.method=='DG-MTL'],'GI + dynamic Green':new[new.method=='GI-MTL'],'Wire dynamic PEC':wire[wire.variant=='dynamic_r1_m10'],'Wire static PEC':wr0[wr0.variant=='m10_static']}
def values(d,k):
    if k.startswith('Scc'):
        a={'Scc11':(0,1),'Scc21':(2,3),'Scc31':(4,5),'Scc41':(6,7)}[k]
        return 2*(z(d,f'port{a[0]+1}')+z(d,f'port{a[1]+1}'))-(1 if k=='Scc11' else 0)
    return z(d,k)
def measure(v,b):
    ratio=v/b
    return dict(relative_complex_L2=float(np.linalg.norm(v-b)/np.linalg.norm(b)),median_abs_dB=float(np.median(abs(db(ratio)))),max_abs_dB=float(max(abs(db(ratio)))),median_abs_phase_deg=float(np.median(abs(np.angle(ratio,deg=True)))),max_abs_phase_deg=float(max(abs(np.angle(ratio,deg=True)))),max_absolute_complex_error=float(max(abs(v-b))))
metrics=[];peaks=[];complex_rows=[]
for mode in ('CM','DM'):
    for refname,refframe in [('finite_Al',fe),('infinite_PEC',inf)]:
        ref=get(refframe,mode)
        for method,frame in sets.items():
            d=get(frame,mode)
            assert len(d)==100 and np.array_equal(d['index'],ref['index'])
            channels=['NEXT_c','FEXT_c','drive_c','Scc11','Scc21','Scc31','Scc41'] if mode=='CM' else ['NEXT_d','FEXT_d','drive_d']
            for channel in channels:
                v=values(d,channel);b=values(ref,channel);metrics.append(dict(method=method,mode=mode,reference=refname,channel=channel,**measure(v,b)))
    for method,frame in sets.items():
        d=get(frame,mode)
        for channel in (('NEXT_c','FEXT_c') if mode=='CM' else ('NEXT_d','FEXT_d')):
            v=z(d,channel)
            for number,(lo,hi) in enumerate(((.5,.85),(1.2,1.55),(1.9,2.25)),1):
                ids=np.flatnonzero((d.f_Hz>=lo*1e9)&(d.f_Hz<=hi*1e9));j=ids[np.argmax(abs(v[ids]))]
                peaks.append(dict(method=method,mode=mode,channel=channel,window=number,index=int(d['index'].iloc[j]),peak_MHz=d.f_Hz.iloc[j]/1e6,peak_dB=float(db(v[j]))))
        for _,row in d.iterrows():complex_rows.append(dict(label=method,**row.to_dict()))
pd.DataFrame(metrics).to_csv(P/'final_metrics.csv',index=False);pd.DataFrame(peaks).to_csv(P/'final_peak_windows.csv',index=False);pd.DataFrame(complex_rows).to_csv(P/'comparison_complex.csv',index=False)

# Convergence and physical-control changes, never presented as full-band convergence.
controls=[]
for v0,v1,label in [('dynamic_r1_m10','dynamic_r1_m14','basis 10 to 14'),('dynamic_r1_m14','dynamic_r1_m14_fine','quadrature refinement'),('dynamic_r1_m10','dynamic_r1_no_end_charge','omit end charging modes')]:
    lo=get(wire[wire.variant==v0]).set_index('index');hi=get(wire[wire.variant==v1]).set_index('index');ll=lo.loc[hi.index]
    for ch in ('NEXT_c','FEXT_c','drive_c'):controls.append(dict(control=label,channel=ch,points=len(hi),**measure(z(hi,ch),z(ll,ch))))
lo=get(inf).set_index('index');hi=get(ctrl[(ctrl.plane=='infinite_PEC')&(ctrl.variant=='M3')]).set_index('index')
for ch in ('NEXT_c','FEXT_c','drive_c'):controls.append(dict(control='FEKO wire/ground refinement',channel=ch,points=len(hi),**measure(z(hi,ch),z(lo.loc[hi.index],ch))))
pd.DataFrame(controls).to_csv(P/'numerical_controls.csv',index=False)

cm={k:get(v) for k,v in sets.items()};colors={'FEKO':'black','DG original':'#0072B2','GI original':'#D55E00','DG + dynamic Green':'#0072B2','GI + dynamic Green':'#D55E00'}
fig,ax=plt.subplots(2,2,figsize=(10,6.4),sharex=True,sharey=True)
for row,methods in enumerate([('FEKO','DG original','GI original'),('FEKO','DG + dynamic Green','GI + dynamic Green')]):
    for col,ch in enumerate(('NEXT_c','FEXT_c')):
        for label,ls in zip(methods,('-','--','-.')):
            d=cm[label];ax[row,col].plot(d.f_Hz/1e9,db(z(d,ch)),color=colors[label],ls=ls,lw=1.5,label=label)
        ax[row,col].set_title(('Original' if row==0 else 'Dynamic correction')+' | CM '+ch.split('_')[0]);ax[row,col].set_ylim(-80,-15);ax[row,col].grid(alpha=.22)
        if col==0:ax[row,col].set_ylabel('Loaded-gap voltage transfer (dB)')
        if row==1:ax[row,col].set_xlabel('Frequency (GHz)')
    ax[row,0].legend(fontsize=8)
finish(fig,'CM_before_after')
fig,ax=plt.subplots(2,2,figsize=(10,6.4),sharex=True)
for col,ch in enumerate(('NEXT_c','FEXT_c')):
    for label,ls in [('FEKO','-'),('DG + dynamic Green','--'),('GI + dynamic Green','-.')]:
        d=cm[label];v=z(d,ch);ax[0,col].plot(d.f_Hz/1e9,db(v),color=colors[label],ls=ls,label=label);ax[1,col].plot(d.f_Hz/1e9,phase(v),color=colors[label],ls=ls)
    ax[0,col].set_title('CM '+ch.split('_')[0]);ax[0,col].set_ylabel('Transfer (dB)');ax[1,col].set_ylabel('Phase (deg)');ax[1,col].set_xlabel('Frequency (GHz)')
for a in ax.flat:a.grid(alpha=.22)
ax[0,0].legend(fontsize=8);finish(fig,'CM_corrected_magnitude_phase')
fig,ax=plt.subplots(2,2,figsize=(10,6.4),sharex=True)
for col,ch in enumerate(('NEXT_c','FEXT_c')):
    for label,frame,ls,color in [('FEKO infinite PEC',inf,'-','black'),('Static Green',sets['Wire static PEC'],'--','#D55E00'),('Dynamic Green',sets['Wire dynamic PEC'],'-.','#0072B2')]:
        d=get(frame);v=z(d,ch);ax[0,col].plot(d.f_Hz/1e9,db(v),ls=ls,color=color,label=label);ax[1,col].plot(d.f_Hz/1e9,phase(v),ls=ls,color=color)
    ax[0,col].set_title('Same geometry | CM '+ch.split('_')[0]);ax[0,col].set_ylabel('Transfer (dB)');ax[1,col].set_ylabel('Phase (deg)');ax[1,col].set_xlabel('Frequency (GHz)')
for a in ax.flat:a.grid(alpha=.22)
ax[0,0].legend(fontsize=8);finish(fig,'static_dynamic_control')
fig,ax=plt.subplots(1,2,figsize=(10,3.5))
for col,ch in enumerate(('NEXT_c','FEXT_c')):
    for label,frame,ls,color in [('FEKO finite Al',fe,'-','black'),('FEKO infinite PEC',inf,'--','#0072B2')]:
        d=get(frame);ax[col].plot(d.f_Hz/1e9,db(z(d,ch)),ls=ls,color=color,label=label)
    d=get(ctrl[ctrl.plane=='finite_PEC']);ax[col].plot(d.f_Hz/1e9,db(z(d,ch)),'o',ms=4,color='#D55E00',label='FEKO finite PEC (9 points)')
    ax[col].set_title('CM '+ch.split('_')[0]);ax[col].set_xlabel('Frequency (GHz)');ax[col].set_ylabel('Transfer (dB)');ax[col].grid(alpha=.22)
ax[0].legend(fontsize=8);finish(fig,'plate_boundary_control')

checks=pd.read_json(P/'wire_checks_r1.json');mchecks=pd.read_json(P/'matched_checks_r1.json')
summary=dict(final_CM_metrics=[r for r in metrics if r['reference']=='finite_Al' and r['mode']=='CM' and r['channel'] in ('NEXT_c','FEXT_c') and r['method'] in ('DG original','GI original','DG + dynamic Green','GI + dynamic Green')],max_wire_S_singular=float(checks.S_max_singular.max()),min_internal_radiation_eigenvalue_ohm=float(checks.minimum_radiation_eigenvalue_ohm.min()),max_internal_radiation_eigenvalue_ohm=float(checks.maximum_radiation_eigenvalue_ohm.max()),max_corrected_S_singular=float(mchecks.S_max_singular.max()),max_corrected_port_reciprocity=float(mchecks.port_reciprocity_relative.max()),controls=controls,fitted=False)
(P/'analysis_summary.json').write_text(json.dumps(summary,indent=2),encoding='utf8');print(json.dumps(summary,indent=2))
