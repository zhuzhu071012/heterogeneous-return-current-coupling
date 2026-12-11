"""Server-only width intervention with unchanged wires, loads and end geometry."""
import os
for k in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS'):os.environ[k]='1'
from pathlib import Path
from functools import lru_cache
from concurrent.futures import ThreadPoolExecutor,as_completed
import platform,csv,json,re,time,hashlib,shutil,zipfile
import numpy as np
import psutil
assert platform.node().upper()=='DESKTOP-730NDTB'
import frozen_campaign as c
import mtl as m
from sp_export import export
P=Path(__file__).resolve().parent;OLD=P.parent/'heterogeneous_center_grounded_full_20261123'
p=c.p;FREQ=np.linspace(1e6,2.5e9,100)
def save(name,x):c.save(name,x)
def csvsave(name,rows):
    with (P/name).open('w',newline='') as h:
        w=csv.DictWriter(h,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
@lru_cache(maxsize=8)
def grid(level):
    match=re.fullmatch(r'W(060|120|240)_(base|outerfine|corefine)',level);assert match,level
    width=int(match[1]);variant=match[2];nx=120 if variant=='corefine' else 60
    xx=np.round(np.linspace(0,.24,nx+1),12)
    if width<=120:yy=np.round(np.linspace(-width/2000,width/2000,width//2+1),12)
    else:
        step=.002 if variant=='outerfine' else .004
        outer=np.arange(.06+step,.12000000001,step)
        yy=np.round(np.r_[-outer[::-1],np.linspace(-.06,.06,61),outer],12)
    pts=np.array([(x,y) for x in xx for y in yy]);tri=[];ny=len(yy)
    for i in range(nx):
        for j in range(ny-1):
            a=i*ny+j;b=(i+1)*ny+j;tri.extend([(a,b,b+1),(a,b+1,a+1)])
    tri=np.array(tri);contacts=[]
    for x in (.02,.22):
        for y in (-.01,.01):
            ids=np.flatnonzero(np.linalg.norm(pts-[x,y],axis=1)<1e-13);assert len(ids)==1
            contacts.append(dict(x=x,y=y,vertex=int(ids[0]),incident=int(np.sum(np.any(tri==ids[0],axis=1)))))
    assert all(r['incident']==6 for r in contacts)
    assert all(abs(pts[:,1].min()+width/2000)<1e-12 for _ in (0,))
    return pts,tri,contacts
def makejob(width,index,variant='base'):
    return dict(name=f'W{width:03d}_{variant}_i{index:03d}',kind='AA',level=f'W{width:03d}_{variant}',mode='DM',width_mm=width,index=index,f_Hz=float(FREQ[index]))
def normalize_pre(s):return re.sub(r'IN\s+8 1055\s+"[^"]+"','IN GROUND',s)
def baseline_and_geometry_audit():
    (P/'baseline/field').mkdir(parents=True)
    source=OLD/'field/AA_M2_i026.pre';old=source.read_text(encoding='ascii')
    proof=makejob(120,26);s=c.input_text(proof)
    newcfm=p.fb.FIELD/(proof['name']+'_ground.cfm');oldcfm=OLD/'field/AA_M2_i026_ground.cfm'
    assert normalize_pre(s)==normalize_pre(old),'120mm full PRE physical inputs changed'
    assert newcfm.read_bytes()==oldcfm.read_bytes(),'120mm plate mesh differs'
    wire=old.split('IN   8 1055')[0];tests=[]
    for width,var in [(60,'base'),(240,'base'),(240,'outerfine'),(60,'corefine')]:
        job=makejob(width,26,var);ss=c.input_text(job)
        assert ss.split('IN   8 1055')[0]==wire,'Wires or terminations changed'
        assert normalize_pre(ss)==normalize_pre(old),'Source/material/solver settings changed'
        pts,tri,_=grid(job['level'])
        tests.append(dict(width_mm=width,variant=var,triangles=len(tri),x_min=float(pts[:,0].min()),x_max=float(pts[:,0].max()),y_min=float(pts[:,1].min()),y_max=float(pts[:,1].max()),wire_and_load_cards_identical=True))
    provenance={}
    for i in range(100):
        for suffix in ('.pre','_ground.cfm','.out','_sp.csv','_result.json'):
            src=OLD/'field'/f'AA_M2_i{i:03d}{suffix}';dest=P/'baseline/field'/src.name
            shutil.copy2(src,dest);provenance[str(dest.relative_to(P))]=dict(source=str(src),sha256=hashlib.sha256(src.read_bytes()).hexdigest())
    for name in ('mtl_responses.csv','endpoint_network.json','feko_responses.csv'):
        src=OLD/name;dest=P/'baseline'/name;shutil.copy2(src,dest)
        provenance[str(dest.relative_to(P))]=dict(source=str(src),sha256=hashlib.sha256(src.read_bytes()).hexdigest())
    save('baseline_provenance.json',provenance)
    save('geometry_audit.json',dict(baseline_PRE_identical_after_filename_normalization=True,baseline_CFM_byte_identical=True,new_geometries=tests,original_PRE_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),original_CFM_sha256=hashlib.sha256(oldcfm.read_bytes()).hexdigest()))
    print('GEOMETRY AUDIT PASSED',flush=True)
def run_mtl():
    old=list(csv.DictReader((P/'baseline/mtl_responses.csv').open()))
    baseline=[r for r in old if r['kind']=='AA' and r['variant']=='geometry_L']
    assert len(baseline)==400
    L=np.array(json.loads((P/'baseline/endpoint_network.json').read_text())['L_H'])
    checks=[];rows=[]
    for r in baseline:rows.append(dict(width_mm=120,ground_count=92 if r['method']=='DG-MTL' else 0,**r))
    lookup={(r['method'],r['mode'],int(r['index'])):r for r in baseline}
    m.dg.NG=92;m.section.cache_clear()
    for i in (0,26,99):
        K,D=m.network(float(FREQ[i]),'DG-MTL','AA')
        for mode in ('DM','CM'):
            a,v=m.solve(K,D,FREQ[i],L,mode);r=lookup[('DG-MTL',mode,i)]
            vv=np.array([complex(float(r[f'port{k+1}_real']),float(r[f'port{k+1}_imag'])) for k in range(8)])
            checks.append(dict(test='baseline_DG_replay',index=i,mode=mode,port_relative=float(np.linalg.norm(v-vv)/np.linalg.norm(vv))))
    assert max(r['port_relative'] for r in checks)<1e-9
    for width,ng in ((60,46),(240,184)):
        m.dg.NG=ng;m.section.cache_clear()
        for i,f in enumerate(FREQ):
            K,D=m.network(float(f),'DG-MTL','AA')
            for mode in ('DM','CM'):
                a,v=m.solve(K,D,f,L,mode)
                rows.append(dict(width_mm=width,ground_count=ng,method='DG-MTL',kind='AA',mode=mode,index=i,f_Hz=f,variant='geometry_L',**a))
                if i in (26,99):
                    KK,DD=m.network(float(f),'DG-MTL','AA','expm');aa,vv=m.solve(KK,DD,f,L,mode)
                    checks.append(dict(test='modal_vs_expm',width_mm=width,index=i,mode=mode,port_relative=float(np.linalg.norm(v-vv)/np.linalg.norm(vv))))
            if i%10==0:print('MTL WIDTH',width,'POINT',i,flush=True)
        for r in baseline:
            if r['method']=='GI-MTL':rows.append(dict(width_mm=width,ground_count=0,**r))
    # Preserve one schema despite string-valued copied CSV records.
    keys=list(rows[0]);assert all(set(r)==set(keys) for r in rows)
    csvsave('mtl_width_responses.csv',rows);save('mtl_checks.json',dict(rows=len(rows),checks=checks,max_implementation_relative=max(r['port_relative'] for r in checks),ground_widths_mm={60:59.8,120:119.6,240:239.2},GI_width_dependent=False,endpoint_L_identical_all_widths=True))
    print('MTL WIDTH COMPLETE',flush=True)
def run_feko():
    jobs=[makejob(240,i,'outerfine') for i in (26,30,99)]+[makejob(60,i,'corefine') for i in (26,99)]+[makejob(width,i) for i in range(100) for width in (60,240)]
    results=[]
    with ThreadPoolExecutor(max_workers=64) as pool:
        futures=[pool.submit(p.fb.run_one,j) for j in jobs]
        for ff in as_completed(futures):
            results.append(ff.result());save('field_results.json',results)
            save('progress.json',dict(completed=len(results),total=len(jobs),failed=sum(r['returncode']!=0 or not r['finished'] for r in results),epoch=time.time()))
    assert all(r['finished'] and r['returncode']==0 for r in results)
    rows=[]
    for start in range(0,len(jobs),40):
        jj=jobs[start:start+40];export(['field/'+j['name'] for j in jj],f'width_export_{start:03d}')
        for j in jj:
            for row in c.parse(p.fb.FIELD/j['name'],j):rows.append(dict(width_mm=j['width_mm'],**row))
        print('WIDTH EXPORTED',start+len(jj),flush=True)
    for r in csv.DictReader((P/'baseline/feko_responses.csv').open()):
        if r['kind']=='AA' and r['variant']=='M2':rows.append(dict(width_mm=120,**r))
    csvsave('feko_width_responses.csv',rows)
    save('feko_complete.json',dict(new_direct_field_solutions=len(jobs),reused_baseline_field_solutions=100,rows=len(rows),warning_cases=sum(bool(r['warnings']) for r in results)))
def main():
    assert not (P/'started.json').exists(),'Do not relaunch'
    assert psutil.virtual_memory().available>380*2**30 and shutil.disk_usage(P).free>12*2**30
    save('started.json',dict(host=platform.node(),epoch=time.time(),available_GiB=psutil.virtual_memory().available/2**30,free_disk_GiB=shutil.disk_usage(P).free/2**30,workers=64))
    p.P=P;p.fb.ROOT=P;p.fb.FIELD=P/'field';p.fb.FIELD.mkdir();p.mesh=grid;p.fb.input_text=c.input_text
    baseline_and_geometry_audit()
    with ThreadPoolExecutor(max_workers=2) as pool:
        a=pool.submit(run_mtl);b=pool.submit(run_feko);a.result();b.result()
    save('complete.json',dict(epoch=time.time(),all_work_finished=True))
    files=[x for x in P.rglob('*') if x.is_file() and x.suffix in ('.py','.md','.json','.csv','.pre','.cfm','.out','.log','.err','.lua') and '__pycache__' not in str(x)]
    save('manifest.json',{str(x.relative_to(P)):hashlib.sha256(x.read_bytes()).hexdigest() for x in files})
    with zipfile.ZipFile(P/'results.zip','w',zipfile.ZIP_DEFLATED) as z:
        for x in files+[P/'manifest.json']:z.write(x,x.relative_to(P))
    print('WIDTH CAMPAIGN COMPLETE',flush=True)
if __name__=='__main__':main()
