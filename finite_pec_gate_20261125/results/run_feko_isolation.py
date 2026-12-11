"""Matched 1.3mm closed PEC slab reference; frozen wire/port geometry."""
import os
for k in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS'):os.environ[k]='1'
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor,as_completed
import sys,json,time,hashlib,gzip,subprocess,re,csv
import numpy as np
import psutil
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P/'feko_ref'))
import frozen_campaign as c
import sp_export
assert __import__('platform').node().upper()=='DESKTOP-730NDTB'
def save(n,v):
    q=P/n;t=q.with_suffix(q.suffix+'.tmp');t.write_text(json.dumps(v,indent=2),encoding='utf8');os.replace(t,q)
def top_mesh(level):
    nx,ny=(24,12) if level=='M2' else (48,24)
    x=np.round(np.linspace(0,.24,nx+1),12);y=np.round(np.linspace(-.06,.06,ny+1),12)
    pts=np.array([(a,b) for a in x for b in y]);tri=[]
    for i in range(nx):
        for j in range(ny):
            a=i*(ny+1)+j;b=(i+1)*(ny+1)+j;tri.extend([(a,b,b+1),(a,b+1,a+1)])
    return pts,np.array(tri),[]
def slab_triangles(level):
    pts,tri,_=top_mesh(level);top=np.column_stack((pts,np.zeros(len(pts))));bottom=top.copy();bottom[:,2]=-.0013
    result=[top[v] for v in tri]+[bottom[v[::-1]] for v in tri];nx,ny=(24,12) if level=='M2' else (48,24)
    x=np.round(np.linspace(0,.24,nx+1),12);y=np.round(np.linspace(-.06,.06,ny+1),12)
    def quad(a,b,cc,d):result.extend([np.array([a,b,cc]),np.array([a,cc,d])])
    for i in range(nx):
        a,b=x[i:i+2]
        quad((a,y[0],0),(a,y[0],-.0013),(b,y[0],-.0013),(b,y[0],0))
        quad((a,y[-1],0),(b,y[-1],0),(b,y[-1],-.0013),(a,y[-1],-.0013))
    for j in range(ny):
        a,b=y[j:j+2]
        quad((x[0],a,0),(x[0],b,0),(x[0],b,-.0013),(x[0],a,-.0013))
        quad((x[-1],a,0),(x[-1],a,-.0013),(x[-1],b,-.0013),(x[-1],b,0))
    result=np.array(result);edge_counts={}
    for t in result:
        for k in range(3):
            edge=tuple(sorted((tuple(t[k]),tuple(t[(k+1)%3]))));edge_counts[edge]=edge_counts.get(edge,0)+1
    assert all(v==2 for v in edge_counts.values()),'Slab is not watertight'
    volume=float(np.sum(np.einsum('ij,ij->i',result[:,0],np.cross(result[:,1],result[:,2])))/6)
    assert abs(volume/(.24*.12*.0013)-1)<1e-12,volume
    return result,dict(triangles=len(result),closed_edges=len(edge_counts),all_edges_incidence_two=True,oriented_volume_m3=volume)
def input_text(job):
    s=c.input_text(job);s='\n'.join(v for v in s.splitlines() if not v.startswith('SK:'))+'\n'
    tri,meta=slab_triangles(job['level']);lines=['VV:2','ME: 0 : 0','LA: 500']
    for a,b,cc in tri:
        lines.extend([f'DR: - : - : - : 0 : : {a[0]:.17g} : {a[1]:.17g} : {a[2]:.17g} : 0',
            f'  : : : : : : {b[0]:.17g} : {b[1]:.17g} : {b[2]:.17g}',f'  : : : : : : {cc[0]:.17g} : {cc[1]:.17g} : {cc[2]:.17g}'])
    target=P/'field'/(job['name']+'_ground.cfm');target.write_bytes(gzip.compress(('\n'.join(lines)+'\n').encode('ascii'),mtime=0))
    save('field/'+job['name']+'_slab_geometry.json',dict(**meta,plate_top_z_m=0,plate_bottom_z_m=-.0013,source='same original 8 load arms / 4 directly connected ground wires',contact_x_m=[.02,.22],contact_y_m=[-.01,.01]))
    return s
def run_one(job):
    stem=P/'field'/job['name'];assert not Path(str(stem)+'_launch.json').exists()
    pre=stem.with_suffix('.pre');pre.write_text(input_text(job),encoding='ascii');start=time.time()
    command=[c.p.fb.FEKO,job['name'],'--execute-prefeko','-np','1','--use-gpu','0']
    with Path(str(stem)+'.launch.log').open('w') as h:
        proc=subprocess.Popen(command,cwd=P/'field',stdout=h,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW)
        save('field/'+job['name']+'_launch.json',dict(pid=proc.pid,epoch=start,command=command,job=job))
        while proc.poll() is None:
            time.sleep(2);log=Path(str(stem)+'.launch.log').read_text(errors='replace')
            if re.search(r'enter.*password|password.*:|credentials.*:',log,re.I):
                subprocess.run(['taskkill','/PID',str(proc.pid),'/T','/F'],capture_output=True);raise RuntimeError('Owned task requested credentials and was stopped')
        code=proc.returncode
    out=stem.with_suffix('.out').read_text(errors='replace') if stem.with_suffix('.out').exists() else ''
    result=dict(**job,seconds=time.time()-start,returncode=code,finished='Finished:' in out,warnings=[v.strip() for v in out.splitlines() if 'WARNING' in v or 'ERROR' in v],pre_sha256=hashlib.sha256(pre.read_bytes()).hexdigest())
    save('field/'+job['name']+'_result.json',result);print('SLAB FIELD',json.dumps(result),flush=True);return result
def main():
    assert not (P/'slab_isolation_started.json').exists(),'Do not relaunch'
    (P/'field').mkdir(exist_ok=True);c.P=P;c.p.P=P;c.p.fb.ROOT=P;c.p.fb.FIELD=P/'field';c.p.mesh=top_mesh;sp_export.P=P
    assert psutil.virtual_memory().available>16*2**30
    frequencies=(1e6,1e8,1.5e9,2.5e9)
    jobs=[dict(name=f'PEC_isolate_{case}_i{i}',case=case,kind='AA',mode='DM',level=level,index=i,f_Hz=f,main_segments=n,ground_segments=g) for case,level,n,g in [('M2fixedW','M2',96,6),('M3fineW','M3',108,12)] for i,f in enumerate(frequencies)]
    save('slab_isolation_started.json',dict(epoch=time.time(),jobs=jobs,workers=4,geometry='closed PEC slab .24x.12x.0013 m; original wire/loads'))
    results=[]
    with ThreadPoolExecutor(max_workers=4) as pool:
        for future in as_completed([pool.submit(run_one,j) for j in jobs]):
            results.append(future.result());save('slab_isolation_results.json',results)
    assert all(r['finished'] and r['returncode']==0 and not r['warnings'] for r in results),'Reference not clean; preserve all failures'
    sp_export.export(['field/'+j['name'] for j in jobs],'export_slab_isolation');allrows=[]
    for job in jobs:
        for row in c.parse(P/'field'/job['name'],job):row['kind']='PEC_slab';row['variant']=job['case'];allrows.append(row)
    with (P/'slab_isolation_responses.csv').open('w',newline='') as h:
        w=csv.DictWriter(h,fieldnames=list(allrows[0]));w.writeheader();w.writerows(allrows)
    save('slab_isolation_complete.json',dict(epoch=time.time(),field_solves=len(jobs),rows=len(allrows),warning_cases=0))
    print('SLAB REFERENCE COMPLETE',len(allrows),flush=True)
if __name__=='__main__':main()
