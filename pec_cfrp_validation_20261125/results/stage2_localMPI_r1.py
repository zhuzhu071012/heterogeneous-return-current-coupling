"""Only after the PEC gate: independent CFRP correction test, no fitting."""
import os
for k in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS'):os.environ[k]='1'
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor,as_completed
import json,csv,time,platform,subprocess,re,shutil,hashlib
import numpy as np,psutil
assert platform.node().upper()=='DESKTOP-730NDTB'
import frozen_campaign as c
import sp_export,wire_reaction as w,mtl as m
from scipy import linalg
P=Path(__file__).resolve().parent;OLD=P.parent/'heterogeneous_cm_repair_20261124';FULL=P.parent/'heterogeneous_center_grounded_full_20261123';F=np.linspace(1e6,2.5e9,100);CHECKS=(0,13,26,27,30,41,54,58,69,82,86,99)
def save(name,v):c.save(name,v)
def csvsave(name,rows):
    with (P/name).open('w',newline='') as h:
        a=csv.DictWriter(h,fieldnames=list(rows[0]));a.writeheader();a.writerows(rows)
def board(level):
    nx,ny={'B2':(60,60),'B3':(120,60),'B4':(120,120)}[level]
    pts=np.array([(x,y) for x in np.round(np.linspace(0,.24,nx+1),12) for y in np.round(np.linspace(-.06,.06,ny+1),12)]);tri=[]
    for i in range(nx):
        for j in range(ny):
            a=i*(ny+1)+j;b=(i+1)*(ny+1)+j;tri.extend([(a,b,b+1),(a,b+1,a+1)])
    tri=np.array(tri);contacts=[]
    for x in (.02,.22):
        for y in (-.01,.01):
            idx=np.flatnonzero(np.linalg.norm(pts-[x,y],axis=1)<1e-13);assert len(idx)==1
            contacts.append(dict(x=x,y=y,vertex=int(idx[0]),incident=int(np.sum(np.any(tri==idx[0],axis=1)))))
    assert all(a['incident']==6 for a in contacts)
    return pts,tri,contacts
def input_text(job):
    s=c.input_text(job)
    if job['boundary']=='finite_PEC':s='\n'.join(x for x in s.splitlines() if not x.startswith('SK:'))+'\n'
    return s
def run_one(job):
    stem=P/'field'/job['name'];pre=stem.with_suffix('.pre');assert not Path(str(stem)+'_launch.json').exists()
    pre.write_text(input_text(job),encoding='ascii');start=time.time();env=os.environ.copy();nt=job['processes'];env.update(OMP_NUM_THREADS='1',MKL_NUM_THREADS='1')
    command=[c.p.fb.FEKO,job['name'],'--execute-prefeko','-np',str(nt),'--parallel-authenticate','localonly','--machines-file',str(P/'local_machines.feko'),'--use-gpu','0']
    with Path(str(stem)+'.launch.log').open('w') as h:
        proc=subprocess.Popen(command,cwd=P/'field',stdout=h,stderr=subprocess.STDOUT,env=env,creationflags=subprocess.CREATE_NO_WINDOW)
        save('field/'+job['name']+'_launch.json',dict(pid=proc.pid,epoch=start,command=command,job=job))
        # Pure OpenMP avoids an MPI credential dialog. Never leave a prompt
        # waiting unattended; kill only this newly created process tree.
        while proc.poll() is None:
            time.sleep(2)
            log=Path(str(stem)+'.launch.log').read_text(errors='replace')
            if re.search(r'enter.*password|password.*:|credentials.*:',log,re.I):
                subprocess.run(['taskkill','/PID',str(proc.pid),'/T','/F'],capture_output=True);raise RuntimeError('OpenMP execution requested credentials; owned task stopped')
        code=proc.returncode
    text=stem.with_suffix('.out').read_text(errors='replace') if stem.with_suffix('.out').exists() else ''
    result=dict(**job,seconds=time.time()-start,returncode=code,finished='Finished:' in text,warnings=[s.strip() for s in text.splitlines() if 'WARNING' in s or 'ERROR' in s],pre_sha256=hashlib.sha256(pre.read_bytes()).hexdigest())
    save('field/'+job['name']+'_result.json',result);print('MATERIAL FIELD',json.dumps(result),flush=True);return result
def portZ(K,D,f,L):
    Z=np.diag(np.r_[np.full(8,50.),np.zeros(4)])+1j*2*np.pi*f*L;A=np.block([[K,D],[D.T,-Z]]);b=np.zeros((len(A),8));b[-12:-4]=-np.eye(8)
    rr=np.maximum(abs(A).max(axis=1),1e-300);aa=A/rr[:,None];cc=np.maximum(abs(aa).max(axis=0),1e-300);x=linalg.solve(aa/cc[None,:],b/rr[:,None])/cc[:,None]
    return linalg.solve(x[-12:-4],np.eye(8))-50*np.eye(8)
def material_models():
    zz=json.loads((P/'stage1_refined18_Z.json').read_text());refs=json.loads((OLD/'material_increments.json').read_text());L=np.array(json.loads((FULL/'endpoint_network.json').read_text())['L_H']);rows=[];checks=[]
    for i,f in enumerate(F):
        Zg=np.array(zz[str(i)]['real'])+1j*np.array(zz[str(i)]['imag'])
        for method in ('DG-MTL','GI-MTL'):
            K,D=m.network(float(f),method,'CC');Zm=portZ(K,D,f,L);d=refs[f'{method}_{i}'];Z0=np.array(d['reference_real'])+1j*np.array(d['reference_imag']);Z=Zg+Zm-Z0
            for mode in ('CM','DM'):rows.append(dict(method=method,variant='dynamic_PEC_plus_CFRP',mode=mode,index=i,f_Hz=f,**w.observable(Z,mode)))
            S=np.eye(8)-100*linalg.solve(Z+50*np.eye(8),np.eye(8));checks.append(dict(method=method,index=i,S_max_singular=float(linalg.svdvals(S)[0]),reciprocity_relative=float(linalg.norm(Z-Z.T)/linalg.norm(Z))))
        if i%20==0:print('CFRP MODELS',i,flush=True)
    csvsave('stage2_models.csv',rows);save('stage2_model_checks.json',checks)
def main():
    gate=json.loads((P/'stage1_final_gate.json').read_text());assert gate['passed'],'PEC gate failed; do not run material validation'
    assert (P/'stage2_started.json').exists() and not (P/'stage2_field_results.json').exists()
    save('stage2_resumed_localonly.json',dict(epoch=time.time(),gate_passed=True,available_GiB=psutil.virtual_memory().available/2**30,CFRP_model='isotropic effective sigma=16500 S/m, thickness=1.3mm'))
    (P/'local_machines.feko').write_text(platform.node()+':192\n');p=c.p;p.P=P;p.fb.ROOT=P;p.fb.FIELD=P/'field';p.mesh=board
    (P/'baseline').mkdir(exist_ok=True);shutil.copy2(FULL/'feko_responses.csv',P/'baseline/original_feko_responses.csv');shutil.copy2(OLD/'control_responses.csv',P/'baseline/old_PEC_controls.csv')
    old=list(csv.DictReader((OLD/'control_responses.csv').open()));existing={int(a['index']) for a in old if a['plane']=='finite_PEC'}
    pilot=dict(name='PEC_localMPI_probe',kind='AA',mode='DM',level='B2',index=82,f_Hz=float(F[82]),main_segments=64,ground_segments=3,boundary='finite_PEC',processes=8)
    probe=run_one(pilot);save('stage2_localMPI_probe.json',probe);assert probe['finished'] and probe['returncode']==0 and not probe['warnings'],probe
    sp_export.export(['field/'+pilot['name']],'localMPI_probe_export');pr=c.parse(P/'field'/pilot['name'],pilot);errors=[]
    for row in pr:
        rr=next(a for a in old if a['plane']=='finite_PEC' and int(a['index'])==82 and a['mode']==row['mode'])
        for k in ('NEXT_c','FEXT_c','NEXT_d','FEXT_d'):
            a=complex(row[k+'_real'],row[k+'_imag']);b=complex(float(rr[k+'_real']),float(rr[k+'_imag']));errors.append(abs(a-b)/max(abs(b),1e-300))
    save('localMPI_replay.json',dict(max_relative_difference=max(errors)));assert max(errors)<1e-6
    levels=[('B2',64,3,8,12),('B3',96,6,16,6),('B4',108,9,24,6)];alljobs=[];results=[]
    with ThreadPoolExecutor(max_workers=2) as outer:
        modeljob=outer.submit(material_models)
        for level,n,g,processes,workers in levels:
            jobs=[dict(name=f'{mat}_{level}_i{i:03d}',kind='CC' if mat=='CC' else 'AA',mode='DM',level=level,index=i,f_Hz=float(F[i]),main_segments=n,ground_segments=g,boundary='finite_CFRP' if mat=='CC' else 'finite_PEC',processes=processes) for mat in (('PEC',) if level=='B2' else ('PEC','CC')) for i in (range(100) if level=='B2' else CHECKS) if not(level=='B2' and i in existing)]
            alljobs.extend(jobs)
            with ThreadPoolExecutor(max_workers=workers) as pool:
                for ft in as_completed([pool.submit(run_one,j) for j in jobs]):
                    results.append(ft.result());save('stage2_progress.json',dict(completed=len(results),scheduled_so_far=len(alljobs),level=level));save('stage2_field_results.json',results)
            assert all(a['finished'] and a['returncode']==0 for a in results)
            rows=[]
            for start in range(0,len(jobs),24):
                batch=jobs[start:start+24];sp_export.export(['field/'+j['name'] for j in batch],f'stage2_export_{level}_{start:03d}')
                for j in batch:
                    for row in c.parse(P/'field'/j['name'],j):rows.append(dict(boundary=j['boundary'],main_segments=j['main_segments'],ground_segments=j['ground_segments'],**row))
            csvsave('stage2_'+level+'_feko.csv',rows);print('EXPORTED LEVEL',level,flush=True)
        modeljob.result()
    save('stage2_complete.json',dict(epoch=time.time(),new_field_solutions=len(results)+1,warning_cases=sum(bool(r['warnings']) for r in results),model_fitting=False))
    print('STAGE2 COMPLETE',flush=True)
if __name__=='__main__':main()

