from gate import *
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'axes.spines.right':False,'axes.spines.top':False,'axes.grid':True,'grid.alpha':.2,'axes.titleweight':'bold','pdf.fonttype':42})
A=np.load(D/'measured.npz');f=A['f_Hz']/1e6;S=A['S'];T=S[:,:,:,1,0]
colors=['#103a62','#bc5a05','#b42350','#007d74']
delta=[(2,3),(2,0),(3,0),(1,0)]
def risk(s):
 v=s[...,1,0];w=s[...,0,1]
 curve=np.zeros_like(v.real);curve[...,1:-1]=abs(db(v)[...,1:-1]-(db(v)[...,2:]+db(v)[...,:-2])/2)
 from scipy.signal import find_peaks
 valley=np.zeros_like(v.real,dtype=bool)
 if v.ndim==1:
  idx,_=find_peaks(-db(v),prominence=3)
  for k in idx:
   l=h=k
   while l>0 and db(v[l-1])<=db(v[k])+1:l-=1
   while h<len(v)-1 and db(v[h+1])<=db(v[k])+1:h+=1
   valley[l:h+1]=True
 return valley|(db(v)<-70)|(abs(db(v/w))>1)|(abs(ph(v/w))>10)|(curve>3)
def shade(ax,r):
 for i in np.where(r)[0]:
  ax.axvspan(f[max(i-1,0)]*.5+f[i]*.5,f[min(i+1,len(f)-1)]*.5+f[i]*.5,color='#e0a51b',alpha=.24,lw=0,zorder=0)
def finish(fig,axs,title,file,log=False,foot=''):
 for ax in axs.flat:
  if log:ax.set_xscale('log');ax.set_xticks([.3,1,3,10,45,150,300],['0.3','1','3','10','45','150','300'])
  ax.set_xlim(.3,300);ax.axvline(45,color='#526477',ls='--',lw=.75)
 for ax in axs[-1]:ax.set_xlabel('Frequency (MHz)')
 h,l=axs[0,0].get_legend_handles_labels()
 fig.suptitle(title,x=.065,y=.99,ha='left',fontsize=14,fontweight='bold',color='#19354b')
 fig.legend(h,l,ncol=min(5,len(h)),loc='upper center',bbox_to_anchor=(.5,.955),frameon=False)
 fig.text(.065,.008,foot or 'Vertical dashed line: 45 MHz risk boundary. Phase is wrapped. All raw points retained.',fontsize=8)
 fig.tight_layout(rect=(0,.02,1,.91))
 if file:
  fig.savefig(D/(file+'.png'),dpi=240);fig.savefig(D/(file+'.pdf'))
 else:book.savefig(fig)
 plt.close(fig)
def measured():
 for scale in ['linear','log']:
  for family in range(3):
   cols=4 if family==2 else 2
   fig,ax=plt.subplots(4 if family==0 else 2,cols,figsize=(14 if cols==4 else 11,10 if family==0 else 6.6),squeeze=False,sharex=True)
   for j in range(cols):
    for i,c in enumerate(cases):
     if family==2:
      a,b=delta[j];t=2+i
      if i>1:continue
      s=T[a,t]/T[b,t];u=[db(s),ph(s)];label=names[t];title=cases[a]+' minus '+cases[b]
      mask=risk(S[a,t])|risk(S[b,t])
     else:
      t=family*2+j;s=T[i,t];u=[db(s),ph(s),db(S[i,t,:,0,0]),db(S[i,t,:,1,1])][:len(ax)]
      label=c;title=names[t];mask=risk(S[i,t])
     for k,y in enumerate(u):
      q=ax[k,j];q.plot(f,y,lw=1.3,label=label,color=colors[i])
      if k==0:q.set_title(title)
      if j==0:q.set_ylabel(['Magnitude (dB)','Phase (deg)','S11 (dB)','S22 (dB)'][k])
      if family:shade(q,mask)
   finish(fig,ax,['Measured transmission and reflections','Measured crosstalk','Measured contrasts | signed dB and phase of complex ratio'][family],['through','xtalk','contrast'][family]+'_'+scale,scale=='log','Dashed: 45 MHz. Gold: weak / reciprocity / dip screen (union of traces), not a measured isolation floor.' if family else '')
 fig,ax=plt.subplots(3,2,figsize=(12,9),sharex=True)
 for c in range(4):
  for t in range(2):
   s=S[c,t];z=s[:,1,0]/s[:,0,1]
   for k,v in enumerate([np.linalg.svd(s,compute_uv=False)[:,0],db(z),ph(z)]):
    ax[k,t].plot(f,v,color=colors[c],label=cases[c])
    ax[k,t].set_ylabel(['Largest singular value','S21/S12 (dB)','S21/S12 (deg)'][k])
   ax[0,t].set_title(names[t]);ax[0,t].axhline(1,c='k',lw=.6)
 finish(fig,ax,'Through-path diagnostics | all four complex entries used','quality')
 rows=[]
 for a,b in delta:
  for j,t in enumerate(names):
   q=T[a,j]/T[b,j]
   for band,I in bands(f):
    v=db(q[I]);u=ph(q[I]);m=risk(S[a,j])|risk(S[b,j])
    rows.append(dict(contrast=cases[a]+'-'+cases[b],path=t,band=band,n=len(v),mean=v.mean(),median=np.median(v),minimum=v.min(),maximum=v.max(),positive=(v>0).sum(),phase_mean=ph(np.mean(np.exp(1j*np.deg2rad(u)))),phase_min=u.min(),phase_max=u.max(),phase_abs=abs(u).mean(),risk=m[I].sum()))
 csvout('contrasts',rows)
if __name__=='__main__':measured()
