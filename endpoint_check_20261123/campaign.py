"""Server-only endpoint sensitivity campaign; no fitted model parameters."""
import os
for k in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS'): os.environ[k]='1'
from pathlib import Path
import sys,json,csv,time,platform,hashlib,zipfile
from concurrent.futures import ThreadPoolExecutor,as_completed
import numpy as np
import psutil
from scipy import linalg
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P/'dependencies'))
import feko_base as fb
import dg_cascade as dg
import run_validation as rv
from bridge_reference import bridge_matrix
fb.ROOT=P;fb.FIELD=P/'field'
VARIANTS={'B3r55':(3,55e-6),'B9r55':(9,55e-6),'B3r110':(3,110e-6),'B3r220':(3,220e-6)}
ORIGINAL=fb.input_text

def save(name,x): fb.save(P/name,x)
def csvsave(name,rows):
    with (P/name).open('w',newline='') as h:
        w=csv.DictWriter(h,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

def input_text(job):
    base=ORIGINAL(job)
    count=job.get('main_segments',64);nb,radius=VARIANTS[job['variant']]
    lines=['** Endpoint controls: frozen plate and main conductor geometry']
    ys=[-.0111,-.0089,.0089,.0111]
    for c,y in enumerate(ys):
        for i in range(count+1):lines.append(f'DP: C{c}P{i} : : : : : {.02+.2*i/count:.17g} : {y:.17g} : .004')
        lines.extend(['IP: : : : : : .00055 : 1 : 1',f'LA: {100+c}'])
        lines.extend(f'BL: C{c}P{i} : C{c}P{i+1}' for i in range(count))
    lines.append(f'IP: : : : : : {radius:.17g} : 1 : 1')
    for pair in range(2):
        for side,idx in enumerate((0,count)):
            label=1+2*pair+side;points=[f'C{2*pair}P{idx}']
            for k in range(1,nb):
                name=f'B{label}P{k}';points.append(name)
                lines.append(f'DP: {name} : : : : : {.02+.2*side:.17g} : {ys[2*pair]+.0022*k/nb:.17g} : .004')
            points.append(f'C{2*pair+1}P{idx}')
            for k in range(nb):lines.extend([f'LA: {label if k==nb//2 else 900+label}',f'BL: {points[k]} : {points[k+1]}'])
    return '\n'.join(lines)+'\n'+base[base.index('IN   8 1055'):]
fb.input_text=input_text
ROWS=[]

def job(v,mhz,seg=64):
    return dict(name=f'{v}_N{seg}_{int(round(mhz*1e6))}',variant=v,f_Hz=float(mhz*1e6),kind='AA',level='M1',main_segments=seg)
def parse(j):
    a=sorted(csv.DictReader((fb.FIELD/(j['name']+'_loads.csv')).open()),key=lambda x:x['label'])
    v=np.array([complex(float(x['voltage_real_V']),float(x['voltage_imag_V'])) for x in a])
    i=np.array([complex(float(x['current_real_A']),float(x['current_imag_A'])) for x in a])
    assert len(v)==4 and np.max(abs(v-100*i))<1e-10
    drive=1-v[0];r=dict(name=j['name'],variant=j['variant'],main_segments=j['main_segments'],f_Hz=j['f_Hz'])
    vals={'NEXT':-v[2]/drive,'FEXT':-v[3]/drive,'through':-v[1]/drive,'drive':drive,'Zin':drive/i[0],
          'S11':2*drive-1,'S21':-2*v[1]}
    vals.update({f'V{k+1}':z for k,z in enumerate(v)})
    for k,z in vals.items():r[k+'_real']=float(z.real);r[k+'_imag']=float(z.imag)
    return r
def group(jobs,tag):
    done=[]
    with ThreadPoolExecutor(max_workers=20) as pool:
        for future in as_completed([pool.submit(fb.run_one,j) for j in jobs]):
            x=future.result();done.append(x);save(tag+'_progress.json',done)
    assert all(x['returncode']==0 and x['finished'] for x in done),tag
    fb.export(done,tag)
    ROWS.extend(parse(j) for j in done);csvsave('feko_responses.csv',ROWS);save(tag+'_results.json',done)

def mtl_network(f,method):
    ng=dg.NG if method=='DG-MTL' else 0;n=4+ng
    cfg=dict(dg.CONFIG,ground_conductivity_S_m=3.5e7)
    q,load=rv.exact_load_basis(cfg,ng)
    z,y=rv.matrices(cfg,'dg' if ng else 'gi',ng,f)
    net=dg.section_admittance(q.T@z@q,q.T@y@q,.2,'modal')
    system=net.copy()
    if ng:
        for st in (0,n):
            ids=st+np.arange(5,n);system[ids,ids]+=1/cfg['ground_star_arm_ohm']
    B=np.zeros((2*n,4))
    for col,st,pair in [(0,0,0),(1,n,0),(2,0,2),(3,n,2)]:
        b=np.zeros(n);b[pair:pair+2]=[-1,1];B[st:st+n,col]=q.T@b
    return system,B,cfg

def solve_bridge(system,B,f,L):
    n=len(system);Zb=100*np.eye(4)+1j*2*np.pi*f*L
    # outward bridge current j, Vline=e+Zb*j, K*V+B*j=0.
    a=np.block([[system,B],[B.T,-Zb]])
    rhs=np.r_[np.zeros(n),1.,0.,0.,0.]
    x,diag=rv.scaled_solve(a,rhs);j=x[-4:]
    p=np.array([1.,0.,0.,0.])+100*j
    drive=p[0]
    vals=dict(NEXT=p[2]/drive,FEXT=p[3]/drive,through=p[1]/drive,drive=drive,Zin=drive/(-j[0]),S11=2*drive-1,S21=2*p[1])
    vals.update({f'V{k+1}':v for k,v in enumerate([1-p[0],-p[1],-p[2],-p[3]])})
    r={'residual':diag['residual_relative']}
    for k,v in vals.items():r[k+'_real']=float(v.real);r[k+'_imag']=float(v.imag)
    return r
def run_mtl():
    freqs=sorted({float(r['f_Hz']) for r in ROWS}|set(np.arange(700,851)*1e6))
    out=[];checks=[]
    Ls={v:bridge_matrix(radius=r,line_length=.2,height=.004,plane=True) for v,(nb,r) in VARIANTS.items() if nb==3}
    save('bridge_networks.json',{v:(L*1e9).tolist() for v,L in Ls.items()})
    for f in freqs:
        for method in ('DG-MTL','GI-MTL'):
            system,B,cfg=mtl_network(f,method)
            for variant,L in [('ideal',np.zeros((4,4))),*Ls.items()]:
                r=solve_bridge(system,B,f,L);out.append(dict(method=method,variant=variant,f_Hz=f,**r))
            if f in (700e6,750e6,800e6,2500e6):
                ideal=out[-4]
                if method=='DG-MTL':ref=dg.solve(cfg,'legacy','AA',f)['observables']
                else:
                    sol,_=rv.solve_parity(*rv.matrices(cfg,'gi',0,f),cfg,0);ref=rv.observables(sol,0)
                checks.append(dict(method=method,f_Hz=f,**{k:abs(complex(ideal[k+'_real'],ideal[k+'_imag'])-ref[k]) for k in ('NEXT','FEXT')}))
        if len(out)%160==0:print('MTL',f,flush=True)
    csvsave('mtl_responses.csv',out);save('mtl_zero_bridge_checks.json',checks)
    assert max(x[k] for x in checks for k in ('NEXT','FEXT'))<1e-8

def pack():
    paths=[x for x in P.rglob('*') if x.is_file() and x.suffix.lower() in ('.py','.md','.pre','.cfm','.out','.json','.csv','.log','.lua') and '__pycache__' not in str(x)]
    manifest={str(x.relative_to(P)):hashlib.sha256(x.read_bytes()).hexdigest() for x in paths}
    save('manifest.json',manifest)
    with zipfile.ZipFile(P/'evidence.zip','w',zipfile.ZIP_DEFLATED) as z:
        for x in paths+[P/'manifest.json']:z.write(x,x.relative_to(P))

def main():
    assert platform.node().upper()=='DESKTOP-730NDTB'
    assert not (P/'coarse_progress.json').exists(),'Do not relaunch'
    assert psutil.virtual_memory().available>128*2**30
    fb.FIELD.mkdir()
    save('resources.json',dict(host=platform.node(),available_GiB=psutil.virtual_memory().available/2**30,epoch=time.time()))
    freqs=list(np.arange(700.,851.,10.))+[250.,500.,1000.,1500.,2000.,2500.]
    group([job(v,f) for v in VARIANTS for f in freqs],'coarse')
    refined=[];mins={}
    for v in VARIANTS:
        a=[r for r in ROWS if r['variant']==v and 700e6<=r['f_Hz']<=850e6]
        r=min(a,key=lambda r:abs(complex(r['NEXT_real'],r['NEXT_imag'])))
        center=r['f_Hz']/1e6;mins[v]=center
        refined.extend(job(v,f) for f in np.arange(center-8,center+8.1,1.) if f not in freqs)
    save('coarse_minima_MHz.json',mins);group(refined,'refined')
    checks=[]
    for v in ('B3r55','B3r220'):
        a=[r for r in ROWS if r['variant']==v and 680e6<=r['f_Hz']<=870e6]
        r=min(a,key=lambda r:abs(complex(r['NEXT_real'],r['NEXT_imag'])))
        checks.extend(job(v,f,96) for f in (r['f_Hz']/1e6,2500.))
    group(checks,'mainline96')
    run_mtl();save('complete.json',dict(feko_count=len(ROWS),epoch=time.time()));pack()
    print('COMPLETE',len(ROWS),flush=True)

if __name__=='__main__':main()
