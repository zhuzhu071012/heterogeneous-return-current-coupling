import os
for k in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS'):os.environ[k]='1'
from pathlib import Path
import platform,json,csv,time
import numpy as np
assert platform.node().upper()=='DESKTOP-730NDTB'
import wire_reaction as w
P=Path(__file__).resolve().parent
F=np.linspace(1e6,2.5e9,100)

def main():
    assert not (P/'reaction_started.json').exists(),'Do not relaunch'
    (P/'reaction_started.json').write_text(json.dumps(dict(epoch=time.time(),fitted=False)))
    model=w.discretize(modes=6)
    (P/'reaction_discretization.json').write_text(json.dumps({k:v for k,v in model.items() if not isinstance(v,np.ndarray)},indent=2))
    rows=[];checks=[];impedances={}
    # Pilot is deliberately away from the zero-frequency conditioning limit.
    for i in [26,27,54,82,99,0,30]:
        f=F[i];Z,check=w.impedance(model,f);impedances[str(i)]=dict(real=Z.real.tolist(),imag=Z.imag.tolist())
        checks.append(dict(index=i,f_Hz=f,**check))
        for mode in ('CM','DM'):rows.append(dict(method='Wire-Green-experimental',variant='dynamic_m6',index=i,f_Hz=f,mode=mode,**w.observable(Z,mode)))
        print('REACTION PILOT',i,check,flush=True)
        (P/'reaction_pilot_checks.json').write_text(json.dumps(checks,indent=2))
        with (P/'reaction_pilot.csv').open('w',newline='') as h:
            a=csv.DictWriter(h,fieldnames=list(rows[0]));a.writeheader();a.writerows(rows)
    (P/'reaction_pilot_Z.json').write_text(json.dumps(impedances))
    (P/'reaction_pilot_complete.json').write_text(json.dumps(dict(epoch=time.time(),rows=len(rows))))
if __name__=='__main__':main()
