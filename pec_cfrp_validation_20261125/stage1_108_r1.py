import os
for k in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS'):os.environ[k]='1'
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor,as_completed
import json,csv,time,platform,hashlib
import numpy as np,psutil
assert platform.node().upper()=='DESKTOP-730NDTB'
import frozen_campaign as c
import sp_export,wire_reaction as w
P=Path(__file__).resolve().parent;OLD=P.parent/'heterogeneous_cm_repair_20261124';F=np.linspace(1e6,2.5e9,100)
def save(name,v):c.save(name,v)
def csvsave(name,rows):
    with (P/name).open('w',newline='') as h:
        a=csv.DictWriter(h,fieldnames=list(rows[0]));a.writeheader();a.writerows(rows)
def input_text(job):
    s=c.input_text(job);s='\n'.join(x for x in s.splitlines() if not x.startswith(('IN ','SK:')))+'\n'
    return s.replace('PW: 0','BO: 2\nPW: 0')
def main():
    assert not (P/'stage1_108_started.json').exists()
    save('stage1_108_started.json',dict(epoch=time.time(),host=platform.node()))
    p=c.p;p.P=P;p.fb.ROOT=P;p.fb.FIELD=P/'field';p.fb.FIELD.mkdir(exist_ok=True);p.mesh=c.grid;p.fb.input_text=input_text
    oldrows=list(csv.DictReader((OLD/'control_responses.csv').open()));reused=[r for r in oldrows if r['plane']=='infinite_PEC']
    jobs=[]
    for count,g in [(96,6),(108,9)]:
        for i,f in enumerate(F):
            if count==96 and any(int(r['index'])==i and r['variant']=='M3' for r in reused):continue
            jobs.append(dict(name=f'PEC_n{count}_g{g}_i{i:03d}',kind='AA',mode='DM',level='M2',index=i,f_Hz=float(f),main_segments=count,ground_segments=g))
    probe=dict(name='PEC_n108_probe',kind='AA',mode='DM',level='M2',index=82,f_Hz=float(F[82]),main_segments=108,ground_segments=9)
    result=p.fb.run_one(probe);save('probe108.json',result)
    assert result['finished'] and result['returncode']==0 and not result['warnings'],result
    def fields():
        results=[]
        with ThreadPoolExecutor(max_workers=16) as pool:
            for ft in as_completed([pool.submit(p.fb.run_one,j) for j in jobs]):
                results.append(ft.result());save('stage1_field_progress.json',dict(completed=len(results),total=len(jobs)));save('stage1_field_results.json',results)
        assert all(r['finished'] and r['returncode']==0 for r in results)
        rows=[]
        for start in range(0,len(jobs),40):
            batch=jobs[start:start+40];sp_export.export(['field/'+j['name'] for j in batch],f'stage1_export_{start:03d}')
            for j in batch:
                for row in c.parse(p.fb.FIELD/j['name'],j):rows.append(dict(main_segments=j['main_segments'],ground_segments=j['ground_segments'],**row))
        csvsave('stage1_new_feko.csv',rows)
        save('stage1_field_complete.json',dict(solves=len(results)+1,warnings=sum(bool(r['warnings']) for r in results)))
    def model():
        model=w.discretize(modes=14,cells=60,qmain=10,qarm=20,qground=140);rows=[];checks=[];zz={}
        for i,f in enumerate(F):
            Z,ck=w.impedance(model,f);checks.append(dict(index=i,**ck));zz[str(i)]=dict(real=Z.real.tolist(),imag=Z.imag.tolist())
            for mode in ('CM','DM'):rows.append(dict(method='dynamic_PEC_fine',mode=mode,index=i,f_Hz=f,**w.observable(Z,mode)))
            if i%10==0:print('PEC MODEL FINE',i,flush=True)
        csvsave('stage1_fine_model.csv',rows);save('stage1_model_checks.json',checks);save('stage1_fine_Z.json',zz)
    with ThreadPoolExecutor(max_workers=2) as pool:
        a=pool.submit(fields);b=pool.submit(model);a.result();b.result()
    save('stage1_complete.json',dict(epoch=time.time(),gate_not_yet_evaluated=True))
    print('STAGE1 SOLVES COMPLETE',flush=True)
if __name__=='__main__':main()

