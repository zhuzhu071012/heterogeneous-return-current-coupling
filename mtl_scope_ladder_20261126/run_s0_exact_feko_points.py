"""Traditional GI/DG only; frozen paper inputs at exact saved FEKO frequencies."""
import os,sys,json,csv,time,platform,hashlib
for k in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS'):os.environ[k]='1'
from pathlib import Path
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P/'dependencies'))
import numpy as np
import run_validation as rv
assert platform.node().upper()=='DESKTOP-730NDTB'
def main():
    D=P/'s0';D.mkdir(exist_ok=False);tic=time.perf_counter();cfg=json.loads((P/'dependencies/config.json').read_text(encoding='utf-8-sig'))
    ref=list(csv.DictReader((P/'frozen_feko.csv').open()));freq=sorted({float(r['f_Hz']) for r in ref});rows=[];checks=[]
    (D/'input.json').write_text(json.dumps(dict(config=cfg,frequencies_Hz=freq,dependency_sha256={q.name:hashlib.sha256(q.read_bytes()).hexdigest() for q in (P/'dependencies').glob('*.py')}),indent=2))
    for kind,ng in [('free',0),('pec',0),('gi',0),('dg',20),('dg',50),('dg',150)]:
        name=f'{kind}{ng if ng else ""}';states={k:[] for k in rv.KEYS}
        for f in freq:
            Z,Y=rv.matrices(cfg,kind,ng,f);a,diag=rv.solve_parity(Z,Y,cfg,ng);obs=rv.observables(a,ng)
            if f in (1e6,31.08e6,125e6,250e6):
                b,_=rv.solve_parity(Z,Y,cfg,ng,'expm');checks.append(dict(name=name,f_Hz=f,**rv.comparison(a,b,ng)))
            r=dict(name=name,f_Hz=f)
            for k,z in obs.items():r[k+'_real']=float(complex(z).real);r[k+'_imag']=float(complex(z).imag)
            # Uniform CSV schema across DG and GI; retain common observables only.
            r={k:v for k,v in r.items() if not k.startswith('ground_')};rows.append(r)
            for k in states:states[k].append(a[k])
        np.savez_compressed(D/(name+'.npz'),f_Hz=freq,**{k:np.array(v) for k,v in states.items()})
        print('S0 MODEL',name,len(freq),flush=True)
    with (D/'responses.csv').open('w',newline='') as h:
        w=csv.DictWriter(h,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    (D/'checks.json').write_text(json.dumps(checks,indent=2));(D/'complete.json').write_text(json.dumps(dict(seconds=time.perf_counter()-tic,rows=len(rows),stages_1_to_4_enabled=False),indent=2));print('S0 COMPLETE',time.perf_counter()-tic,flush=True)
if __name__=='__main__':main()
