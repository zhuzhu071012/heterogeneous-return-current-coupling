"""Local postprocessing only. Complete complex errors; no fits/new field solves."""
from pathlib import Path
import json,hashlib
import numpy as np,pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import FixedLocator,FixedFormatter
P=Path(__file__).resolve().parent;R=P/'results';G=P/'figures';G.mkdir(exist_ok=True)
plt.rcParams.update({'font.family':'Times New Roman','mathtext.fontset':'stix','font.size':9,'savefig.dpi':220})
feko=pd.read_csv(R/'feko_reused.csv');pred=pd.read_csv(R/'unified_predictions.csv')
KINDS=('AA','CC','AC','CA');METHODS=('DG-MTL','GI-MTL')
LABEL={'FEKO':'FEKO (M2 reused)','DG-MTL':'Dynamic PEC + DG','GI-MTL':'Dynamic PEC + GI'}
COLOR={'FEKO':'black','DG-MTL':'#0072B2','GI-MTL':'#D55E00'};STYLE={'FEKO':'-','DG-MTL':'--','GI-MTL':'-.'}
def sel(kind,mode,method):
    d=(feko if method=='FEKO' else pred)
    a=d[(d.kind==kind)&(d['mode']==mode)&(d.method==method)].sort_values('index')
    assert len(a)==100 and list(a['index'])==list(range(100))
    return a
def z(d,k):return d[k+'_real'].to_numpy()+1j*d[k+'_imag'].to_numpy()
def val(d,ch):
    if not ch.startswith('S'):return z(d,ch)
    a,b=(5,6) if ch.endswith('31') else (7,8)
    return 2*(z(d,'port'+str(b))+z(d,'port'+str(a))) if ch.startswith('Scc') else 2*(z(d,'port'+str(b))-z(d,'port'+str(a)))
def db(v):return 20*np.log10(np.maximum(abs(v),1e-16))
def metric(a,b):
    r=a/b;phase=abs(np.angle(r,deg=True));dd=abs(db(r))
    return dict(relative_complex_L2=float(np.linalg.norm(a-b)/np.linalg.norm(b)),mean_abs_dB=float(np.mean(dd)),median_abs_dB=float(np.median(dd)),max_abs_dB=float(max(dd)),mean_abs_phase_deg=float(np.mean(phase)),median_abs_phase_deg=float(np.median(phase)),max_abs_phase_deg=float(max(phase)))
bands=[('full',0,3e9),('1-250MHz',0,250e6),('250-1000MHz',250e6,1e9),('1-2.5GHz',1e9,3e9)]
metrics=[];pointwise=[];contrasts=[];complexout=[]
for kind in KINDS:
    for mode in ('DM','CM'):
        ref=sel(kind,mode,'FEKO');freq=ref.f_Hz.to_numpy();chs=('NEXT_d','FEXT_d') if mode=='DM' else ('NEXT_c','FEXT_c')
        for method in ('FEKO',)+METHODS:
            d=sel(kind,mode,method)
            for i in range(100):
                row=dict(method=LABEL[method],kind=kind,mode=mode,index=i,f_Hz=float(freq[i]))
                for ch in ('NEXT_d','FEXT_d','NEXT_c','FEXT_c'):
                    v=z(d,ch)[i];row[ch+'_real']=v.real;row[ch+'_imag']=v.imag
                for k in range(1,9):row['port'+str(k)+'_real']=float(d.iloc[i]['port'+str(k)+'_real']);row['port'+str(k)+'_imag']=float(d.iloc[i]['port'+str(k)+'_imag'])
                complexout.append(row)
            if method=='FEKO':continue
            for ch in chs:
                a,b=z(d,ch),z(ref,ch)
                for band,lo,hi in bands:
                    mask=(freq>lo)&(freq<=hi);metrics.append(dict(kind=kind,mode=mode,method=method,channel=ch,band=band,points=int(sum(mask)),**metric(a[mask],b[mask])))
                for i in range(100):pointwise.append(dict(kind=kind,mode=mode,method=method,channel=ch,index=i,f_Hz=float(freq[i]),FEKO_dB=float(db(b[i])),prediction_dB=float(db(a[i])),signed_error_dB=float(db(a[i]/b[i])),signed_phase_error_deg=float(np.angle(a[i]/b[i],deg=True)),complex_absolute_error=float(abs(a[i]-b[i]))))
for mode in ('DM','CM'):
    for ka,kb in [('CC','AA'),('AC','AA'),('CA','AA'),('AC','CA')]:
        fa,fb=sel(ka,mode,'FEKO'),sel(kb,mode,'FEKO');freq=fa.f_Hz.to_numpy()
        for method in METHODS:
            pa,pb=sel(ka,mode,method),sel(kb,mode,method)
            for ch in (('NEXT_d','FEXT_d','Sdd31','Sdd41') if mode=='DM' else ('NEXT_c','FEXT_c','Scc31','Scc41')):
                truth=val(fa,ch)-val(fb,ch);prediction=val(pa,ch)-val(pb,ch)
                for band,lo,hi in bands:
                    mask=(freq>lo)&(freq<=hi);t=truth[mask];p=prediction[mask];n=float(np.linalg.norm(t));base=float(np.linalg.norm(val(fb,ch)[mask]));en=float(np.linalg.norm(p-t))
                    contrasts.append(dict(pair=ka+'-'+kb,mode=mode,method=method,channel=ch,band=band,points=int(sum(mask)),reference_delta_norm=n,predicted_delta_norm=float(np.linalg.norm(p)),absolute_delta_error_norm=en,relative_delta_error=en/n if n>1e-14 else None,reference_delta_over_background=n/max(base,1e-300),tiny_reference_delta=bool(n<1e-6*base),absolute_error_over_background=en/max(base,1e-300)))
pd.DataFrame(metrics).to_csv(P/'total_errors.csv',index=False);pd.DataFrame(pointwise).to_csv(P/'pointwise_errors.csv',index=False);pd.DataFrame(contrasts).to_csv(P/'paired_board_changes.csv',index=False);pd.DataFrame(complexout).to_csv(P/'comparison_complex_responses.csv',index=False)
def phase(v):
    # Break wrapped-phase jumps without inventing interpolated numerical values.
    p=np.angle(v,deg=True);p[np.flatnonzero(abs(np.diff(p))>180)+1]=np.nan;return p
def format_axis(a,log):
    a.set_xlabel('Frequency (MHz)' if log else 'Frequency (GHz)');a.grid(alpha=.23)
    if log:
        a.set_xscale('log');a.set_xlim(1,2500);a.xaxis.set_major_locator(FixedLocator([1,10,100,1000,2500]));a.xaxis.set_major_formatter(FixedFormatter(['1','10','100','1000','2500']));a.grid(which='minor',alpha=.09)
def save(fig,n):
    fig.tight_layout()
    for ext in ('png','pdf'):fig.savefig(G/(n+'.'+ext),bbox_inches='tight')
    plt.close(fig)
def plot_curves(a,kind,mode,name,log=False,ph=False):
    ch=name+('_d' if mode=='DM' else '_c')
    for method in ('FEKO',)+METHODS:
        d=sel(kind,mode,method);v=z(d,ch);x=d.f_Hz/(1e6 if log else 1e9)
        a.plot(x,phase(v) if ph else db(v),color=COLOR[method],ls=STYLE[method],lw=1.45,label=LABEL[method],**(dict(marker='.',markersize=2) if log else {}))
    format_axis(a,log);a.set_ylabel('Phase (deg)' if ph else 'Voltage transfer (dB)')
for mode in ('CM','DM'):
    for log in (False,True):
        for ph in (False,True):
            fig,ax=plt.subplots(4,2,figsize=(10.4,11.1))
            for row,kind in enumerate(KINDS):
                for col,name in enumerate(('NEXT','FEXT')):
                    plot_curves(ax[row,col],kind,mode,name,log,ph);ax[row,col].set_title(kind+' | '+mode+' to '+mode+' | '+name)
            ax[0,0].legend(fontsize=7)
            save(fig,mode+'_four_boards_'+('phase' if ph else 'amplitude')+('_log' if log else '_linear'))
    for kind in KINDS:
        fig,ax=plt.subplots(2,2,figsize=(10.4,6.2))
        for col,name in enumerate(('NEXT','FEXT')):
            for row in (0,1):plot_curves(ax[row,col],kind,mode,name,False,bool(row))
            ax[0,col].set_title(kind+' | '+mode+' to '+mode+' | '+name)
        ax[0,0].legend(fontsize=7);save(fig,kind+'_'+mode+'_amplitude_phase')
# All FEKO materials on common axes, showing scale of material/order changes.
fig,ax=plt.subplots(2,2,figsize=(10.4,6.4))
for row,mode in enumerate(('DM','CM')):
    for col,name in enumerate(('NEXT','FEXT')):
        for kind,color,ls in [('AA','black','-'),('CC','#D55E00','--'),('AC','#0072B2','-.'),('CA','#009E73',':')]:
            d=sel(kind,mode,'FEKO');ax[row,col].plot(d.f_Hz/1e9,db(z(d,name+('_d' if mode=='DM' else '_c'))),color=color,ls=ls,label=kind,lw=1.5)
        format_axis(ax[row,col],False);ax[row,col].set_ylabel('Voltage transfer (dB)');ax[row,col].set_title('FEKO | '+mode+' to '+mode+' | '+name)
ax[0,0].legend(fontsize=8);save(fig,'FEKO_four_materials')
print(pd.DataFrame(metrics).query("band=='full' and mode=='CM'")[['kind','method','channel','relative_complex_L2','median_abs_dB','max_abs_dB','max_abs_phase_deg']].to_string(index=False))
print('AC-CA same-source increment diagnostics:')
print(pd.DataFrame(contrasts).query("band=='full' and mode=='CM' and pair=='AC-CA' and channel in ['Scc31','Scc41']")[['method','channel','reference_delta_over_background','absolute_error_over_background','relative_delta_error','tiny_reference_delta']].to_string(index=False))
