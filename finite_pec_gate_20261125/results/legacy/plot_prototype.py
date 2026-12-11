"""Plot archived responses only; no new EM solve, interpolation or fitting."""
from pathlib import Path
import json,hashlib
import numpy as np,pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import FixedLocator,FixedFormatter
P=Path(__file__).resolve().parent;R=P/'results';G=P/'figures';G.mkdir(exist_ok=True)
refpath=P.parent/'center_grounded_full_20261123/results/feko_responses.csv'
ref=pd.read_csv(refpath);coarse=pd.read_csv(R/'smoke_r2_responses.csv');fine=pd.read_csv(R/'quad_q2_responses.csv')
plt.rcParams.update({'font.family':'Times New Roman','mathtext.fontset':'stix','font.size':10,'savefig.dpi':220})
def db(d,k):return 20*np.log10(np.maximum(abs(d[k+'_real'].to_numpy()+1j*d[k+'_imag'].to_numpy()),1e-16))
def save(fig,name):
    fig.tight_layout()
    for ext in ('png','pdf'):fig.savefig(G/(name+'.'+ext),bbox_inches='tight')
    plt.close(fig)
fig,ax=plt.subplots(2,2,figsize=(10.6,6.6))
for row,mode in enumerate(('DM','CM')):
    for col,name in enumerate(('NEXT','FEXT')):
        ch=name+('_d' if mode=='DM' else '_c');a=ax[row,col]
        ff=ref[(ref.kind=='CC')&(ref['mode']==mode)&(ref.variant=='M2')].sort_values('index');assert len(ff)==100
        a.plot(ff.f_Hz/1e6,db(ff,ch),'k.-',lw=1.1,ms=2.2,label='FEKO: existing 100 points')
        for source,style,color,label in [(coarse,'o','#0072B2','New prototype: coarse quadrature'),(fine,'s','#D55E00','New prototype: refined quadrature')]:
            d=source[(source.kind=='CC')&(source['mode']==mode)].sort_values('f_Hz');assert len(d)==3
            a.plot(d.f_Hz/1e6,db(d,ch),ls='None',marker=style,color=color,ms=6,mfc='none',mew=1.5,label=label)
        a.set_xscale('log');a.set_xlim(.85,2800);a.xaxis.set_major_locator(FixedLocator([1,10,100,1000,2500]));a.xaxis.set_major_formatter(FixedFormatter(['1','10','100','1000','2500']))
        a.set_title('CFRP (CC) | '+mode+' to '+mode+' | '+name);a.set_xlabel('Frequency (MHz)');a.set_ylabel('Voltage transfer (dB)');a.grid(alpha=.25);a.grid(which='minor',alpha=.09)
ax[0,0].legend(fontsize=7.5,loc='lower right')
fig.suptitle('Unvalidated prototype: only 1, 100 and 1500 MHz computed',fontsize=11)
fig.tight_layout(rect=(0,0,1,.96))
for ext in ('png','pdf'):fig.savefig(G/('CC_new_solver_sparse_comparison.'+ext),bbox_inches='tight')
plt.close(fig)
# Same-frequency, same-quantity four-material comparison at exactly 1 MHz.
data=pd.read_csv(R/'unvalidated_reference_diagnostic.csv');kinds=['AA','CC','AC','CA'];x=np.arange(4)
fig,ax=plt.subplots(2,2,figsize=(10.6,6.5))
for row,mode in enumerate(('DM','CM')):
    for col,name in enumerate(('NEXT','FEXT')):
        ch=name+('_d' if mode=='DM' else '_c');a=ax[row,col]
        d=data[(data.run=='smoke_r2')&(data['mode']==mode)&(data.channel==ch)].set_index('kind').loc[kinds]
        a.plot(x-.10,d.FEKO_dB,'ko',ms=6,label='FEKO')
        a.plot(x,d.prototype_dB,'o',color='#0072B2',ms=6,mfc='none',mew=1.5,label='New prototype: coarse quadrature')
        f=data[(data.run=='quad_q2')&(data['mode']==mode)&(data.channel==ch)]
        assert len(f)==1 and f.iloc[0]['kind']=='CC'
        a.plot([1.10],f.prototype_dB,'s',color='#D55E00',ms=6,mfc='none',mew=1.5,label='Refined quadrature: CC only')
        a.set_xticks(x,labels=kinds);a.set_xlim(-.45,3.45);a.set_title('1 MHz | '+mode+' to '+mode+' | '+name);a.set_ylabel('Voltage transfer (dB)');a.grid(axis='y',alpha=.25)
        if mode=='CM':
            a.annotate(f"CC refined error: +{f.iloc[0].error_dB:.1f} dB",xy=(1.10,f.iloc[0].prototype_dB),xytext=(1.55,f.iloc[0].prototype_dB-8),fontsize=8,color='#D55E00',arrowprops=dict(arrowstyle='->',color='#D55E00',lw=.8))
ax[0,0].legend(fontsize=7.5,loc='lower right')
fig.suptitle('Unvalidated prototype: exact-frequency diagnostic at 1 MHz',fontsize=11)
fig.tight_layout(rect=(0,0,1,.96))
for ext in ('png','pdf'):fig.savefig(G/('four_boards_1MHz_diagnostic.'+ext),bbox_inches='tight')
plt.close(fig)
files=list(G.glob('*.png'))+list(G.glob('*.pdf'))
manifest=dict(scope='Postprocessing only; prototype markers are three computed frequencies, no interpolated prototype curve',inputs={str(f.relative_to(P)) if P in f.parents else str(f):hashlib.sha256(f.read_bytes()).hexdigest() for f in [refpath,R/'smoke_r2_responses.csv',R/'quad_q2_responses.csv',R/'unvalidated_reference_diagnostic.csv']},outputs={f.relative_to(P).as_posix():hashlib.sha256(f.read_bytes()).hexdigest() for f in files})
(P/'figure_manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf8')
print('Created two diagnostic figures. Prototype shown at computed points only.')
