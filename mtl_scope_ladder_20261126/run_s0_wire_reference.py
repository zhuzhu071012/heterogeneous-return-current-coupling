"""Only wire axial discretization changes; frozen paper board/ports/material."""
import os,sys,json,time,subprocess,re,hashlib,csv,shutil
for k in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS'):os.environ[k]='1'
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor,as_completed
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P/'dependencies'))
import numpy as np
import psutil
import feko_paper_vendor as v
# Avoid a dependency on the VIE code: this controller is restricted by host only.
def save(n,x):
    p=D/n;t=p.with_suffix(p.suffix+'.tmp');t.write_text(json.dumps(x,indent=2));os.replace(t,p)
def run(j):
    stem=D/'field'/j['name'];txt=v.pre(j['f_Hz'],j['kind'],'M1',mesh,n_segments=j['segments'])
    if j['kind']!='free':
        first=txt.index('LA: 500\nME: 0 : 0');last=txt.index('FP: 0 : 2',first);txt=txt[:first]+'IN   8 1055 "ground_M1.cfm"\n'+txt[last:]
    stem.with_suffix('.pre').write_text(txt,encoding='ascii');cmd=[v.EXE,j['name'],'--execute-prefeko','-np','1','--use-gpu','0'];tic=time.time()
    with Path(str(stem)+'.launch.log').open('w') as h:
        proc=subprocess.Popen(cmd,cwd=D/'field',stdout=h,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW);save('field/'+j['name']+'_launch.json',dict(pid=proc.pid,epoch=tic,command=cmd))
        while proc.poll() is None:
            time.sleep(2);log=Path(str(stem)+'.launch.log').read_text(errors='replace')
            if re.search(r'enter.*password|password.*:',log,re.I):subprocess.run(['taskkill','/PID',str(proc.pid),'/T','/F'],capture_output=True);raise RuntimeError('Owned credentials wait stopped')
    out=stem.with_suffix('.out').read_text(errors='replace') if stem.with_suffix('.out').exists() else ''
    result=dict(**j,seconds=time.time()-tic,returncode=proc.returncode,finished='Finished:' in out,warnings=[s.strip() for s in out.splitlines() if 'WARNING' in s or 'ERROR' in s],pre_sha256=hashlib.sha256(stem.with_suffix('.pre').read_bytes()).hexdigest())
    save('field/'+j['name']+'_result.json',result);print('WIRE REF',json.dumps(result),flush=True);return result
def main():
    import platform
    assert platform.node().upper()=='DESKTOP-730NDTB';assert psutil.virtual_memory().available>64*2**30
    global D,mesh;D=P/'s0_wire_ref';D.mkdir(exist_ok=False);(D/'field').mkdir();v.P=D
    m=np.load(P/'mesh_M1.npz');mesh=(m['xy_m'],m['triangles']);shutil.copyfile(P/'ground_M1.cfm',D/'field/ground_M1.cfm')
    jobs=[dict(name=f'S0_{kind}_n{n}_f{int(f)}',kind=kind,level='M1',segments=n,f_Hz=f) for kind in ('free','tds') for n in (640,900) for f in (1e6,31.08e6)]
    save('started.json',dict(jobs=jobs,workers=4,ground_mesh_sha256=hashlib.sha256((P/'ground_M1.cfm').read_bytes()).hexdigest(),fixed='1.8m, epsr2.5, original floating 100ohm DM and 3-segment bridges; frozen M1 plate'))
    results=[]
    with ThreadPoolExecutor(max_workers=4) as pool:
        for fut in as_completed([pool.submit(run,j) for j in jobs]):results.append(fut.result());save('progress.json',dict(completed=len(results),total=len(jobs)));save('field_results.json',results)
    assert all(r['finished'] and r['returncode']==0 and not r['warnings'] for r in results),results
    v.export(results,'wire_ref');rows=[]
    for j in jobs:
        rr=list(csv.DictReader((D/'field'/(j['name']+'_loads.csv')).open()));rr.sort(key=lambda r:int(re.search(r'\d+$',r['label']).group()));assert len(rr)==4
        voltage=np.array([complex(float(r['voltage_real_V']),float(r['voltage_imag_V'])) for r in rr]);current=np.array([complex(float(r['current_real_A']),float(r['current_imag_A'])) for r in rr]);assert np.max(abs(voltage-100*current))<1e-10
        den=1-voltage[0];row=dict(**j)
        for k,z in dict(NEXT=-voltage[2]/den,FEXT=-voltage[3]/den,Zin_ohm=den/current[0]).items():row[k+'_real']=z.real;row[k+'_imag']=z.imag
        rows.append(row)
    with (D/'responses.csv').open('w',newline='') as h:
        w=csv.DictWriter(h,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    save('complete.json',dict(field_solves=len(jobs),stages_1_to_4_enabled=False));print('WIRE REFERENCE COMPLETE',len(jobs),flush=True)
if __name__=='__main__':main()
