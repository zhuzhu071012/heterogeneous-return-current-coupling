"""One same-physics serial execution check; no MPI or system changes."""
import os
for k in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS'):os.environ[k]='1'
from pathlib import Path
import subprocess,json,time,platform
assert platform.node().upper()=='DESKTOP-730NDTB'
import stage2_serial_r3 as s
P=Path(__file__).resolve().parent;p=s.c.p;p.P=P;p.fb.ROOT=P;p.fb.FIELD=P/'field';p.mesh=s.board
j=dict(name='PEC_serialBLAS_probe',kind='AA',mode='DM',level='B2',index=82,f_Hz=float(s.F[82]),main_segments=64,ground_segments=3,boundary='finite_PEC',processes=1)
assert not (P/'serial_blas_probe.json').exists()
(P/'field'/(j['name']+'.pre')).write_text(s.input_text(j),encoding='ascii')
env=os.environ.copy();env.update(OMP_NUM_THREADS='16',MKL_NUM_THREADS='16',MKL_DYNAMIC='FALSE')
start=time.time()
with (P/'serial_blas_probe.launch.log').open('w') as h:
    proc=subprocess.Popen([p.fb.FEKO,j['name'],'--execute-prefeko','-np','1','--use-gpu','0'],cwd=P/'field',env=env,stdout=h,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW)
    (P/'serial_blas_probe_launch.json').write_text(json.dumps(dict(pid=proc.pid,epoch=start)))
    code=proc.wait()
out=(P/'field'/(j['name']+'.out')).read_text(errors='replace')
r=dict(returncode=code,finished='Finished:' in out,seconds=time.time()-start,warnings=[l for l in out.splitlines() if 'WARNING' in l or 'ERROR' in l],timing_lines=[l for l in out.splitlines() if 'GFLOPS' in l or 'total times:' in l])
(P/'serial_blas_probe.json').write_text(json.dumps(r,indent=2));print(json.dumps(r,indent=2))
