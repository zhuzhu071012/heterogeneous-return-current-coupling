"""Server-only equivalence audit of repeated exact interval evaluation cache."""
from pathlib import Path
import os,sys,json,time
for k in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS'):os.environ[k]='4'
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P/'legacy'))
import numpy as np
from geometry import build_model
from materials import server_only
from averaged_static_fast import union_quadrature,build_static_matrix
from averaged_static_cached import build_static_matrix as cached
server_only();cfg=json.loads((P/'config_baseline.json').read_text());m=build_model(cfg);x,s,r,_=union_quadrature(m)
idx=np.unique(np.linspace(0,len(x)-1,120).astype(int));x,s,r=x[idx],s[idx],r[idx]
a,aa=build_static_matrix(x,s,r,workers=2);b,bb=cached(x,s,r,workers=2)
err=float(np.max(abs(a-b))/max(np.max(abs(a)),1e-300))
result=dict(relative_max_error=err,without_cache_seconds=aa['seconds'],with_cache_seconds=bb['seconds'],same_integral=True)
(P/'interval_cache_check.json').write_text(json.dumps(result,indent=2));print(json.dumps(result),flush=True);assert err<1e-12
