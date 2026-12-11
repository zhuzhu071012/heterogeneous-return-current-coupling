"""Check a standard MoM matrix accelerator against exact same-mesh LU."""
import os
for k in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS'):os.environ[k]='1'
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor,as_completed
import json,csv,platform
assert platform.node().upper()=='DESKTOP-730NDTB'
import stage2_serial_r3 as s
P=Path(__file__).resolve().parent;p=s.c.p;p.P=P;p.fb.ROOT=P;p.fb.FIELD=P/'field';p.mesh=s.board
original=s.input_text
def input_text(job):return original(job).replace('EG:','FM: 4 : : : 0\nEG:')
s.input_text=input_text
def main():
    assert not (P/'ACA4_probe_results.json').exists()
    jobs=[dict(name=f'ACA4_{mat}_i{i:03d}',kind='CC' if mat=='CC' else 'AA',mode='DM',level='B2',index=i,f_Hz=float(s.F[i]),main_segments=64,ground_segments=3,boundary='finite_CFRP' if mat=='CC' else 'finite_PEC',processes=1) for mat in ('PEC','CC') for i in s.CHECKS]
    results=[]
    with ThreadPoolExecutor(max_workers=6) as pool:
        for fut in as_completed([pool.submit(s.run_one,j) for j in jobs]):results.append(fut.result())
    s.save('ACA4_probe_results.json',results)
    if not all(r['finished'] and r['returncode']==0 for r in results):return
    s.sp_export.export(['field/'+j['name'] for j in jobs],'ACA4_probe_export');rows=[]
    for j in jobs:
        text=(P/'field'/(j['name']+'.out')).read_text(errors='replace')
        s.save(j['name']+'_method_lines.json',[l for l in text.splitlines() if 'ACA' in l or 'cross' in l.lower() or 'threshold' in l.lower()])
        for row in s.c.parse(P/'field'/j['name'],j):rows.append(dict(boundary=j['boundary'],**row))
    s.csvsave('ACA4_probe_responses.csv',rows)
    print('ACA PROBE COMPLETE',flush=True)
if __name__=='__main__':main()


