"""Additional local numerical checks for the Dec 25 paper. Run python -B proofreader-report/recheck.py from the project root."""
from pathlib import Path
import os,sys,csv,hashlib
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
import numpy as np
from scipy.linalg import solve
out=Path(__file__).resolve().parent
root=out.parent/'dg_seam_pilot_20261126'
c=root/'campaign_1p5mm_al6061'
sys.path.insert(0,str(c))
import recompute_all_unified_sk3 as u
def rows(s):
 with (c/s).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def write(s,a):
 with (out/s).open('w',newline='',encoding='utf8') as f:
  w=csv.DictWriter(f,list(a[0]));w.writeheader();w.writerows(a)
def val(r,k):return complex(float(r[k+'_real']),float(r[k+'_imag']))
def compare(z,ref):return [float(20*np.log10(abs(z/ref))),float(np.angle(z/ref,deg=True))]
def norm(z):return np.linalg.norm(z)
def power():
 t=np.arange(4000)*1e-10
 n=np.arange(1,50,2)
 f=n*2.5e6
 B= -1j*800/(np.pi*n)*np.sinc(n*15/400)
 P=np.exp(2j*np.pi*np.outer(t-25e-9,f))
 amps=[];results=[]
 for name in ['PWR_healthy4','PWR_fault_open']:
  v=[]
  for file in ['feko_1p5mm_power_app.csv','dg_1p5mm_power_app.csv']:
   H={float(r['f_Hz']):val(r,'H_next_oc') for r in rows(file) if r['case']==name and ('feko' in file or r['method']=='TC_DG_MTL')}
   v.append((P@(B*np.array([H[q] for q in f]))).real)
  amps.append(np.max(np.abs(v),axis=1))
  results.append(dict(state=name,FEKO_V=amps[-1][0],TC_V=amps[-1][1],RMSE_V=norm(v[1]-v[0])/np.sqrt(len(t)),L2_pct=100*norm(v[1]-v[0])/norm(v[0])))
 write('fig7.csv',results)
 inc=amps[1]-amps[0];rate=inc/amps[0]
 print('Fig7 increments',inc,'error %',100*abs(inc[1]/inc[0]-1),'rates %',rate*100,'error %',100*abs(rate[1]/rate[0]-1),flush=True)
def main():
 power()
 for file in [c/'recompute_all_unified_sk3.py',root/'tc_dg_mtl.py']:
  print(file.name,hashlib.sha256(file.read_bytes()).hexdigest(),flush=True)
 raw=u.terminal_admittance_mtl
 # Record Z and end variables at the original operating point, without editing solver files.
 zblocks=[]
 def traced(z,y,ell):
  sec=raw(z,y,ell)
  zblocks.append((z.copy(),y.copy(),ell))
  return sec
 def probe(frame,event,arg):
  if event=='return' and frame.f_code in (u.UnifiedSingleSeamModel.solve.__code__,u.UnifiedMultiSeamModel.solve.__code__):
   state.update({k:frame.f_locals[k] for k in ('span_records','V','mode')})
 # At the original base solve, inspect the CM voltage. Verify reconstructed endpoint samples against saved maps.
 def J(model,name,args):
  state.clear();zblocks.clear()
  u.terminal_admittance_mtl=traced
  sys.setprofile(probe)
  try:res=model.solve(*args,100e6,extract_currents=True)
  finally:sys.setprofile(None);u.terminal_admittance_mtl=raw
  assert state['mode']=='CM',state['mode']
  old=(res['CM'].get('currents') or res['CM'].get('current_map'))['Jx']
  file,key=('dg_1p5mm_current_maps.npz','AC_edge2') if name=='S1' else ('dg_1p5mm_e6_current_maps.npz','ACA_double_stagger')
  arch=np.load(c/file)[key+'_100M_Jx']
  assert len(zblocks)==len(state['span_records'])==len(old)
  new=np.zeros_like(old)
  w=0.12/48
  for (m,kind,idx,ids,sec),(Z,Y,ell) in zip(state['span_records'],zblocks):
   v=state['V'][ids];q=len(v)//2
   Vd=v[:q]-v[q:]
   I=sec@v
   approx=(I[:q]-I[q:])/2
   exact=solve(Z,Vd)/ell
   assert norm(approx[-len(idx):]/w-old[m,idx])<1e-8
   # independent integration using a constant-coefficient state equation and Gauss quadrature
   from scipy.linalg import expm
   zero=Z*0
   A=np.block([[zero,-Z],[-Y,zero]])
   nodes,weights=np.polynomial.legendre.leggauss(5)
   quad=sum(weight/2*(expm(A*ell*((node+1)/2))@np.r_[v[:q],I[:q]])[q:] for node,weight in zip(nodes,weights))
   assert norm(quad-exact)/norm(exact)<1e-7
   new[m,idx]=exact[-len(idx):]/w
   local_dB,local_deg=compare(np.vdot(new[m],old[m]),np.vdot(new[m],new[m]))
   spans.append(dict(case=name,span=m,kind=kind,ell_mm=ell*1000,Jx_vector_rel_pct=100*norm(old[m]-new[m])/norm(new[m]),quadrature_rel=norm(quad-exact)/norm(exact),projection_dB=local_dB,projection_deg=local_deg))
  drift=norm(old-arch)/norm(arch)
  print('Jx',name,'archive residual',drift,'unweighted array rel %',100*norm(old-new)/norm(new),flush=True)
  assert drift<1e-5
  weighted=lambda z:norm(z*np.sqrt(np.diff(model.x_nodes)[:,None]*w))
  jstats.append(dict(case=name,archive_relative_residual=drift,unweighted_relative_pct=100*norm(old-new)/norm(new),area_weighted_relative_pct=100*weighted(old-new)/weighted(new),max_span_relative_pct=max(r['Jx_vector_rel_pct'] for r in spans if r['case']==name)))
 state={};spans=[];jstats=[]
 A=u.SIG_AL;F=u.SIG_CF;al=(A,A);cf=(F,F)
 single=u.UnifiedSingleSeamModel()
 J(single,'S1',('edge2',))
 multi=u.UnifiedMultiSeamModel([(.079,.081,'edge2',A),(.159,.161,'center1',A)],[al,cf,al])
 J(multi,'M3',())
 write('Jx-spans.csv',spans);write('Jx-summary.csv',jstats)
 # Independent change of auxiliary distance via (6)-(8) for every section including seam and overhang.
 freqs=sorted({float(r['f_Hz']) for r in rows('feko_1p5mm_responses_dense.csv') if r['case']=='AC_edge2' and r['level']=='M1' and float(r['f_Hz'])<=3e8})
 assert len(freqs)==22
 refrows=[]
 configs=[('S1','AC_edge2',single,('edge2',)),('S2','AC_center1',single,('center1',)),('M3','ACA_double_stagger',multi,()),('M1','AC_shift70_edge2',None,()),('M2','ACA_double_edge2',None,())]
 for name,case,model,args in configs:
  if name=='M1':model=u.UnifiedMultiSeamModel([(.069,.071,'edge2',A)],[al,cf])
  if name=='M2':model=u.UnifiedMultiSeamModel([(.079,.081,'edge2',A),(.159,.161,'edge2',A)],[al,cf,al])
  file='dg_1p5mm_'+('fig2' if args else 'e6')+'_responses.csv'
  archive={(r['mode'],float(r['f_Hz'])):r for r in rows(file) if r['method']=='TC_DG_MTL' and r['case']==case}
  import copy
  models=[]
  for D in [100.,1000.,10000.]:
   mod=copy.copy(model)
   mod._bridge_lc_cache={}
   mod._ytrans_cache={}
   def adjust(L,C,sy,nw):
    if D==100:return L,C
    y=np.r_[mod.wire_y[:nw],sy];z=np.r_[np.full(nw,mod.wire_h),np.zeros(len(sy))]
    a=(u.MU0/(2*np.pi))*np.log(np.hypot(y,D+z)/np.hypot(y,100.+z))
    Lnew=L+a[:,None]+a[None,:]
    Cnew=u.MU0*u.EPS0*np.linalg.inv(Lnew)
    return Lnew,(Cnew+Cnew.T)/2
   mod.L_gnd,mod.C_gnd=adjust(model.L_gnd,model.C_gnd,model.strip_y,0)
   mod.L_all,mod.C_all=adjust(model.L_all,model.C_all,model.strip_y,4)
   for kind in (args if args else set(s[2] for s in model.seams)):
    ix,L,C=model._get_bridge_lc(kind)
    mod._bridge_lc_cache[kind]=(ix,*adjust(L,C,mod.strip_y[ix],4))
   models.append(mod)
  for f in freqs:
   results=[mod.solve(*args,f) for mod in models]
   for mod in models:mod._ytrans_cache.clear()
   for mode in ['CM','DM']:
    for which in ['NEXT','FEXT']:
     k=which+('_c' if mode=='CM' else '_d')
     z=[ans[mode]['vals'][k] for ans in results]
     arch=val(archive[mode,f],k)
     for D,zz in zip([1000,10000],z[1:]):
      db,deg=compare(zz,z[0])
      refrows.append(dict(case=name,f_Hz=f,mode=mode,end=which,distance_m=D,change_dB=db,change_deg=deg,complex_rel=abs(zz/z[0]-1),archive_rel=abs(z[0]/arch-1)))
  write('reference-distance.csv',refrows)
  print(name,'max archive residual',max(r['archive_rel'] for r in refrows),'max |dB|',max(abs(r['change_dB']) for r in refrows),'max |deg|',max(abs(r['change_deg']) for r in refrows),flush=True)
if __name__=='__main__':main()

