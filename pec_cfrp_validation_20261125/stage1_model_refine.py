"""Refine a failed numerical convergence gate; do not change physical kernel."""
import os
for k in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS'):os.environ[k]='1'
from pathlib import Path
import json,csv,time,platform
import numpy as np
assert platform.node().upper()=='DESKTOP-730NDTB'
import wire_reaction as w
P=Path(__file__).resolve().parent
def main():
    assert not (P/'refine18_started.json').exists()
    (P/'refine18_started.json').write_text(json.dumps(dict(epoch=time.time(),reason='previous FEXT convergence 0.212dB > fixed 0.2dB; no tolerance relaxation')))
    model=w.discretize(modes=18,cells=80,qmain=10,qarm=24,qground=180);rows=[];checks=[];zz={}
    for i,f in enumerate(np.linspace(1e6,2.5e9,100)):
        Z,ck=w.impedance(model,f);checks.append(dict(index=i,**ck));zz[str(i)]=dict(real=Z.real.tolist(),imag=Z.imag.tolist())
        for mode in ('CM','DM'):rows.append(dict(method='dynamic_PEC_refined18',mode=mode,index=i,f_Hz=f,**w.observable(Z,mode)))
        if i%10==0:print('REFINE18',i,flush=True)
    with (P/'stage1_refined18_model.csv').open('w',newline='') as h:
        a=csv.DictWriter(h,fieldnames=list(rows[0]));a.writeheader();a.writerows(rows)
    (P/'stage1_refined18_Z.json').write_text(json.dumps(zz));(P/'stage1_refined18_checks.json').write_text(json.dumps(checks,indent=2));(P/'refine18_complete.json').write_text(json.dumps(dict(epoch=time.time())))
    print('REFINE18 COMPLETE',flush=True)
if __name__=='__main__':main()
