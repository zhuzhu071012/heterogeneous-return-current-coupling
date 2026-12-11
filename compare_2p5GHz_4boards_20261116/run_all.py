"""Server-side complete four-board, three-method comparison."""
import os
for key in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS'):
    os.environ[key]='1'
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor,as_completed
from functools import lru_cache
import csv,json,time,platform,sys,hashlib,zipfile
import numpy as np
import psutil

ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'dependencies'))
import feko_base as fb
import dg_cascade as dg
import run_validation as rv

FREQUENCIES=np.linspace(1e6,2.5e9,100)
KINDS=('AA','CC','AC','CA')
CONTROLS=(0,49,99)

def save(path,value):
    temp=path.with_suffix(path.suffix+'.tmp')
    temp.write_text(json.dumps(value,indent=2),encoding='utf-8');os.replace(temp,path)

def save_csv(path,rows):
    temp=path.with_suffix(path.suffix+'.tmp')
    with temp.open('w',newline='') as handle:
        writer=csv.DictWriter(handle,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    os.replace(temp,path)

@lru_cache(maxsize=16)
def gi_section(frequency,material,method):
    sigma=3.5e7 if material=='A' else 16500.
    cfg=dict(dg.CONFIG,ground_conductivity_S_m=sigma)
    q,_=rv.exact_load_basis(cfg,0)
    z,y=rv.matrices(cfg,'gi',0,frequency)
    return dg.section_admittance(q.T@z@q,q.T@y@q,.1,method)

def gi_solve(frequency,kind,method):
    q,load=rv.exact_load_basis(dg.CONFIG,0)
    system=np.zeros((12,12),complex);source=np.zeros(12,complex);networks=[]
    for section,material in enumerate(kind):
        network=gi_section(frequency,material,method)
        ids=np.arange(section*4,section*4+8)
        system[np.ix_(ids,ids)]+=network;networks.append((ids,network))
    system[:4,:4]+=load;system[-4:,-4:]+=load
    source[:4]=q.T@rv.sources(dg.CONFIG,4)
    v,_=rv.scaled_solve(system,source)
    physical=np.concatenate([q@v[k:k+4] for k in (0,4,8)])
    current=np.concatenate([network@v[ids] for ids,network in networks])
    drive=physical[1]-physical[0]
    return dict(v=physical,i=current,observables=dict(NEXT=(physical[3]-physical[2])/drive,
        FEXT=(physical[11]-physical[10])/drive,drive_V=drive))

def response_row(method,index,frequency,kind,observables,level=''):
    row=dict(method=method,kind=kind,index=index,f_Hz=frequency,level=level)
    for name in ('NEXT','FEXT','drive_V'):
        value=observables[name];row[name+'_real']=float(value.real);row[name+'_imag']=float(value.imag)
    return row

def run_mtl():
    states=ROOT/'mtl_states';states.mkdir()
    rows,checks=[],[]
    for index,frequency in enumerate(FREQUENCIES):
        for kind in KINDS:
            for name in ('DG-MTL','GI-MTL'):
                if name=='DG-MTL':
                    a=dg.solve(dg.CONFIG,'legacy',kind,float(frequency))
                    b=dg.solve(dg.CONFIG,'legacy',kind,float(frequency),'expm')
                else:
                    a=gi_solve(float(frequency),kind,'modal')
                    b=gi_solve(float(frequency),kind,'expm')
                rows.append(response_row(name,index,float(frequency),kind,a['observables']))
                checks.append(dict(method=name,kind=kind,index=index,V_relative=dg.relative(a['v'],b['v']),
                    I_relative=dg.relative(a['i'],b['i']),NEXT_cross=abs(a['observables']['NEXT']-b['observables']['NEXT']),
                    FEXT_cross=abs(a['observables']['FEXT']-b['observables']['FEXT'])))
                np.savez_compressed(states/f'{name}_{kind}_{index:03d}.npz',v=a['v'],i=a['i'])
        save(ROOT/'mtl_progress.json',dict(completed_frequency_count=index+1,total=100))
        print('MTL',index+1,'of100 allfour',flush=True)
    save_csv(ROOT/'mtl_responses.csv',rows);save(ROOT/'mtl_checks.json',checks)

def parse(job):
    import re
    rows=sorted(csv.DictReader((ROOT/'field'/(job['name']+'_loads.csv')).open()),
                key=lambda row:int(re.search(r'(\d+)$',row['label']).group(1)))
    assert len(rows)==4 and all(abs(float(row['frequency_Hz'])/job['f_Hz']-1)<1e-12 for row in rows)
    v=[complex(float(row['voltage_real_V']),float(row['voltage_imag_V'])) for row in rows]
    i=[complex(float(row['current_real_A']),float(row['current_imag_A'])) for row in rows]
    assert all(abs(a-100*b)<1e-12 for a,b in zip(v,i))
    drive=1-v[0]
    return response_row('FEKO',job['index'],job['f_Hz'],job['kind'],
        dict(NEXT=-v[2]/drive,FEXT=-v[3]/drive,drive_V=drive),job['level'])

def make_job(kind,level,index):
    return dict(name=f'{kind}_{level}_i{index:03d}',kind=kind,level=level,index=index,f_Hz=float(FREQUENCIES[index]))

def run_group(jobs,tag):
    results,pending=[],[]
    with ThreadPoolExecutor(max_workers=24) as pool:
        for future in as_completed([pool.submit(fb.run_one,job) for job in jobs]):
            result=future.result();results.append(result)
            save(ROOT/(tag+'_status.json'),results)
            if result['returncode']==0 and result['finished']:pending.append(result)
            if len(pending)>=16:
                fb.export(pending,f'{tag}_{len(results):03d}')
                RESPONSES.extend(parse(job) for job in pending);pending=[]
                save_csv(ROOT/'feko_responses.csv',RESPONSES)
    if pending:
        fb.export(pending,tag+'_final');RESPONSES.extend(parse(job) for job in pending)
        save_csv(ROOT/'feko_responses.csv',RESPONSES)
    save(ROOT/(tag+'_results.json'),results)
    assert all(result['returncode']==0 and result['finished'] for result in results)

def mesh_checks():
    lookup={(row['kind'],row['level'],row['index']):row for row in RESPONSES}
    checks=[]
    for kind in KINDS:
        for index in CONTROLS:
            for channel in ('NEXT','FEXT'):
                a,b=lookup[kind,'M0',index],lookup[kind,'M1',index]
                x=complex(a[channel+'_real'],a[channel+'_imag']);y=complex(b[channel+'_real'],b[channel+'_imag'])
                magnitude=float(20*np.log10(abs(x/y)));difference=abs(x-y)
                checks.append(dict(kind=kind,index=index,f_Hz=float(FREQUENCIES[index]),channel=channel,
                    magnitude_change_dB=magnitude,phase_change_deg=float(np.angle(x/y,deg=True)),
                    complex_change=difference,pass_local_gate=bool(abs(magnitude)<=.2 and difference<=max(2e-7,.02*abs(y)))))
    save(ROOT/'mesh_checks.json',checks)
    return checks

def run_field():
    fb.ROOT=ROOT;fb.FIELD=ROOT/'field';fb.FIELD.mkdir()
    pilot=[make_job(kind,level,index) for kind in KINDS for level in ('M0','M1') for index in CONTROLS]
    run_group(pilot,'pilot')
    checks=mesh_checks()
    print('PILOT GATES',sum(row['pass_local_gate'] for row in checks),'of',len(checks),flush=True)
    save(ROOT/'pilot_review_required.json',dict(failed=[row for row in checks if not row['pass_local_gate']]))
    if not all(row['pass_local_gate'] for row in checks):
        print('PILOT REVIEW REQUIRED before full sweep',flush=True);return False
    jobs=[make_job(kind,'M1',index) for kind in KINDS for index in range(100) if index not in CONTROLS]
    run_group(jobs,'sweep');return True

def archive():
    files=[path for path in ROOT.rglob('*') if path.is_file() and '__pycache__' not in path.parts
        and path.name not in ('evidence.zip','manifest.json','archive_hash.json','run.log','run.stderr.log')]
    save(ROOT/'manifest.json',{str(path.relative_to(ROOT)):hashlib.sha256(path.read_bytes()).hexdigest() for path in files})
    with zipfile.ZipFile(ROOT/'evidence.zip','w',compression=zipfile.ZIP_DEFLATED) as bundle:
        for path in files+[ROOT/'manifest.json']:bundle.write(path,path.relative_to(ROOT).as_posix())
    save(ROOT/'archive_hash.json',dict(files=len(files),sha256=hashlib.sha256((ROOT/'evidence.zip').read_bytes()).hexdigest()))

RESPONSES=[]
def main():
    assert platform.node().upper()=='DESKTOP-730NDTB'
    assert not (ROOT/'launch_state.json').exists()
    save(ROOT/'launch_state.json',dict(status='running',epoch=time.time()))
    save(ROOT/'environment.json',dict(host=platform.node(),python=sys.version,cores=psutil.cpu_count(logical=False),
        free_GiB=psutil.virtual_memory().available/2**30))
    np.savetxt(ROOT/'frequencies_Hz.csv',FREQUENCIES,delimiter=',',header='frequency_Hz',comments='')
    with ThreadPoolExecutor(max_workers=2) as pool:
        mtl=pool.submit(run_mtl);field=pool.submit(run_field)
        complete=field.result();mtl.result()
    if complete:
        assert len(RESPONSES)==412
        save(ROOT/'completed.json',dict(main_field_cases=400,mesh_controls=12,mtl_rows=800,epoch=time.time()))
        archive();print('COMPLETE ALL FOUR BOARDS',flush=True)

if __name__=='__main__':main()
