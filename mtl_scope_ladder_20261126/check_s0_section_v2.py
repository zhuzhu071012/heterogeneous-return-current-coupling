"""Independent circular-conductor electrostatic section diagnostic, server only.
Not a replacement of the frozen paper formulas, not fitted to FEKO.
"""
import os,sys,json,platform
for k in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS'):os.environ[k]='1'
from pathlib import Path
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P/'dependencies'))
import numpy as np
from scipy import linalg
import run_validation as rv
assert platform.node().upper()=='DESKTOP-730NDTB'
def section(cfg,m,image,source_ratio):
    xy=rv.old.wire_geometry(cfg);radii=np.full(4,cfg['wire_radius_m'])
    if not image:xy=np.vstack((xy,cfg['dummy_xy_m']));radii=np.r_[radii,cfg['dummy_radius_m']]
    nc=len(xy);theta=2*np.pi*(np.arange(m)+.5)/m;directions=np.column_stack((np.cos(theta),np.sin(theta)))
    target=(xy[:,None,:]+radii[:,None,None]*directions).reshape(-1,2);src=(xy[:,None,:]+source_ratio*radii[:,None,None]*directions).reshape(-1,2)
    R=np.linalg.norm(target[:,None]-src[None],axis=2);K=-np.log(R);rhs=np.repeat(np.eye(nc)[:,:4],m,axis=0)
    if image:
        mirror=src.copy();mirror[:,1]*=-1;K+=np.log(np.linalg.norm(target[:,None]-mirror[None],axis=2));q=linalg.solve(K,rhs)
    else:
        matrix=np.block([[K,np.ones((nc*m,1))],[np.ones((1,nc*m)),np.zeros((1,1))]])
        q=linalg.solve(matrix,np.vstack((rhs,np.zeros((1,4)))))[:-1]
    C=2*np.pi*rv.old.EPS0*cfg['relative_permittivity']*q.reshape(nc,m,4).sum(axis=1)[:4]
    return C,dict(reciprocity_relative=float(np.linalg.norm(C-C.T)/np.linalg.norm(C)),net_charge_relative=float(np.linalg.norm(C.sum(axis=0))/np.linalg.norm(C)))
def transmission(C,cfg,f,projection):
    C=projection.T@C@projection;L=rv.old.MU0*rv.old.EPS0*cfg['relative_permittivity']*linalg.inv(C)
    yload=projection.T@rv.old.terminations(cfg,0)@projection;s=projection.T@rv.sources(cfg,4)
    omega=2*np.pi*f;beta=omega*np.sqrt(rv.old.MU0*rv.old.EPS0*cfg['relative_permittivity']);yc=(beta/omega)*linalg.inv(L);p=beta*cfg['length_m']
    A=-1j*yc/np.tan(p);B=1j*yc/np.sin(p);v=linalg.solve(np.block([[A+yload,B],[B,A+yload]]),np.r_[s,np.zeros(len(s))]);V0=projection@v[:len(s)];VL=projection@v[len(s):]
    return (V0[3]-V0[2])/(V0[1]-V0[0])
cfg=json.loads((P/'dependencies/config.json').read_text(encoding='utf-8-sig'));out=[]
for kind,image in [('free',False),('pec',True)]:
    Q=np.eye(4)
    Lpaper,Cpaper=rv.old.pec_lc(cfg) if image else rv.old.free_reference_lc(*rv.old.geometry(cfg,0),cfg)
    for m,ratio in ((32,.5),(64,.5),(64,.65)):
        C,diag=section(cfg,m,image,ratio)
        for f in (1e6,31.08e6,125e6):
            exact=transmission(C,cfg,f,Q);old=transmission(Cpaper,cfg,f,Q);Z,Y=rv.matrices(cfg,kind,0,f);sol,_=rv.solve_parity(Z,Y,cfg,0);frozen=rv.observables(sol,0)['NEXT']
            out.append(dict(kind=kind,n_per_circle=m,source_ratio=ratio,f_Hz=f,section_NEXT_real=exact.real,section_NEXT_imag=exact.imag,section_minus_paper_dB=float(20*np.log10(abs(exact/old))),section_minus_paper_deg=float(np.angle(exact/old,deg=True)),paper_solver_replay_relative=float(abs(old-frozen)/abs(frozen)),**diag))
(P/'s0_section_check.json').write_text(json.dumps(out,indent=2))
for r in out:
    if r['n_per_circle']==64 and r['source_ratio']==.5:print(json.dumps(r),flush=True)
