"""Frozen geometry PEC-plane controls. Server only; no calibration."""
import os
for k in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS'):os.environ[k]='1'
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor,as_completed
import platform,json,csv,time,hashlib,zipfile,shutil
import numpy as np
import psutil
assert platform.node().upper()=='DESKTOP-730NDTB'
import frozen_campaign as c
import sp_export
P=Path(__file__).resolve().parent;p=c.p
F=np.linspace(1e6,2.5e9,100)
CHECKS=(0,26,27,30,54,58,82,86,99)

def save(name,v):c.save(name,v)
def input_text(job):
    s=c.input_text(job)
    if job['plane']=='infinite_PEC':
        s='\n'.join(x for x in s.splitlines() if not x.startswith(('IN ','SK:')))+'\n'
        s=s.replace('PW: 0','BO: 2\nPW: 0')
    elif job['plane']=='finite_PEC':
        s='\n'.join(x for x in s.splitlines() if not x.startswith('SK:'))+'\n'
    else:raise ValueError(job['plane'])
    return s

def main():
    assert not (P/'controls_started.json').exists(),'Do not relaunch'
    assert psutil.virtual_memory().available>32*2**30
    p.P=P;p.fb.ROOT=P;p.fb.FIELD=P/'field';p.fb.FIELD.mkdir();p.mesh=c.grid;p.fb.input_text=input_text
    save('controls_started.json',dict(host=platform.node(),epoch=time.time(),fitted=False))
    pilot=dict(name='infinite_PEC_probe_i026',kind='AA',mode='DM',level='M2',index=26,f_Hz=float(F[26]),plane='infinite_PEC')
    pilot=p.fb.run_one(pilot);save('probe.json',pilot)
    assert pilot['returncode']==0 and pilot['finished'],pilot
    text=(p.fb.FIELD/(pilot['name']+'.out')).read_text(errors='replace')
    save('probe_ground_lines.json',[line for line in text.splitlines() if any(k in line.lower() for k in ('ground','reflect','pec plane','image'))])
    assert not pilot['warnings'],pilot['warnings']
    jobs=[dict(name=f'infinite_PEC_M2_i{i:03d}',kind='AA',mode='DM',level='M2',index=i,f_Hz=float(f),plane='infinite_PEC') for i,f in enumerate(F)]
    jobs +=[dict(name=f'{plane}_{level}_i{i:03d}',kind='AA',mode='DM',level=level,index=i,f_Hz=float(F[i]),plane=plane,ground_segments=g) for plane,level,g in [('finite_PEC','M2',3),('infinite_PEC','M3',6)] for i in CHECKS]
    results=[]
    with ThreadPoolExecutor(max_workers=16) as pool:
        for future in as_completed([pool.submit(p.fb.run_one,j) for j in jobs]):
            results.append(future.result());save('controls_progress.json',dict(completed=len(results),total=len(jobs),failed=sum(not r['finished'] or r['returncode']!=0 for r in results)));save('control_results.json',results)
    assert all(r['finished'] and r['returncode']==0 for r in results)
    rows=[]
    for start in range(0,len(jobs),40):
        batch=jobs[start:start+40];sp_export.export(['field/'+j['name'] for j in batch],f'controls_export_{start:03d}')
        for j in batch:
            for row in c.parse(p.fb.FIELD/j['name'],j):rows.append(dict(plane=j['plane'],**row))
    with (P/'control_responses.csv').open('w',newline='') as h:
        w=csv.DictWriter(h,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    save('controls_complete.json',dict(epoch=time.time(),field_solutions=len(results)+1,rows=len(rows),warning_cases=sum(bool(r['warnings']) for r in results)))
    print('CONTROLS COMPLETE',flush=True)
if __name__=='__main__':main()
