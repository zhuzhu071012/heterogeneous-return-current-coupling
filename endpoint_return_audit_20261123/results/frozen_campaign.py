"""400 direct frequency/board solutions, two RHS each; no interpolation."""
import os
for k in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS'):os.environ[k]='1'
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor,as_completed
import platform,csv,json,re,time,subprocess,hashlib,zipfile,shutil
import numpy as np
import psutil
assert platform.node().upper()=='DESKTOP-730NDTB'
import topology as p
from sp_export import export
P=Path(__file__).resolve().parent
def save(name,v):
    path=P/name;t=path.with_suffix(path.suffix+'.tmp');t.write_text(json.dumps(v,indent=2),encoding='utf8');os.replace(t,path)
def parse(stem,job):
    S=np.zeros((8,2),complex);seen=set()
    for r in csv.DictReader(Path(str(stem)+'_sp.csv').open()):
        a,b=map(int,re.findall(r'\d+',r['parameter']));assert 1<=a<=8 and b in (1,2)
        S[a-1,b-1]=complex(float(r['real']),float(r['imag']));seen.add((a,b));assert abs(float(r['frequency_Hz'])/job['f_Hz']-1)<1e-10
    assert len(seen)==16
    rows=[]
    for mode in ('DM','CM'):
        e=np.zeros(8);e[:2]=[-.5,.5] if mode=='DM' else [.5,.5]
        v=(e+S@e[:2])/2;i=(e-v)/50
        vd=v[1]-v[0];vc=(v[0]+v[1])/2;den=vd if mode=='DM' else vc
        vals=dict(drive_d=vd,drive_c=vc,Zin=den/((i[1]-i[0])/2 if mode=='DM' else sum(i[:2])),Iground_near_loadsum=sum(i[:2]),Iground_far_loadsum=sum(i[2:4]))
        for name,k in [('NEXT',4),('FEXT',6),('through',2)]:
            vals[name+'_d']=(v[k+1]-v[k])/den;vals[name+'_c']=(v[k+1]+v[k])/(2*den)
        vals.update({f'port{k+1}':z for k,z in enumerate(v)})
        row=dict(method='FEKO',kind=job['kind'],mode=mode,index=job['index'],f_Hz=job['f_Hz'],variant=job['level'])
        for k,z in vals.items():row[k+'_real']=float(z.real);row[k+'_imag']=float(z.imag)
        rows.append(row)
    return rows
def check_probe():
    rows=parse(P/'probe_np1/field/AA_SP_probe',dict(kind='AA',index=0,f_Hz=1e6,level='M2'));checks=[]
    for row in rows:
        path=Path('F:/CodexResearch/heterogeneous_center_grounded_20261123/regular_mesh/field')/f'AA_{row["mode"]}_M2_1MHz_loads.csv'
        rr=sorted(csv.DictReader(path.open()),key=lambda r:int(re.search(r'\d+$',r['label']).group()))
        il=np.array([complex(float(r['current_real_A']),float(r['current_imag_A'])) for r in rr]);e=np.zeros(8);e[:2]=[-.5,.5] if row['mode']=='DM' else [.5,.5];v=e-50*il
        vv=np.array([complex(row[f'port{k+1}_real'],row[f'port{k+1}_imag']) for k in range(8)])
        checks.append(dict(mode=row['mode'],max_absolute_port_V=float(max(abs(vv-v))),relative_port_L2=float(np.linalg.norm(vv-v)/np.linalg.norm(v))))
    save('basis_validation.json',checks);assert max(r['max_absolute_port_V'] for r in checks)<1e-9
def grid(level):
    nx=120 if level=='M3' else 60;ny=60
    pts=np.array([(x,y) for x in np.round(np.linspace(0,.24,nx+1),12) for y in np.round(np.linspace(-.06,.06,ny+1),12)])
    tri=[]
    for i in range(nx):
        for j in range(ny):
            a=i*(ny+1)+j;b=(i+1)*(ny+1)+j;tri.extend([(a,b,b+1),(a,b+1,a+1)])
    tri=np.array(tri);contacts=[]
    for x in (.02,.22):
        for y in (-.01,.01):
            ids=np.flatnonzero(np.linalg.norm(pts-[x,y],axis=1)<1e-13);assert len(ids)==1
            contacts.append(dict(x=x,y=y,vertex=int(ids[0]),incident=int(np.sum(np.any(tri==ids[0],axis=1)))))
    assert all(r['incident']==6 for r in contacts)
    return pts,tri,contacts
def input_text(job):
    s=p.input_text(job)
    s='\n'.join(x for x in s.splitlines() if not x.startswith(('A1:','LZ:','FR:','DA:','OS:','EN')))+'\n'
    for lab in range(1,9):s+=f'A1: {0 if lab==1 else 1} : {lab} : 0 : : : {1 if lab<=2 else 0} : 0 : : : : 50\n'
    return s+f'FR: 1 : 0 : : : : {job["f_Hz"]:.17g}\nSP: : : : : : 50\nDA: : : : : 0\nEN\n'
def main():
    assert not (P/'campaign_started.json').exists(),'Do not relaunch'
    check_probe();assert psutil.virtual_memory().available>220*2**30
    assert shutil.disk_usage(P).free>20*2**30
    p.P=P;p.fb.ROOT=P;p.fb.FIELD=P/'field';p.fb.FIELD.mkdir();p.mesh=grid;p.fb.input_text=input_text
    save('campaign_started.json',dict(epoch=time.time(),workers=64,physical_cores=psutil.cpu_count(logical=False),available_GiB=psutil.virtual_memory().available/2**30,free_disk_GiB=shutil.disk_usage(P).free/2**30))
    f=np.linspace(1e6,2.5e9,100)
    jobs=[dict(name=f'{kind}_{level}_i{i:03d}',kind=kind,level=level,mode='DM',index=i,f_Hz=float(f[i])) for level,ks,ii in [('M3',('AA','AC'),(49,99)),('M2',('AA','CC','AC','CA'),range(100))] for i in ii for kind in ks]
    results=[]
    with ThreadPoolExecutor(max_workers=64) as pool:
        futures=[pool.submit(p.fb.run_one,j) for j in jobs]
        for ff in as_completed(futures):
            results.append(ff.result());save('progress.json',dict(completed=len(results),total=len(jobs),failed=sum(not r['finished'] or r['returncode']!=0 for r in results),epoch=time.time()));save('field_results.json',results)
    assert all(r['finished'] and r['returncode']==0 for r in results)
    allrows=[]
    for batch in range(0,len(jobs),40):
        jj=jobs[batch:batch+40];export(['field/'+j['name'] for j in jj],f'export_{batch:03d}')
        for j in jj:allrows.extend(parse(p.fb.FIELD/j['name'],j))
        print('EXPORTED',min(batch+40,len(jobs)),flush=True)
    with (P/'feko_responses.csv').open('w',newline='') as h:
        w=csv.DictWriter(h,fieldnames=list(allrows[0]));w.writeheader();w.writerows(allrows)
    save('complete.json',dict(field_solutions=len(results),basis_RHS=len(results)*2,feko_rows=len(allrows),warning_cases=sum(bool(r['warnings']) for r in results),epoch=time.time()))
    files=[x for x in P.rglob('*') if x.is_file() and x.suffix in ('.py','.json','.csv','.pre','.cfm','.out','.log','.err','.lua') and 'dependencies/__pycache__' not in str(x).replace('\\','/')]
    save('manifest.json',{str(x.relative_to(P)):hashlib.sha256(x.read_bytes()).hexdigest() for x in files})
    with zipfile.ZipFile(P/'results.zip','w',zipfile.ZIP_DEFLATED) as z:
        for x in files+[P/'manifest.json']:z.write(x,x.relative_to(P))
    print('CAMPAIGN COMPLETE',flush=True)
if __name__=='__main__':main()
