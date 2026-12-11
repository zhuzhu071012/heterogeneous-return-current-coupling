"""Correct r0 reference-basis bookkeeping; no field/Green solve repeated.

r0 assembled the PEC-reference K in physical coordinates with a rotated D.
This r1 uses a consistently rotated K and D. Raw r0 files are preserved and
must not be used as corrected-model validation. Wire-Green solves unaffected.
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
    assert not (P/'correct_reference_complete.json').exists()
    zs=json.loads((P/'network_impedances.json').read_text());rows=[];checks=[];reference_basis=[]
    L=np.array(json.loads((P.parent/'heterogeneous_center_grounded_full_20261123/endpoint_network.json').read_text())['L_H'])
    for i,f in enumerate(r.F):
        K,D=r.pec_K_D(float(f));Zref,res=r.port_impedance(K,D,f,L)
        q,_=r.m.rv.exact_load_basis(r.m.dg.CONFIG,0);Q=linalg.block_diag(q,q,q,np.eye(4))
        Zphysical,_=r.port_impedance(Q@K@Q.T,Q@D,f,L)
        reference_basis.append(float(linalg.norm(Zref-Zphysical)/linalg.norm(Zphysical)))
        for method in ('DG-MTL','GI-MTL'):
            d=zs[f'{method}_{i}'];base=np.array(d['base_real'])+1j*np.array(d['base_imag']);dyn=np.array(d['wire_dynamic_real'])+1j*np.array(d['wire_dynamic_imag']);sta=np.array(d['wire_static_real'])+1j*np.array(d['wire_static_imag'])
            for variant,Zwire in [('full_geometry_Green_correction',dyn),('static_geometry_Green_correction',sta)]:
                Z=base+Zwire-Zref
                for mode in ('CM','DM'):rows.append(dict(method=method,variant=variant,index=i,f_Hz=f,mode=mode,**r.w.observable(Z,mode)))
                checks.append(dict(method=method,variant=variant,index=i,S_max_singular=r.smax(Z),port_reciprocity_relative=float(linalg.norm(Z-Z.T)/max(linalg.norm(Z),1e-300)),reference_boundary_residual=res))
            d.update(correct_ref_real=Zref.real.tolist(),correct_ref_imag=Zref.imag.tolist())
        if i%20==0:print('CORRECT REFERENCE',i,flush=True)
    r.csvsave('hybrid_sweep_corrected.csv',rows);r.save('hybrid_checks_corrected.json',checks);r.save('network_impedances_corrected.json',zs)
    r.save('correct_reference_complete.json',dict(epoch=time.time(),rows=len(rows),max_physical_rotated_basis_difference=max(reference_basis),reason='r0 PEC reference used inconsistent K/D bases; reference fixed, all Green and FEKO solves unchanged'))
    assert max(reference_basis)<1e-9
    print('REFERENCE FIX COMPLETE',flush=True)
if __name__=='__main__':main()
