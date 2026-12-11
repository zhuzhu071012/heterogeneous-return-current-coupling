"""Material increment using each MTL model's own lossless-ground reference.

Znew = ZGreen,PEC + [ZMTL,Al - ZMTL,lossless]. Unlike the earlier common PEC
reference this cancels the DG cylinder-array geometric reference error exactly
in its own PEC limit. It is an additive material perturbation, not a full finite
plate Green function, and is not validated for low-conductivity CFRP.
"""
import os
for k in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS'):os.environ[k]='1'
from pathlib import Path
import platform,json,time
import numpy as np
from scipy import linalg
assert platform.node().upper()=='DESKTOP-730NDTB'
import run_full_models as r
P=Path(__file__).resolve().parent
def main():
    assert not (P/'matched_reference_complete.json').exists()
    zs=json.loads((P/'network_impedances_corrected.json').read_text());rows=[];checks=[];stored={}
    m=r.m;cfg=m.dg.CONFIG;ng=m.dg.NG;n=4+ng
    q,_=m.rv.exact_load_basis(cfg,ng);xy,radius=m.rv.old.geometry(cfg,ng);L,C=m.rv.old.free_reference_lc(xy,radius,cfg)
    Lb=q.T@L@q;Cb=q.T@C@q
    Le=np.array(json.loads((P.parent/'heterogeneous_center_grounded_full_20261123/endpoint_network.json').read_text())['L_H'])
    for i,f in enumerate(r.F):
        K,D=m.network(float(f),'DG-MTL','AA');K=np.zeros_like(K)
        yy=m.dg.section_admittance(1j*2*np.pi*f*Lb,1j*2*np.pi*f*Cb,.1,'modal')
        for st in (0,1):
            ids=np.arange(st*n,(st+2)*n);K[np.ix_(ids,ids)]+=yy
        for st in (0,2*n):
            ids=st+np.arange(5,n);K[ids,ids]+=1/cfg['ground_star_arm_ohm']
        Zdg0,res=r.port_impedance(K,D,f,Le)
        for method in ('DG-MTL','GI-MTL'):
            d=zs[f'{method}_{i}'];base=np.array(d['base_real'])+1j*np.array(d['base_imag']);ref=Zdg0 if method=='DG-MTL' else np.array(d['correct_ref_real'])+1j*np.array(d['correct_ref_imag'])
            delta=base-ref
            stored[f'{method}_{i}']=dict(material_increment_real=delta.real.tolist(),material_increment_imag=delta.imag.tolist(),reference_real=ref.real.tolist(),reference_imag=ref.imag.tolist())
            for variant,prefix in [('matched_dynamic_Green','wire_dynamic'),('matched_static_Green','wire_static')]:
                Zwire=np.array(d[prefix+'_real'])+1j*np.array(d[prefix+'_imag']);Z=Zwire+delta
                for mode in ('CM','DM'):rows.append(dict(method=method,variant=variant,index=i,f_Hz=f,mode=mode,**r.w.observable(Z,mode)))
                checks.append(dict(method=method,variant=variant,index=i,S_max_singular=r.smax(Z),port_reciprocity_relative=float(linalg.norm(Z-Z.T)/max(linalg.norm(Z),1e-300)),reference_boundary_residual=res,material_increment_relative=float(linalg.norm(delta)/max(linalg.norm(Zwire),1e-300))))
        if i%20==0:print('MATCHED REFERENCE',i,flush=True)
    r.csvsave('matched_sweep.csv',rows);r.save('matched_checks.json',checks);r.save('material_increments.json',stored)
    r.save('matched_reference_complete.json',dict(epoch=time.time(),rows=len(rows),fitted=False,PEC_limit_identity='ZGreen + (ZMTL_PEC-ZMTL_PEC) = ZGreen',CFRP_validated=False))
    print('MATCHED REFERENCE COMPLETE',flush=True)
if __name__=='__main__':main()
