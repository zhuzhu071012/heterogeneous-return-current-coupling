"""Server-only audit of legacy electrostatic energy; no fitted correction."""
from pathlib import Path
import os,sys,json,time
for k in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS'):os.environ[k]='8'
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P/'legacy'))
import numpy as np
from geometry import build_model
from kernels import potential_gram,self_coulomb
from materials import server_only
def main():
    server_only();assert not (P/'legacy_static_audit.json').exists()
    cfg=json.loads((P/'config_baseline.json').read_text());m=build_model(cfg);tic=time.perf_counter()
    C=potential_gram(m['Qxyz'],m['Qshapes'],m['Qradii'],m['Q'],0.,256).real
    eig=np.linalg.eigvalsh((C+C.T)/2)
    xyz=m['Qxyz'];r=m['Qradii'];sh=m['Qshapes'];lengths=np.linalg.norm(sh,axis=1)
    selfs=np.array([1/rr if rr else self_coulomb(tuple(s)) for rr,s in zip(r,sh)])
    R=np.linalg.norm(xyz[:,None]-xyz[None,:],axis=2);S=np.zeros_like(R);np.divide(1.,R,out=S,where=R>0)
    isplate=(r[:,None]==0)&(r[None,:]==0);ratios=np.where(isplate,S/np.sqrt(selfs[:,None]*selfs[None,:]),0.)
    np.fill_diagonal(ratios,0);i,j=np.unravel_index(np.argmax(ratios),ratios.shape)
    out=dict(scope='Necessary electrostatic energy tests, same existing geometry/basis',seconds=time.perf_counter()-tic,unknowns=m['nb'],charge_points=len(xyz),
        charge_energy_min_eigenvalue=float(eig[0]),charge_energy_max_eigenvalue=float(eig[-1]),relative_negative_eigenvalue=float(eig[0]/eig[-1]),
        max_pair_Cauchy_Schwarz_ratio=float(ratios[i,j]),violating_pair=dict(i=int(i),j=int(j),distance_m=float(R[i,j]),point_mutual_1_per_m=float(S[i,j]),
            self_i_1_per_m=float(selfs[i]),self_j_1_per_m=float(selfs[j]),shape_i_m=sh[i].tolist(),shape_j_m=sh[j].tolist(),xyz_i_m=xyz[i].tolist(),xyz_j_m=xyz[j].tolist()),
        electrostatic_necessary_pass=bool(eig[0]>=-1e-8*eig[-1] and ratios.max()<=1+1e-6))
    (P/'legacy_static_audit.json').write_text(json.dumps(out,indent=2),encoding='utf8');np.savez_compressed(P/'legacy_static_charge_matrix.npz',C=C)
    print(json.dumps(out,indent=2))
if __name__=='__main__':main()
