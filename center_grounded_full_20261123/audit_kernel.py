"""Server-only audit of the preserved GI complex-tanh overflow warning."""
from pathlib import Path
import sys,json,platform,warnings
import numpy as np
assert platform.node().upper()=='DESKTOP-730NDTB'
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P/'dependencies'))
import gi_source as g
f=np.linspace(1e6,2.5e9,100);u=np.r_[0.,np.geomspace(1e-10,6000,2000)];results=[]
for sigma in (16500.,3.5e7):
    alpha=u[None,:]/.008;omega=2*np.pi*f[:,None]
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter('always');original=g.surface_decay(alpha,omega,.0013,sigma)
    q=g.decay(alpha,omega,sigma);qb=g.decay(alpha,omega,0.);ee=np.exp(-2*q*.0013);th=(1-ee)/(1+ee)
    stable=q*(qb+q*th)/(q+qb*th)
    results.append(dict(sigma=sigma,samples=int(original.size),all_finite=bool(np.isfinite(original).all()),max_relative=float(np.max(abs(original-stable)/np.maximum(abs(stable),1e-300))),warning_messages=[str(w.message) for w in caught]))
(P/'kernel_audit.json').write_text(json.dumps(results,indent=2));print(json.dumps(results),flush=True)
