"""Local postprocessing only: read archived server arrays; no MTL solving."""
from pathlib import Path
import csv
import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT = Path(__file__).parent
R = ROOT/'retrieved/results'
OUT = ROOT/'figures'
OUT.mkdir(exist_ok=True)
plt.rcParams.update({'font.family':'Times New Roman','mathtext.fontset':'stix','font.size':10,
                     'axes.grid':True,'grid.alpha':.22,'savefig.dpi':220})
labels = {'pec_ng0':'PEC, infinite', 'gi_ng0':'GI, infinite slab',
          'dg_ng50':'DG 50, width 65 mm', 'dg_ng150':'DG 150, width 195 mm'}
data = {k:np.load(R/(k+'.npz')) for k in labels}
colors = ['#333333','#1675b6','#d85c24','#18834b']
fig, axes = plt.subplots(2,2,figsize=(10,6.2),layout='constrained')
for (k,d),c in zip(data.items(),colors):
    f = d['f_Hz']/1e6
    axes[0,0].semilogx(f,20*np.log10(abs(d['NEXT'])),label=labels[k],color=c)
    axes[0,1].semilogx(f,np.angle(d['NEXT'],deg=True),color=c)
    axes[1,0].semilogx(f,abs(d['Zin_DM']),color=c)
    axes[1,1].semilogx(f,np.angle(d['Zin_DM'],deg=True),color=c)
axes[0,0].set_ylabel('NEXT magnitude (dB)')
axes[0,1].set_ylabel('NEXT phase (deg, wrapped)')
axes[1,0].set_ylabel('Input DM impedance magnitude (ohm)')
axes[1,1].set_ylabel('Input DM impedance phase (deg)')
for i,ax in enumerate(axes.flat):
    ax.set_xlabel('Frequency (MHz)')
    ax.text(.5,-.26,'('+chr(97+i)+')',transform=ax.transAxes,ha='center')
axes[0,0].legend(fontsize=8)
fig.suptitle('Common 35-point sweep: numerical predictions; full-wave validation pending',fontsize=12)
fig.savefig(OUT/'common_sweep.png'); fig.savefig(OUT/'common_sweep.pdf'); plt.close(fig)
checks=json.loads((R/'checks.json').read_text())
fig,ax=plt.subplots(figsize=(7,3.7),layout='constrained')
x=np.arange(2); w=.27
series=[('Old modal vs old exponential','legacy_modal_vs_legacy_expm'),
        ('Old modal vs new midpoint','legacy_modal_vs_new'),
        ('New modal vs new midpoint','parity_modal_vs_midpoint_expm')]
for j,(label,key) in enumerate(series):
    ax.bar(x+(j-1)*w,[r[key]['V_relative_2norm'] for r in checks['dg_checks']],w,label=label)
ax.axhline(1e-6,color='r',ls='--',label='Original gate: $10^{-6}$')
ax.set_yscale('log');ax.set_ylim(1e-16,1e-2);ax.set_xticks(x,['0.1 MHz','10 MHz'])
ax.set_ylabel('Full voltage-vector relative 2-norm difference')
ax.set_title('DG numerical diagnosis: all voltage degrees of freedom retained')
ax.legend(fontsize=8,loc='lower left');fig.savefig(OUT/'dg_numerical_diagnosis.png');plt.close(fig)
rows=[]
for name,d in data.items():
    for j,f in enumerate(d['f_Hz']):
        row={'model':name,'f_Hz':f}
        for key in ['NEXT','FEXT','Zin_DM','drive_far_current']:
            z=d[key][j];row.update({key+'_real':z.real,key+'_imag':z.imag})
        rows.append(row)
with (ROOT/'response_summary.csv').open('w',newline='',encoding='utf-8') as h:
    w=csv.DictWriter(h,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
print('Wrote',OUT,'and response_summary.csv')
