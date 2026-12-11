"""Plot existing complex results only; no parameter changes or solves."""
from pathlib import Path
import argparse
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
P=Path(__file__).resolve().parent
parser=argparse.ArgumentParser();parser.add_argument('--log',action='store_true');args=parser.parse_args()
suffix='_log' if args.log else ''
frequency_unit=1e6 if args.log else 1e9
plot_options=dict(marker='.',markersize=2.5) if args.log else {}
def format_frequency(a):
    a.set_xlabel('Frequency (MHz)' if args.log else 'Frequency (GHz)')
    if args.log:
        a.set_xscale('log');a.set_xlim(1,2500)
        a.set_xticks([1,10,100,1000,2500],labels=['1','10','100','1000','2500'])
        a.grid(which='minor',alpha=.10)
plt.rcParams.update({'font.family':'Times New Roman','mathtext.fontset':'stix','font.size':10,'savefig.dpi':220})
d=pd.read_csv(P/'comparison_complex_responses.csv')
curves=[('FEKO finite CFRP B2','FEKO CFRP (B2)','black','-'),('Pure dynamic PEC','Dynamic PEC baseline','#888888',':'),('Dynamic PEC + DG','Dynamic PEC + DG','#0072B2','--'),('Dynamic PEC + GI','Dynamic PEC + GI','#D55E00','-.')]
def value(frame,ch):return frame[ch+'_real'].to_numpy()+1j*frame[ch+'_imag'].to_numpy()
def db(z):return 20*np.log10(np.maximum(abs(z),1e-16))
fig,ax=plt.subplots(2,2,figsize=(10.5,6.4),sharex=True)
export=[]
for row,mode in enumerate(('DM','CM')):
    for col,name in enumerate(('NEXT','FEXT')):
        ch=name+('_d' if mode=='DM' else '_c')
        for source,label,color,ls in curves:
            frame=d[(d.comparison_label==source)&(d['mode']==mode)].sort_values('index')
            assert len(frame)==100
            y=db(value(frame,ch));ax[row,col].plot(frame.f_Hz/frequency_unit,y,ls,color=color,lw=1.6,label=label,**plot_options)
            for f,v in zip(frame.f_Hz,y):export.append(dict(mode=mode,channel=name,method=label,f_Hz=f,transfer_dB=v))
        ax[row,col].set_title(mode+' to '+mode+' | '+name)
        ax[row,col].set_ylabel('Voltage transfer (dB)');ax[row,col].grid(alpha=.25)
        ax[row,col].text(.5,-.24,'('+chr(ord('a')+row*2+col)+')',transform=ax[row,col].transAxes,ha='center')
        format_frequency(ax[row,col])
ax[0,0].legend(fontsize=8)
fig.tight_layout(h_pad=2)
for ext in ('png','pdf'):fig.savefig(P/'figures'/('CFRP_DM_CM_amplitude_view'+suffix+'.'+ext),bbox_inches='tight')
plt.close(fig)
pd.DataFrame(export).to_csv(P/('CFRP_DM_CM_amplitude_view'+suffix+'.csv'),index=False)
# Material-only FEKO control: both use the same finite plate geometry and B2 mesh.
ref=pd.read_csv(P.parent/'center_grounded_full_20261123/results/feko_responses.csv')
fig,ax=plt.subplots(1,2,figsize=(10.5,3.4),sharex=True)
for col,name in enumerate(('NEXT','FEXT')):
    for kind,label,color in [('AA','FEKO aluminum (AA)','#333333'),('CC','FEKO CFRP (CC)','#D55E00')]:
        frame=ref[(ref.kind==kind)&(ref.variant=='M2')&(ref['mode']=='CM')].sort_values('index')
        assert len(frame)==100
        ax[col].plot(frame.f_Hz/frequency_unit,db(value(frame,name+'_c')),color=color,lw=1.6,label=label,**plot_options)
    ax[col].set_title('CM to CM | '+name);format_frequency(ax[col]);ax[col].set_ylabel('Voltage transfer (dB)');ax[col].grid(alpha=.25)
ax[0].legend(fontsize=8);fig.tight_layout()
for ext in ('png','pdf'):fig.savefig(P/'figures'/('Aluminum_CFRP_CM_FEKO_view'+suffix+'.'+ext),bbox_inches='tight')
plt.close(fig)
print('Created CFRP analytical/FEKO DM+CM view and same-geometry aluminum/CFRP FEKO control.')
