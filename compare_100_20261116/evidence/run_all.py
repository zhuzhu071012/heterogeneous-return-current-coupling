"""Server-only 100-point direct FEKO and cascaded DG/GI calculation."""
import os
for key in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS'):
    os.environ[key]='1'
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor,as_completed
import csv,json,time,platform,sys,hashlib,zipfile,re
import numpy as np
from scipy import linalg
import psutil

ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'dependencies'))
import feko_base as fb
import dg_cascade as dg
import run_validation as rv

FREQUENCIES=np.linspace(1e6,250e6,100)
CONTROL_INDICES=[0,25,50,75,99]

def save(path,value):
    temporary=path.with_suffix(path.suffix+'.tmp')
    temporary.write_text(json.dumps(value,indent=2),encoding='utf-8')
    os.replace(temporary,path)

def save_csv(path,rows):
    temporary=path.with_suffix(path.suffix+'.tmp')
    with temporary.open('w',newline='') as handle:
        writer=csv.DictWriter(handle,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    os.replace(temporary,path)

def gi_solve(frequency,method,kind='AC'):
    cfg=dict(dg.CONFIG)
    q,load=rv.exact_load_basis(cfg,0)
    system=np.zeros((12,12),complex)
    source=np.zeros(12,complex)
    networks=[]
    for section,material in enumerate(kind):
        sigma=3.5e7 if material=='A' else 16500.
        cfg['ground_conductivity_S_m']=sigma
        z,y=rv.matrices(cfg,'gi',0,frequency)
        network=dg.section_admittance(q.T@z@q,q.T@y@q,.1,method)
        ids=np.arange(section*4,section*4+8)
        system[np.ix_(ids,ids)]+=network
        networks.append((ids,network))
    system[:4,:4]+=load
    system[-4:,-4:]+=load
    source[:4]=q.T@rv.sources(cfg,4)
    v,checks=rv.scaled_solve(system,source)
    physical=np.concatenate([q@v[k:k+4] for k in (0,4,8)])
    currents=np.concatenate([network@v[ids] for ids,network in networks])
    drive=physical[1]-physical[0]
    return dict(v=physical,i=currents,observables=dict(NEXT=(physical[3]-physical[2])/drive,
        FEXT=(physical[11]-physical[10])/drive,drive_V=drive),checks=checks)

def run_mtl():
    rows,checks,uniform=[],[],[]
    states=ROOT/'mtl_states';states.mkdir()
    for index,frequency in enumerate(FREQUENCIES):
        for name in ('DG-MTL','GI-MTL'):
            if name=='DG-MTL':
                a=dg.solve(dg.CONFIG,'legacy','AC',float(frequency))
                b=dg.solve(dg.CONFIG,'legacy','AC',float(frequency),'expm')
            else:
                a=gi_solve(float(frequency),'modal')
                b=gi_solve(float(frequency),'expm')
            row=dict(method=name,index=index,f_Hz=float(frequency))
            for key in ('NEXT','FEXT','drive_V'):
                value=a['observables'][key]
                row[key+'_real']=float(value.real);row[key+'_imag']=float(value.imag)
            rows.append(row)
            checks.append(dict(method=name,index=index,f_Hz=float(frequency),
                V_relative=dg.relative(a['v'],b['v']),I_relative=dg.relative(a['i'],b['i']),
                NEXT_absolute_crosscheck=abs(a['observables']['NEXT']-b['observables']['NEXT']),
                FEXT_absolute_crosscheck=abs(a['observables']['FEXT']-b['observables']['FEXT'])))
            np.savez_compressed(states/f'{name}_{index:03d}.npz',v=a['v'],i=a['i'])
        save(ROOT/'mtl_progress.json',dict(completed=index+1,total=100))
        print('MTL',index+1,'of100',flush=True)
        if index in CONTROL_INDICES:
            for kind,sigma in [('AA',3.5e7),('CC',16500.)]:
                split=gi_solve(float(frequency),'modal',kind)
                cfg=dict(dg.CONFIG,ground_conductivity_S_m=sigma)
                z,y=rv.matrices(cfg,'gi',0,float(frequency))
                full,_=rv.solve_parity(z,y,cfg,0)
                uniform.append(dict(kind=kind,index=index,V_relative=dg.relative(
                    np.r_[split['v'][:4],split['v'][-4:]],np.r_[full['V0'],full['VL']])))
    save_csv(ROOT/'mtl_responses.csv',rows)
    save(ROOT/'mtl_checks.json',checks)
    save(ROOT/'gi_uniform_checks.json',uniform)

def parse_loads(job):
    path=ROOT/'field'/(job['name']+'_loads.csv')
    rows=sorted(csv.DictReader(path.open()),key=lambda row:int(re.search(r'(\d+)$',row['label']).group(1)))
    assert len(rows)==4
    assert all(abs(float(row['frequency_Hz'])/job['f_Hz']-1)<1e-12 for row in rows)
    v=[complex(float(row['voltage_real_V']),float(row['voltage_imag_V'])) for row in rows]
    i=[complex(float(row['current_real_A']),float(row['current_imag_A'])) for row in rows]
    assert all(abs(a-100*b)<1e-12 for a,b in zip(v,i))
    drive=1-v[0]
    row=dict(method='FEKO',index=job['index'],level=job['level'],f_Hz=job['f_Hz'])
    for key,value in [('NEXT',-v[2]/drive),('FEXT',-v[3]/drive),('drive_V',drive)]:
        row[key+'_real']=value.real;row[key+'_imag']=value.imag
    return row

def run_field():
    fb.ROOT=ROOT;fb.FIELD=ROOT/'field';fb.FIELD.mkdir()
    jobs=[dict(name=f'AC_M1_i{i:03d}',kind='AC',level='M1',index=i,f_Hz=float(f)) for i,f in enumerate(FREQUENCIES)]
    jobs += [dict(name=f'AC_M0_control_i{i:03d}',kind='AC',level='M0',index=i,f_Hz=float(FREQUENCIES[i])) for i in CONTROL_INDICES]
    results,pending,responses=[],[],[]
    with ThreadPoolExecutor(max_workers=8) as pool:
        for future in as_completed([pool.submit(fb.run_one,job) for job in jobs]):
            result=future.result();results.append(result)
            save(ROOT/'field_status.json',results)
            if result['returncode']==0 and result['finished']:pending.append(result)
            if len(pending)>=10:
                fb.export(pending,f'batch{len(results):03d}')
                responses.extend(parse_loads(job) for job in pending);pending=[]
                save_csv(ROOT/'feko_responses.csv',responses)
    if pending:
        fb.export(pending,'final')
        responses.extend(parse_loads(job) for job in pending)
        save_csv(ROOT/'feko_responses.csv',responses)
    save(ROOT/'field_results.json',results)
    assert len(responses)==105 and all(result['finished'] and result['returncode']==0 for result in results)

def main():
    assert platform.node().upper()=='DESKTOP-730NDTB'
    assert not (ROOT/'launch_state.json').exists()
    save(ROOT/'launch_state.json',dict(epoch=time.time(),status='running'))
    save(ROOT/'environment.json',dict(host=platform.node(),python=sys.version,
        available_GiB=psutil.virtual_memory().available/2**30,cores=psutil.cpu_count(logical=False)))
    np.savetxt(ROOT/'frequencies_Hz.csv',FREQUENCIES,delimiter=',',header='frequency_Hz',comments='')
    run_mtl()
    run_field()
    save(ROOT/'completed.json',dict(mtl_rows=200,field_rows=105,epoch=time.time()))
    files=[path for path in ROOT.rglob('*') if path.is_file() and '__pycache__' not in path.parts
           and path.suffix not in ('.zip',) and path.name not in ('manifest.json','archive_hash.json','run.log','run.stderr.log')]
    manifest={str(path.relative_to(ROOT)):hashlib.sha256(path.read_bytes()).hexdigest() for path in files}
    save(ROOT/'manifest.json',manifest)
    with zipfile.ZipFile(ROOT/'evidence.zip','w',compression=zipfile.ZIP_DEFLATED) as archive:
        for path in files+[ROOT/'manifest.json']:
            archive.write(path,path.relative_to(ROOT).as_posix())
    save(ROOT/'archive_hash.json',dict(sha256=hashlib.sha256((ROOT/'evidence.zip').read_bytes()).hexdigest(),files=len(manifest)))
    print('COMPLETE 100 FEKO + 100 DG + 100 GI; 5 mesh controls',flush=True)

if __name__=='__main__':main()
