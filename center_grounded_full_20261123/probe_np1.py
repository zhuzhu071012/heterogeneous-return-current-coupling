import os
for k in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS'):os.environ[k]='1'
from pathlib import Path
import platform,sys,subprocess,time,json
import numpy as np
assert platform.node().upper()=='DESKTOP-730NDTB'
import topology as p
P=Path(__file__).resolve().parent
p.P=P/'probe_np1';p.P.mkdir(exist_ok=True);p.fb.ROOT=p.P;p.fb.FIELD=p.P/'field';p.fb.FIELD.mkdir(exist_ok=True)
def grid(level):
    pts=np.array([(x,y) for x in np.round(np.linspace(0,.24,61),12) for y in np.round(np.linspace(-.06,.06,61),12)])
    tri=[]
    for i in range(60):
        for j in range(60):
            a=i*61+j;b=(i+1)*61+j;tri.extend([(a,b,b+1),(a,b+1,a+1)])
    return pts,np.array(tri),[]
p.mesh=grid
j=dict(name='AA_SP_probe',kind='AA',mode='DM',level='M2',f_Hz=1e6)
s=p.input_text(j)
s='\n'.join(x for x in s.splitlines() if not x.startswith(('A1:','LZ:','FR:','DA:','OS:','EN')))+'\n'
for lab in range(1,9):s+=f'A1: {0 if lab==1 else 1} : {lab} : 0 : : : {1 if lab<=2 else 0} : 0 : : : : 50\n'
s+='FR: 1 : 0 : : : : 1000000\nSP: : : : : : 50\nDA: : : : : 0\nEN\n'
(p.fb.FIELD/(j['name']+'.pre')).write_text(s,encoding='ascii')
t=time.time()
with (p.P/'run.log').open('w') as h:r=subprocess.run([p.fb.FEKO,j['name'],'--execute-prefeko','-np','1','--use-gpu','0'],cwd=p.fb.FIELD,stdout=h,stderr=subprocess.STDOUT)
print(json.dumps(dict(code=r.returncode,seconds=time.time()-t)),flush=True)

