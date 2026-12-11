"""Server-only center-tap MTL. No parameters fitted to full-wave responses."""
import os
for k in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS'):os.environ[k]='1'
from pathlib import Path
import platform,sys,csv,json,time
from functools import lru_cache
import numpy as np
from scipy import linalg
from scipy.constants import mu_0
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P/'dependencies'))
import dg_cascade as dg
import run_validation as rv
FREQ=np.linspace(1e6,2.5e9,100);KINDS=('AA','CC','AC','CA')
def save(name,v):(P/name).write_text(json.dumps(v,indent=2),encoding='utf8')
def csvsave(name,rows):
    with (P/name).open('w',newline='') as h:
        w=csv.DictWriter(h,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def endpoint_L(order=80):
    segments=[]
    for pair,cy in enumerate((-.01,.01)):
        for side in (0,1):
            x=.02+.2*side
            for leg in (0,1):segments.append((np.array([x,cy,.004]),np.array([x,cy+(-.0011 if leg==0 else .0011),.004])))
    for pair,cy in enumerate((-.01,.01)):
        for side in (0,1):
            x=.02+.2*side;segments.append((np.array([x,cy,0.]),np.array([x,cy,.004])))
    q,w=np.polynomial.legendre.leggauss(order);q=(q+1)/2;w=w/2;r=55e-6
    L=np.zeros((12,12));R=np.array([1.,1.,-1.])
    for i,(a,b) in enumerate(segments):
        u=b-a;li=np.linalg.norm(u);ti=u/li;pi=a+q[:,None]*u
        for j,(aa,bb) in enumerate(segments):
            v=bb-aa;lj=np.linalg.norm(v);tj=v/lj;pj=aa+q[:,None]*v
            if i==j:direct=2*(li*np.arcsinh(li/r)-np.hypot(li,r)+r)
            else:direct=np.dot(ti,tj)*li*lj*np.sum(w[:,None]*w[None,:]/np.sqrt(np.sum((pi[:,None]-pj[None,:])**2,axis=2)+r*r))
            image=np.dot(ti,R*tj)*li*lj*np.sum(w[:,None]*w[None,:]/np.sqrt(np.sum((pi[:,None]-R*pj[None,:])**2,axis=2)+r*r))
            L[i,j]=mu_0/(4*np.pi)*(direct-image)
    return L
@lru_cache(maxsize=16)
def section(f,method,material,implementation):
    ng=dg.NG if method=='DG-MTL' else 0
    cfg=dict(dg.CONFIG,ground_conductivity_S_m=3.5e7 if material=='A' else 16500.)
    q,_=rv.exact_load_basis(cfg,ng);z,y=rv.matrices(cfg,'dg' if ng else 'gi',ng,f)
    return dg.section_admittance(q.T@z@q,q.T@y@q,.1,implementation),q,cfg
def network(f,method,kind,implementation='modal'):
    ng=dg.NG if method=='DG-MTL' else 0;n=4+ng;m=3*n+4
    K=np.zeros((m,m),complex);D=np.zeros((m,12))
    for st,mat in enumerate(kind):
        y,q,cfg=section(f,method,mat,implementation);ids=np.arange(st*n,(st+2)*n);K[np.ix_(ids,ids)]+=y
    if ng:
        for st in (0,2*n):
            ids=st+np.arange(5,n);K[ids,ids]+=1/cfg['ground_star_arm_ohm']
    gy=(np.arange(ng)-(ng-1)/2)*.0013 if ng else []
    for pair,cy in enumerate((-.01,.01)):
        for side in (0,1):
            st=2*n*side;node=3*n+2*pair+side
            for leg in (0,1):
                col=4*pair+2*side+leg;v=np.zeros(n);v[2*pair+leg]=-1
                D[st:st+n,col]=q.T@v;D[node,col]=1
            col=8+2*pair+side;D[node,col]=-1
            if ng:
                hi=int(np.searchsorted(gy,cy));lo=hi-1;alpha=(cy-gy[lo])/(gy[hi]-gy[lo]);v=np.zeros(n);v[4+lo]=1-alpha;v[4+hi]=alpha
                D[st:st+n,col]=q.T@v
    return K,D
def solve(K,D,f,L,mode):
    Z=np.diag(np.r_[np.full(8,50.),np.zeros(4)])+1j*2*np.pi*f*L
    A=np.block([[K,D],[D.T,-Z]]);e=np.zeros(12);e[:2]=[-.5,.5] if mode=='DM' else [.5,.5]
    b=np.r_[np.zeros(len(K)),-e]
    r=np.maximum(abs(A).max(axis=1),1e-300);aa=A/r[:,None];c=np.maximum(abs(aa).max(axis=0),1e-300)
    x=linalg.solve(aa/c[None,:],b/r)/c;i=x[-12:];v=e[:8]-50*i[:8]
    vd=v[1]-v[0];vc=(v[0]+v[1])/2;den=vd if mode=='DM' else vc
    vals=dict(drive_d=vd,drive_c=vc,Zin=den/((i[1]-i[0])/2 if mode=='DM' else i[0]+i[1]),Iground_near=i[8],Iground_far=i[9])
    for name,a in [('NEXT',4),('FEXT',6),('through',2)]:
        vals[name+'_d']=(v[a+1]-v[a])/den;vals[name+'_c']=(v[a+1]+v[a])/(2*den)
    vals.update({f'port{k+1}':z for k,z in enumerate(v)})
    row=dict(boundary_residual=float(linalg.norm(A@x-b)/linalg.norm(b)))
    for name,z in vals.items():row[name+'_real']=float(z.real);row[name+'_imag']=float(z.imag)
    return row,v
def main():
    assert platform.node().upper()=='DESKTOP-730NDTB'
    assert not (P/'mtl_responses.csv').exists()
    L=endpoint_L();L2=endpoint_L(120);diff=float(linalg.norm(L-L2)/linalg.norm(L2));assert diff<1e-5
    save('endpoint_network.json',dict(L_H=L.tolist(),self_nH=(np.diag(L)*1e9).tolist(),eigenvalues_H=linalg.eigvalsh(L).tolist(),quadrature_relative=diff,fitted=False,approximation='uniform-current softened Neumann kernel plus PEC image; no terminal capacitance, retardation or core-end mutual; same endpoint approximation for all boards'))
    rows=[];cross=[]
    for index,f in enumerate(FREQ):
        for method in ('DG-MTL','GI-MTL'):
            for kind in KINDS:
                K,D=network(float(f),method,kind)
                for mode in ('DM','CM'):
                    for variant,LL in [('ideal_endpoint',np.zeros_like(L)),('geometry_L',L)]:
                        row,v=solve(K,D,f,LL,mode);rows.append(dict(method=method,kind=kind,mode=mode,index=index,f_Hz=f,variant=variant,**row))
                        if index in (0,49,99) and variant=='geometry_L':
                            KK,DD=network(float(f),method,kind,'expm');r2,v2=solve(KK,DD,f,LL,mode)
                            cross.append(dict(method=method,kind=kind,mode=mode,index=index,relative_port_difference=float(linalg.norm(v-v2)/linalg.norm(v2))))
        print('MTL',index+1,'/100',flush=True)
    csvsave('mtl_responses.csv',rows);save('mtl_checks.json',dict(rows=len(rows),all_finite=all(np.isfinite(v) for r in rows for v in r.values() if isinstance(v,(float,np.floating))),max_boundary_residual=max(r['boundary_residual'] for r in rows),expm_checks=cross))
    print('MTL COMPLETE',flush=True)
if __name__=='__main__':main()
