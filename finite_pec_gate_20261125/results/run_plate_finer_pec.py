"""PEC-only: refine wire basis/integration on unchanged coarse plate space."""
from pathlib import Path
import os,sys,json,time,csv,hashlib
for k in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS'):os.environ[k]='8'
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P/'legacy'))
import numpy as np
from refined_geometry import build_model
from materials import server_only
from solver import solve_loaded
from averaged_static_cached import build_static_matrix,union_quadrature
from repaired_field import static_grams,assemble_repaired
def main():
    server_only();import psutil;assert psutil.virtual_memory().available>64*2**30;tag='plate_finer';D=P/tag;D.mkdir(exist_ok=False);tic=time.perf_counter()
    def save(n,v):(D/n).write_text(json.dumps(v,indent=2),encoding='utf8')
    cfg=json.loads((P/'config_baseline.json').read_text());cfg['wire']=dict(modes=18,cells=80,qmain=10,qarm=24,qground=180)
    cfg['mesh'].update(nx=16,ny=8,nz=3,z_edges_m=[-.0013,-.00129,-.00001,0.],extra_y_edges_m=[-.0111,-.0089,.0089,.0111]);cfg['max_memory_gib']=64;cfg['max_unknowns']=5000;save('config.json',cfg);model=build_model(cfg);save('geometry.json',model['metadata'])
    xyz,shapes,radii,indices=union_quadrature(model)
    def progress(v):
        save('static_progress.json',v)
        if v['blocks_done']%8==0:print('FINER STATIC',json.dumps(v),flush=True)
    potential,audit=build_static_matrix(xyz,shapes,radii,order=12,workers=12,block_rows=64,progress=progress)
    save('static_kernel.json',audit);L,C=static_grams(model,potential,indices);np.savez_compressed(D/'static_grams.npz',L=L,C=C)
    ec=np.linalg.eigvalsh((C+C.T)/2);el=np.linalg.eigvalsh((L+L.T)/2);energy=dict(charge_min=float(ec[0]),charge_max=float(ec[-1]),current_min=float(el[0]),current_max=float(el[-1]))
    save('energy.json',energy);print('FINER ENERGY',json.dumps(energy),flush=True)
    assert ec[0]>-1e-7*ec[-1] and el[0]>-1e-7*el[-1]
    del potential;rows=[];checks=[]
    for idx,f in enumerate((1.5e9,2.5e9)):
        K,rad,kc=assemble_repaired(model,f,L,C,cfg['integration']);rr,cc,st,_=solve_loaded(model,K,rad,'PEC',f,cfg['materials'])
        rows.extend(dict(index=idx,**r) for r in rr);checks.append(dict(f_Hz=f,field=kc,solve=cc));save('checks.json',checks)
        np.savez_compressed(D/f'state_{idx}.npz',K=K,rad=rad,**{m+'_'+k:v for m,s in st.items() for k,v in s.items()})
        with (D/'responses.csv').open('w',newline='') as h:
            w=csv.DictWriter(h,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
        print('FINER PEC',f,[{k:r[k] for k in ('mode','NEXT_c_real','NEXT_c_imag','power_balance_relative')} for r in rr],flush=True)
    save('complete.json',dict(rows=len(rows),seconds=time.perf_counter()-tic,material_stage_enabled=False,PEC_gate_passed=False))
    print('FINER COMPLETE',time.perf_counter()-tic,flush=True)
if __name__=='__main__':main()
