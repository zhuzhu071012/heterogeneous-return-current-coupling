"""Bounded Fig.6 curve run, only after successful thin-sheet pilot and local mesh gate."""
import os
for key in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS'):os.environ[key]='1'
from pathlib import Path
import json,csv,re,shutil,time,concurrent.futures,math,psutil
import campaign_single as c
assert os.environ.get('COMPUTERNAME')=='DESKTOP-730NDTB'
ROOT=Path(__file__).parent; PILOT=ROOT/'attempt3';c.P=ROOT/'curve'

def loads(stem):
    rows=list(csv.DictReader(Path(str(stem)+'_loads.csv').open()))
    assert len(rows)==4
    # POSTFEKO exports the four concentrated segment loads in label order.
    v=[complex(float(r['voltage_real_V']),float(r['voltage_imag_V'])) for r in rows]
    i=[complex(float(r['current_real_A']),float(r['current_imag_A'])) for r in rows]
    assert all(abs(a-100*b)<1e-10 for a,b in zip(v,i))
    return -v[2]/(1-v[0])

def prepare():
    done=json.loads((PILOT/'pilot_done.json').read_text());assert done['success']==11
    checks=[]
    for f in (1000000,31080000,125000000):
        a=loads(PILOT/'field'/f'pilot_tds_M0_{f}');b=loads(PILOT/'field'/f'pilot_tds_M1_{f}')
        d=abs(20*math.log10(abs(a/b)));z=abs(a-b);limit=max(2e-7,.02*abs(b))
        checks.append(dict(f_Hz=f,difference_dB=d,complex_difference=z,complex_limit=limit,passed=d<=.2 and z<=limit))
    assert all(r['passed'] for r in checks),checks
    res=dict(free_GiB=psutil.virtual_memory().available/2**30,physical_cores=psutil.cpu_count(logical=False),
      processes=[p.info for p in psutil.process_iter(['pid','name','cmdline']) if any(s in (p.info['name'] or '').lower() for s in ('feko','ansys','hfss'))])
    assert res['free_GiB']>50
    c.P.mkdir(exist_ok=False);out=c.P/'field';out.mkdir()
    c.write(c.P/'pilot_gate.json',checks);c.write(c.P/'resource_before.json',res)
    for p in (ROOT/'curve_protocol.md',ROOT/'sweep.py',ROOT/'campaign_single.py',ROOT/'digitized_feko.csv'):
        shutil.copyfile(p,c.P/p.name)
    # Exact image sample frequencies in the identifiable low band; independently
    # prescribed high-band samples, including vicinity of transmission-line nulls.
    refs=list(csv.DictReader((ROOT/'digitized_feko.csv').open()))
    fs=sorted(set([float(r['f_Hz']) for r in refs]+[.1e6,1e6,31.08e6]+[f*1e6 for f in (42,50,52,54,60,80,100,104,108,125,150,156,160,180,200,208,212,225,250)]))
    c.write(c.P/'frequencies.json',fs)
    for mesh in ('M0','M1'):
        shutil.copyfile(PILOT/'field'/f'ground_{mesh}.cfm',out/f'ground_{mesh}.cfm')
    jobs=[];reused=[]
    for kind in ('free','tds'):
        template=(PILOT/'field'/f'pilot_{kind}_M0_1000000.pre').read_text()
        for index,f in enumerate(fs):
            if f in (1e6,31.08e6,125e6):
                name=f'pilot_{kind}_M0_{int(f)}'
                reused.append(dict(name=name,kind=kind,level='M0',f_Hz=f,path=f'../attempt3/field/{name}'))
                continue
            name=f'curve_{kind}_M0_{index:03d}';s=re.sub(r'^FR:.*$',f'FR: 1 : 0 : : : : {f:.17g}',template,flags=re.M)
            p=out/(name+'.pre');p.write_text(s,encoding='ascii')
            jobs.append(dict(name=name,kind=kind,level='M0',f_Hz=f,pre_sha256=c.sha(p)))
    # Guard points beyond the pilot band, using the already defined finer mesh.
    template=(PILOT/'field'/'pilot_tds_M1_1000000.pre').read_text()
    for f in (1e5,250e6):
        name=f'check_tds_M1_{int(f)}';s=re.sub(r'^FR:.*$',f'FR: 1 : 0 : : : : {f:.17g}',template,flags=re.M)
        p=out/(name+'.pre');p.write_text(s,encoding='ascii');jobs.append(dict(name=name,kind='tds',level='M1',f_Hz=f,pre_sha256=c.sha(p)))
    c.write(c.P/'jobs.json',jobs);c.write(c.P/'reused.json',reused)
    print('PREPARED',len(fs),'frequencies',len(jobs),'new cases',flush=True)

def run():
    jobs=json.loads((c.P/'jobs.json').read_text());assert not (c.P/'status.json').exists()
    rows=[];start=time.time()
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
        for future in concurrent.futures.as_completed([pool.submit(c.run_one,j) for j in jobs]):
            row=future.result();rows.append(row);c.write(c.P/'status.json',rows);print(json.dumps(row),flush=True)
    c.export(rows,'curve')
    c.write(c.P/'done.json',dict(cases=len(rows),successful=sum(r['finished'] and r['returncode']==0 for r in rows),seconds=time.time()-start))
    print('CURVE COMPLETE',flush=True)

if __name__=='__main__':
    prepare();run()
