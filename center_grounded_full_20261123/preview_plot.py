from pathlib import Path
import numpy as np,pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
P=Path(__file__).resolve().parent
f=pd.read_csv(P/'early/preview2.csv');m=pd.read_csv(P/'early/mtl_responses.csv');m=m[m.variant=='geometry_L'];d=pd.concat([f,m])
fig,aa=plt.subplots(2,2,figsize=(10,6))
for row,(mode,out) in enumerate((('DM','d'),('CM','c'))):
 for col,ch in enumerate(('NEXT','FEXT')):
  ax=aa[row,col]
  for method in ('FEKO','DG-MTL','GI-MTL'):
   a=d[(d['mode']==mode)&(d.kind=='AA')&(d.method==method)&(d.f_Hz<=f.f_Hz.max())].sort_values('index');v=a[ch+'_'+out+'_real']+1j*a[ch+'_'+out+'_imag'];ax.plot(a.f_Hz/1e9,20*np.log10(abs(v)),label=method)
  ax.set_title(mode+' '+ch);ax.grid();ax.legend()
fig.tight_layout();fig.savefig(P/'early/preview2.png',dpi=140)
