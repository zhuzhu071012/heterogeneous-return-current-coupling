"""Recompute selected numerical statements from existing complex records. No solver or figure is changed."""
from pathlib import Path
import csv, numpy as np
out=Path(__file__).resolve().parent
root=out.parent
c=root/'dg_seam_pilot_20261126/campaign_1p5mm_al6061'
g=c.parent/'verify_gemini_20261217'
def rows(p):
 with p.open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def val(r,k):return complex(float(r[k+'_real']),float(r[k+'_imag']))
def db(z):return 20*np.log10(abs(z))
def phase(z):return np.angle(z,deg=True)
def rec(*x):lines.append(' '.join(str(j) for j in x))
lines=[]
ref={(r['case'],r['mode'],float(r['f_Hz'])):r for file in ('feko_1p5mm_responses_dense.csv','feko_1p5mm_causal_m4_sp.csv') for r in rows(c/file) if r['level']=='M1'}
mod={(r['case'],r['mode'],float(r['f_Hz']),r['method']):r for file in ('dg_1p5mm_e6_responses.csv','dg_1p5mm_fig2_responses.csv') for r in rows(c/file)}
cases=['AC_edge2','AC_center1','AC_shift70_edge2','ACA_double_edge2','ACA_double_stagger']
for mode in ['CM','DM']:
 keys=[k for k in ref if k[0] in cases and k[1]==mode and k[2]<=3e8]
 assert len(keys)==110 and all(sum(k[0]==s for k in keys)==22 for s in cases)
 for method in ('Legacy_DG','TC_DG_MTL'):
  for end in ['NEXT','FEXT']:
   p=end+('_c' if mode=='CM' else '_d')
   t=np.array([val(mod[(*k,method)],p)/val(ref[k],p) for k in keys])
   rec('Table IV',mode,method,end,len(keys),'MAE dB,deg / peak dB,deg',abs(db(t)).mean(),abs(phase(t)).mean(),abs(db(t)).max(),abs(phase(t)).max())
causal={(r['case'],r['mode'],float(r['f_Hz']),r['method']):r for r in rows(c/'dg_1p5mm_causal_m2m4.csv')}
freqs=sorted(f for name,mode,f in ref if name=='ACA_double_shift2' and mode=='CM' and f<=300e6)
assert len(freqs)==11
for method in ['FEKO','Legacy_DG','TC_DG_MTL']:
 def hh(s,f):
  key=('ACA_double_'+s,'CM',f)
  return val(ref[key] if method=='FEKO' else causal[(*key,method)],'NEXT_c')
 z=np.array([hh('shift2',f)/hh('edge2',f) for f in freqs])
 if method=='FEKO':r=z
 rec('Fig5',method,'M4-M2 dB 100 MHz, min/max 10+ MHz, max error 8 and 11 pts, max phase error 11 pts',db(z[freqs.index(1e8)]),db(z[3:]).min(),db(z[3:]).max(),abs(db(z[3:]/r[3:])).max(),abs(db(z/r)).max(),abs(phase(z/r)).max())
sweep={(r['label'],float(r['f_Hz'])):val(r,'NEXT_c') for r in rows(c/'dg_1p5mm_anisotropy_zc_sweep.csv') if r['mode']=='CM'}
ff=sorted(f for k,f in sweep if k=='UD_0deg')
delta=[db(sweep['UD_90deg',f]/sweep['UD_0deg',f]) for f in ff]
for q,(a,b) in enumerate(zip(delta,delta[1:])):
 if a*b<=0:rec('Fig6 log-interpolated MHz',ff[q]/1e6*(ff[q+1]/ff[q])**(a/(a-b)))
for case in ['edge2','center1']:
 op={(r['stage'],r['port'],float(r['f_MHz'])):complex(float(r['re']),float(r['im'])) for r in rows(g/'operator_check.csv') if r['case']==case}
 f=[1,10,30,100,200,300]
 for s1,s0 in [('R1_gap','R0'),('R2','R1'),('R3','R2')]:
  a=np.array([op[s1,p,t]/op[s0,p,t] for p in ['NEXT','FEXT'] for t in f])
  rec('Table VI',case,s1,'relative to',s0,'NEXT MAE dB / max dB and deg both ends',abs(db(a[:6])).mean(),abs(db(a)).max(),abs(phase(a)).max())
 for dep in ['1','2','4','10']:
  a=[r for r in rows(g/'local_gap.csv') if r['case']==case and r['depth']==dep and r['port']=='NEXT']
  assert len(a)==6
  rec('Cut',case,dep,'row(s) each bank, CM NEXT max dB / deg',*(max(abs(float(r[k])) for r in a) for k in ['dB','deg']))
e=root/'E7_h4_g0p5_revision'
obs=np.load(e/'observations.npz');th=np.load(e/'through.npz');f=obs['F']
lo=f<=2e6;hi=f>=30e6
assert np.array_equal(f,th['F']) and lo.sum()==110 and hi.sum()==134
for i,j in [(1,0),(0,1)]:
 L=np.median(db(th['ideal'][:,:,1,0]/th['C1'][:,1,0])[:,lo]-db(obs['seam'][:,0,:,i,j]/obs['al'][0,:,i,j])[:,lo],axis=1)
 R=200*np.expm1(np.log(10)*L/20)
 rec('Eqs26-27',i+1,j+1,'delta L (dB) and effective R (ohm)',L,R)
 assert np.allclose(R,th['Rc'][1 if i==1 else 2])
for i,label in [(1,'NEXT'),(2,'FEXT')]:
 x=obs['seam'][:,i,:,1,0]
 contrast=db(x[0,hi]/x[1,hi])
 rec('Table VII',label,'measured mean contrast',contrast.mean())
 for n in ['Seg','sheet','diag','intra','TC']:
  dat=np.load(e/(n+'.npz'))
  assert np.array_equal(f,dat['F']) and np.array_equal(dat['Rc'],th['Rc'])
  y=dat['Y'][1,:,:,i+1,0]
  ratio=(y/x)[:,hi]; cd=db(y[0,hi]/y[1,hi])
  rec(n,'C2/C3 MAE dB and deg',abs(db(ratio)).mean(axis=1),abs(phase(ratio)).mean(axis=1),'mean contrast, MAE, min signed error dB',cd.mean(),abs(cd-contrast).mean(),min(cd-contrast))
(out/'checks.txt').write_text('\n'.join(lines)+'\n',encoding='utf8')
print('\n'.join(lines))

