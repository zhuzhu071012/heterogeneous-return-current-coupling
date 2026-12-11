"""Correct integration on the frozen coarse space, PEC ONLY before gate."""
from pathlib import Path
import os,sys,json,time,csv,warnings
for k in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS'):os.environ[k]='8'
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P/'legacy'))
import numpy as np
from geometry import build_model
from materials import server_only
from solver import solve_loaded
from averaged_static import build_static_matrix,union_quadrature
from repaired_field import static_grams,assemble_repaired
def save(n,v):(P/n).write_text(json.dumps(v,indent=2),encoding='utf8')
def main():
    server_only();assert not (P/'repair_started.json').exists();tic=time.perf_counter()
    cfg=json.loads((P/'config_baseline.json').read_text());save('repair_started.json',dict(epoch=time.time(),configuration=cfg,material_stage_enabled=False))
    model=build_model(cfg);save('repair_geometry.json',model['metadata']);xyz,shapes,radii,indices=union_quadrature(model)
    subset=np.unique(np.linspace(0,len(xyz)-1,16).astype(int));ss,audit=build_static_matrix(xyz[subset],shapes[subset],radii[subset],order=12,workers=1)
    save('repair_small_kernel_check.json',audit);print('SMALL KERNEL',json.dumps(audit),flush=True)
    assert audit['max_analytic_self_relative']<1e-5 and audit['max_pair_Cauchy_Schwarz_ratio']<1+1e-6,audit
    def progress(v):
        save('repair_static_progress.json',v)
        if v['blocks_done']%4==0:print('STATIC',json.dumps(v),flush=True)
    potential,audit=build_static_matrix(xyz,shapes,radii,order=12,workers=4,block_rows=64,progress=progress)
    np.save(P/'repaired_static_potential.npy',potential);save('repair_static_kernel.json',audit)
    L,C=static_grams(model,potential,indices);np.savez_compressed(P/'repaired_static_grams.npz',L=L,C=C)
    ec=np.linalg.eigvalsh((C+C.T)/2);el=np.linalg.eigvalsh((L+L.T)/2)
    energy=dict(charge_min=float(ec[0]),charge_max=float(ec[-1]),charge_min_relative=float(ec[0]/ec[-1]),current_min=float(el[0]),current_max=float(el[-1]),current_min_relative=float(el[0]/el[-1]))
    save('repair_static_energy.json',energy);print('STATIC ENERGY',json.dumps(energy),flush=True)
    assert ec[0]>-1e-7*ec[-1] and el[0]>-1e-7*el[-1],energy
    rows=[];checks=[];states={}
    for index,f in enumerate((1e6,1e8,1.5e9,2.5e9)):
        K,rad,kc=assemble_repaired(model,f,L,C,cfg['integration'])
        rr,cc,st,_=solve_loaded(model,K,rad,'PEC',f,cfg['materials'],schur_check=False)
        rows.extend(dict(index=index,**r) for r in rr);checks.append(dict(index=index,f_Hz=f,field=kc,solve=cc))
        for mode,v in st.items():
            for name,data in v.items():states[f'{index}_{mode}_{name}']=data
        print('PEC REPAIRED',index,[{k:r[k] for k in ('mode','NEXT_c_real','FEXT_c_real','power_balance_relative')} for r in rr],flush=True)
    with (P/'repaired_PEC_responses.csv').open('w',newline='') as h:
        w=csv.DictWriter(h,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    np.savez_compressed(P/'repaired_PEC_states.npz',**states);save('repair_checks.json',checks)
    save('repair_complete.json',dict(rows=len(rows),seconds=time.perf_counter()-tic,static_energy_necessary_pass=True,PEC_reference_gate_passed=False,material_stage_enabled=False))
    print('REPAIR COMPLETE',time.perf_counter()-tic,flush=True)
if __name__=='__main__':main()
