"""Server-only full-frequency extension of the frozen bridge-L diagnostic."""
import os
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):os.environ[k]='1'
from pathlib import Path
from functools import lru_cache
import sys,csv,json,time,platform,hashlib,zipfile
import numpy as np
import psutil
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P/'dependencies'))
import dg_cascade as dg
import run_validation as rv
from bridge_reference import bridge_matrix
FREQ=np.linspace(1e6,2.5e9,100);KINDS=('AA','CC','AC','CA')
def save(name,x):
    t=P/(name+'.tmp');t.write_text(json.dumps(x,indent=2),encoding='utf8');os.replace(t,P/name)
def save_csv(name,rows):
    with (P/name).open('w',newline='') as h:
        w=csv.DictWriter(h,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
@lru_cache(maxsize=32)
def section(f,method,material,implementation):
    ng=dg.NG if method=='DG-MTL' else 0;n=4+ng
    cfg=dict(dg.CONFIG,ground_conductivity_S_m=3.5e7 if material=='A' else 16500.)
    q,_=rv.exact_load_basis(cfg,ng)
    z,y=rv.matrices(cfg,'dg' if ng else 'gi',ng,f)
    return dg.section_admittance(q.T@z@q,q.T@y@q,.1,implementation),q,cfg
def network(f,method,kind,implementation='modal'):
    n=4+(dg.NG if method=='DG-MTL' else 0)
    K=np.zeros((3*n,3*n),complex)
    for k,material in enumerate(kind):
        y,q,cfg=section(f,method,material,implementation)
        ids=np.arange(k*n,(k+2)*n);K[np.ix_(ids,ids)]+=y
    if method=='DG-MTL':
        for st in (0,2*n):
            ids=st+np.arange(5,n);K[ids,ids]+=1/cfg['ground_star_arm_ohm']
    B=np.zeros((3*n,4))
    for col,st,pair in [(0,0,0),(1,2*n,0),(2,0,2),(3,2*n,2)]:
        v=np.zeros(n);v[pair:pair+2]=[-1.,1.];B[st:st+n,col]=q.T@v
    return K,B,q
def solve(K,B,f,L):
    a=np.block([[K,B],[B.T,-100*np.eye(4)-1j*2*np.pi*f*L]])
    rhs=np.r_[np.zeros(len(K)),1.,0.,0.,0.]
    x,diag=rv.scaled_solve(a,rhs);j=x[-4:];port=np.array([1.,0.,0.,0.])+100*j
    vals=dict(NEXT=port[2]/port[0],FEXT=port[3]/port[0],drive_V=port[0],through=port[1]/port[0],
              S11=2*port[0]-1,S21=2*port[1],Zin=port[0]/(-j[0]))
    row=dict(boundary_residual=diag['residual_relative'])
    for k,z in vals.items():row[k+'_real']=float(z.real);row[k+'_imag']=float(z.imag)
    return row,dict(transformed_node_V=x[:-4],bridge_current_A=j,port_V=port)
def main():
    assert platform.node().upper()=='DESKTOP-730NDTB'
    assert not (P/'progress.json').exists(),'Do not relaunch'
    assert psutil.virtual_memory().available>64*2**30
    (P/'states').mkdir()
    save('resources.json',dict(host=platform.node(),available_GiB=psutil.virtual_memory().available/2**30,start_epoch=time.time()))
    old=list(csv.DictReader((P/'frozen_comparison.csv').open()))
    lookup={(r['method'],r['kind'],int(r['index'])):r for r in old if r['method']!='FEKO'}
    L=bridge_matrix(radius=55e-6,line_length=.2,height=.004,plane=True)
    save('bridge_network.json',dict(matrix_H=L.tolist(),self_nH=(np.diag(L)*1e9).tolist(),ground_approximation='same PEC image approximation for all four boards',fitted=False))
    rows=[];zero=[];cross=[]
    for index,f in enumerate(FREQ):
        for kind in KINDS:
            for method in ('DG-MTL','GI-MTL'):
                K,B,q=network(float(f),method,kind)
                a,s0=solve(K,B,f,np.zeros((4,4)));b,s=solve(K,B,f,L)
                rows.extend([dict(method=method,kind=kind,index=index,f_Hz=f,variant='ideal',**a),dict(method=method,kind=kind,index=index,f_Hz=f,variant='bridge_L',**b)])
                np.savez_compressed(P/'states'/f'{method}_{kind}_{index:03d}.npz',**s)
                ref=lookup[(method,kind,index)]
                for channel in ('NEXT','FEXT','drive_V'):
                    value=complex(a[channel+'_real'],a[channel+'_imag']);reference=complex(float(ref[channel+'_real']),float(ref[channel+'_imag']))
                    zero.append(dict(method=method,kind=kind,index=index,channel=channel,absolute_delta=abs(value-reference),reference_real=reference.real,reference_imag=reference.imag))
                if index in (0,49,99):
                    KK,BB,_=network(float(f),method,kind,'expm');bb,ss=solve(KK,BB,f,L)
                    delta=np.linalg.norm(ss['port_V']-s['port_V'])/np.linalg.norm(s['port_V'])
                    cross.append(dict(method=method,kind=kind,index=index,port_relative=delta))
        save('progress.json',dict(completed_frequencies=index+1,total=100));print('FREQUENCY',index+1,'of100',flush=True)
    save_csv('mtl_responses.csv',rows);save('zero_bridge_checks.json',zero);save('implementation_checks.json',cross)
    grouped={}
    for channel in ('NEXT','FEXT','drive_V'):
        a=[r for r in zero if r['channel']==channel]
        grouped[channel]=dict(max_absolute=max(r['absolute_delta'] for r in a),relative_L2=float(np.linalg.norm([r['absolute_delta'] for r in a])/np.linalg.norm([complex(r['reference_real'],r['reference_imag']) for r in a])))
    checks=dict(zero_bridge=grouped,implementation_max_relative=max(r['port_relative'] for r in cross),max_boundary_residual=max(r['boundary_residual'] for r in rows),all_finite=bool(all(np.isfinite(v) for r in rows for k,v in r.items() if isinstance(v,(float,np.floating)))))
    save('checks.json',checks)
    assert all(grouped[k]['max_absolute']<1e-8 for k in ('NEXT','FEXT'))
    assert all(x['relative_L2']<1e-6 for x in grouped.values()) and checks['implementation_max_relative']<1e-6 and checks['all_finite']
    save('complete.json',dict(mtl_rows=len(rows),corrected_rows=800,frequency_count=100,epoch=time.time()))
    files=[x for x in P.rglob('*') if x.is_file() and x.suffix.lower() in ('.py','.md','.csv','.json','.npz') and '__pycache__' not in str(x)]
    save('manifest.json',{str(x.relative_to(P)):hashlib.sha256(x.read_bytes()).hexdigest() for x in files})
    with zipfile.ZipFile(P/'evidence.zip','w',zipfile.ZIP_DEFLATED) as z:
        for x in files+[P/'manifest.json']:z.write(x,x.relative_to(P))
    print('COMPLETE',json.dumps(checks),flush=True)
if __name__=='__main__':main()
