"""Small original-paper MTL sweep. Run exclusively on the authorized server."""
import os
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):os.environ[k]='1'
from pathlib import Path
import sys,json,hashlib,time,platform
ROOT=Path(__file__).parent
sys.path.insert(0,str(ROOT/'dependencies'))
import numpy as np
import scipy
import run_validation as rv

def main():
    if platform.node().upper()!='DESKTOP-730NDTB':raise RuntimeError('Server only')
    out=ROOT/'results';out.mkdir(exist_ok=False)
    start=time.perf_counter()
    cfg=json.loads((ROOT/'dependencies'/'config.json').read_text(encoding='utf-8-sig'))
    f=np.unique(np.r_[np.geomspace(1e5,2.5e8,200),json.loads((ROOT/'sample_frequencies.json').read_text()),[1e5,1e6,1e7,31.08e6,1e8,2e8]])
    cases=[('free','free',0,16500.),('pec','pec',0,16500.),('gi','gi',0,16500.),
           ('dg20','dg',20,16500.),('dg50','dg',50,16500.),('dg150','dg',150,16500.),
           ('dg5000','dg',50,5000.),('dg40000','dg',50,40000.)]
    manifest={'host':platform.node(),'python':platform.python_version(),'numpy':np.__version__,'scipy':scipy.__version__,
        'source_sha256':{str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in list((ROOT/'dependencies').glob('*'))+[Path(__file__),ROOT/'sample_frequencies.json',ROOT/'PROTOCOL.md'] if p.is_file()},
        'frequency_count':len(f),'frequency_definition':'200 log 0.1-250 MHz plus raster-derived comparison points and six check points',
        'cases':[]}
    for name,kind,ng,sigma in cases:
        tic=time.perf_counter();cc=dict(cfg,ground_conductivity_S_m=sigma)
        arrays={k:[] for k in (*rv.KEYS,'NEXT','FEXT','Zin_DM')};checks=[]
        for freq in f:
            Z,Y=rv.matrices(cc,kind,ng,float(freq));a,diag=rv.solve_parity(Z,Y,cc,ng)
            obs=rv.observables(a,ng)
            for k in arrays:arrays[k].append(a[k] if k in a else obs[k])
            if freq in (1e5,1e6,1e7,31.08e6,1e8,2e8):
                b,_=rv.solve_parity(Z,Y,cc,ng,'expm')
                checks.append({'f_Hz':float(freq),**rv.comparison(a,b,ng)})
        np.savez_compressed(out/f'{name}.npz',f_Hz=f,**{k:np.asarray(v) for k,v in arrays.items()})
        item=dict(name=name,kind=kind,ng=ng,sigma_S_m=sigma,configuration=cc,checks=checks,seconds=time.perf_counter()-tic,
             original_1e6_voltage_gate_pass=all(t['pass_original_voltage_gate'] for t in checks))
        manifest['cases'].append(item)
        print(name,'n_freq',len(f),'seconds',round(item['seconds'],3),'max_voltage_crosscheck',max(x['V_relative_2norm'] for x in checks),flush=True)
        (out/'progress.json').write_text(json.dumps(manifest,indent=2))
    manifest['elapsed_seconds']=time.perf_counter()-start
    manifest['outputs_sha256']={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in out.glob('*.npz')}
    (out/'manifest.json').write_text(json.dumps(manifest,indent=2))
    print('COMPLETE',manifest['elapsed_seconds'],flush=True)

if __name__=='__main__':main()
