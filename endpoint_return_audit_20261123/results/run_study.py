"""Server-only diagnostic audit. Ablations are not calibrated replacement models."""
import os
for key in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS'):os.environ[key]='1'
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor,as_completed
import csv,json,re,time,hashlib,zipfile,shutil,platform
import numpy as np
import psutil
assert platform.node().upper()=='DESKTOP-730NDTB'
import frozen_campaign as c
import mtl as m
p=c.p;P=Path(__file__).resolve().parent;OLD=P.parent/'heterogeneous_center_grounded_full_20261123'
FREQ=np.linspace(1e6,2.5e9,100);INDICES=(0,26,27,30,54,82,99)
def save(name,value):c.save(name,value)
def csvsave(name,rows):
    with (P/name).open('w',newline='') as h:
        w=csv.DictWriter(h,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def field_input(job):return p.input_text(job).replace('OS: 3','OS: 1')
def run_fields():
    jobs=[dict(name=f'AA_CM_i{i:03d}_g{g}',kind='AA',mode='CM',level='M2',index=i,f_Hz=float(FREQ[i]),ground_segments=g) for g,ii in [(3,INDICES),(6,(26,82))] for i in ii]
    p.P=P;p.fb.ROOT=P;p.fb.FIELD=P/'field';p.fb.FIELD.mkdir();p.mesh=c.grid;p.fb.input_text=field_input
    reference_cfm=OLD/'field/AA_M2_i026_ground.cfm'
    checks=[]
    reftext=(OLD/'field/AA_M2_i026.pre').read_text(encoding='ascii')
    expected=[x for x in reftext.splitlines() if x.startswith(('DP: C','DP: A','DP: N','LZ:'))]
    # SP reference carries automatic port loads rather than LZ cards; wire/load coordinates
    # and explicit direct-source voltages are instead frozen from the prior pilot geometry.
    expected_wire=[x for x in expected if not x.startswith('LZ:')]
    for j in jobs:
        s=field_input(j);wire=[x for x in s.splitlines() if x.startswith(('DP: C','DP: A','DP: N'))]
        assert wire==expected_wire
        assert (p.fb.FIELD/(j['name']+'_ground.cfm')).read_bytes()==reference_cfm.read_bytes()
        checks.append(dict(name=j['name'],board_CFM_identical=True,main_arm_node_coordinates_identical=True,ground_segments=j['ground_segments']))
    save('field_geometry_checks.json',checks)
    results=[]
    with ThreadPoolExecutor(max_workers=9) as pool:
        for fut in as_completed([pool.submit(p.fb.run_one,j) for j in jobs]):
            results.append(fut.result());save('field_progress.json',results)
    assert all(r['returncode']==0 and r['finished'] for r in results)
    save('field_results.json',results);p.fb.export(results,'fields')
    rows=[dict(ground_segments=j['ground_segments'],index=j['index'],**p.parse(j)) for j in jobs]
    csvsave('field_responses.csv',rows)
    print('FIELD AUDIT COMPLETE',flush=True)
def build_K_without_star(f,method):
    K,D=m.network(f,method,'AA');n=96
    if method!='DG-MTL':return K,D
    K=np.zeros_like(K)
    for st in (0,1):
        yy,_,_=m.section(f,method,'A','modal');ii=np.arange(st*n,(st+2)*n);K[np.ix_(ii,ii)]+=yy
    return K,D
def run_ablations():
    L=np.array(json.loads((OLD/'endpoint_network.json').read_text())['L_H'])
    ends=np.array([0,0,1,1,0,0,1,1,0,1,0,1]);pairs=np.array([0,0,0,0,1,1,1,1,0,0,1,1])
    variants={'full_L':L,'no_L':np.zeros_like(L),'self_only_L':np.diag(np.diag(L)),'no_cross_end_L':L*(ends[:,None]==ends[None,:]),'no_cross_pair_L':L*(pairs[:,None]==pairs[None,:])}
    save('inductance_blocks.json',dict(matrix_H=L.tolist(),self_nH=(np.diag(L)*1e9).tolist(),cross_end_max_abs_nH=float(abs(L[ends[:,None]!=ends[None,:]]).max()*1e9),cross_pair_max_abs_nH=float(abs(L[pairs[:,None]!=pairs[None,:]]).max()*1e9),end_ids=ends.tolist(),pair_ids=pairs.tolist(),min_eigenvalue_H={k:float(np.linalg.eigvalsh(v).min()) for k,v in variants.items()},fitted=False,warning='Removed physical interactions and removed end-star are diagnostic ablations, not validated alternatives.'))
    rows=[];replay=[];ref=list(csv.DictReader((OLD/'mtl_responses.csv').open()));lookup={(r['method'],r['mode'],int(r['index']),r['variant']):r for r in ref if r['kind']=='AA'}
    for i,f in enumerate(FREQ):
        for method in ('DG-MTL','GI-MTL'):
            K,D=m.network(float(f),method,'AA')
            for name,LL in variants.items():
                for mode in ('DM','CM'):
                    a,v=m.solve(K,D,f,LL,mode);rows.append(dict(method=method,mode=mode,index=i,f_Hz=f,variant=name,**a))
                    if name in ('full_L','no_L'):
                        rr=lookup[(method,mode,i,'geometry_L' if name=='full_L' else 'ideal_endpoint')]
                        vv=np.array([complex(float(rr[f'port{k+1}_real']),float(rr[f'port{k+1}_imag'])) for k in range(8)])
                        replay.append(float(np.linalg.norm(v-vv)/np.linalg.norm(vv)))
            if method=='DG-MTL':
                KK,DD=build_K_without_star(float(f),method)
                for mode in ('DM','CM'):
                    a,v=m.solve(KK,DD,f,L,mode);rows.append(dict(method=method,mode=mode,index=i,f_Hz=f,variant='no_ground_end_star',**a))
        if i%10==0:print('ABLATION',i,'/100',flush=True)
    csvsave('ablation_responses.csv',rows)
    save('ablation_checks.json',dict(rows=len(rows),max_baseline_replay_relative=max(replay),all_finite=bool(all(np.isfinite(v) for r in rows for v in r.values() if isinstance(v,(float,np.floating)))),max_residual=max(r['boundary_residual'] for r in rows)))
    assert max(replay)<1e-9
    print('ABLATION AUDIT COMPLETE',flush=True)
def main():
    assert not (P/'started.json').exists(),'Do not relaunch'
    assert psutil.virtual_memory().available>64*2**30 and shutil.disk_usage(P).free>8*2**30
    save('started.json',dict(host=platform.node(),epoch=time.time(),available_GiB=psutil.virtual_memory().available/2**30,free_disk_GiB=shutil.disk_usage(P).free/2**30))
    (P/'baseline').mkdir();shutil.copy2(OLD/'feko_responses.csv',P/'baseline/feko_responses.csv');shutil.copy2(OLD/'endpoint_network.json',P/'baseline/endpoint_network.json')
    with ThreadPoolExecutor(max_workers=2) as pool:
        fields=pool.submit(run_fields);abl=pool.submit(run_ablations);fields.result();abl.result()
    save('solves_complete.json',dict(epoch=time.time(),field_solutions=9,ablation_complete=True))
    print('SOLVES COMPLETE',flush=True)
if __name__=='__main__':main()
