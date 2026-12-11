"""Distributed rectangular-cell Coulomb interactions via Gaussian transform.

1/sqrt(R^2+(ri^2+rj^2)/2) = 2/sqrt(pi) int exp(-s^2 R^2)
exp(-s^2 ri^2/2) exp(-s^2 rj^2/2) ds. Cell averages factor by axis.
This retains the previous thin-wire radius kernel and integrates non-diagonal
volume/face interactions instead of incorrectly replacing them with points.
"""
from pathlib import Path
import os,sys,json,time,itertools
from concurrent.futures import ThreadPoolExecutor,as_completed
import numpy as np
from scipy.special import erf,erfc,erfcx
from scipy import sparse
from numpy.polynomial.legendre import leggauss
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P/'legacy'))
from materials import server_only
from kernels import self_coulomb
SQRTPI=np.sqrt(np.pi)

def _small_interval_gaussian(t,a,b):
    a2=a*a;b2=b*b;t2=t*t
    m2=(a2+b2)/3
    m4=(a2*a2+b2*b2)/5+2*a2*b2/3
    m6=(a2**3+b2**3)/7+a2*a2*b2+a2*b2*b2
    m8=(a2**4+b2**4)/9+4*(a2**3*b2+a2*b2**3)/3+14*a2*a2*b2*b2/5
    h2=4*t2-2;h4=16*t2*t2-48*t2+12;h6=64*t2**3-480*t2*t2+720*t2-120
    h8=256*t2**4-3584*t2**3+13440*t2*t2-13440*t2+1680
    return np.exp(-t2)*(1+h2*m2/2+h4*m4/24+h6*m6/720+h8*m8/40320)

def _h(t):
    a=abs(t);out=np.zeros_like(a);mask=a<26
    z=a[mask];out[mask]=np.exp(-z*z)*(1-SQRTPI*z*erfcx(z))
    return out

def interval_gaussian(s,d,a,b):
    """Average exp[-s^2(d+X-Y)^2], X/Y uniform intervals (zero=point)."""
    d,a,b=np.broadcast_arrays(d,a,b);out=np.empty_like(d)
    point=(a==0)&(b==0);out[point]=np.exp(-(s*d[point])**2)
    small=(~point)&(s*(a+b)<.01)
    out[small]=_small_interval_gaussian(s*d[small],s*a[small]/2,s*b[small]/2)
    one=(~point)&(~small)&((a==0)|(b==0))
    if np.any(one):
        length=np.maximum(a[one],b[one]);plus=s*(d[one]+length/2);minus=s*(d[one]-length/2)
        delta=np.empty_like(plus);pos=minus>=0;neg=plus<=0;cross=~(pos|neg)
        delta[pos]=erfc(minus[pos])-erfc(plus[pos]);delta[neg]=erfc(-plus[neg])-erfc(-minus[neg]);delta[cross]=erf(plus[cross])-erf(minus[cross])
        out[one]=SQRTPI*delta/(2*s*length)
    both=(~point)&(~small)&(~one)
    if np.any(both):
        aa=a[both];bb=b[both];dd=d[both]
        overlap=np.maximum(0,np.minimum(aa/2,dd+bb/2)-np.maximum(-aa/2,dd-bb/2))
        tpp=s*(dd+(aa+bb)/2);tpm=s*(dd+(aa-bb)/2);tmp=s*(dd+(-aa+bb)/2);tmm=s*(dd-(aa+bb)/2)
        out[both]=SQRTPI*overlap/(s*aa*bb)+(_h(tpp)-_h(tpm)-_h(tmp)+_h(tmm))/(2*s*s*aa*bb)
    return out

def self_tail(shape,smax):
    lengths=np.array([v for v in shape if v>0]);dim=len(lengths);value=0.
    for bits in itertools.product((0,1),repeat=dim):
        power=dim+sum(bits);coefficient=1.
        for length,second in zip(lengths,bits):coefficient*=(-1/length**2) if second else (SQRTPI/length)
        value+=coefficient/((power-1)*smax**(power-1))
    return 2/SQRTPI*value

def build_static_matrix(xyz,shapes,radii,order=12,workers=4,block_rows=64,smin=1e-4,smax=1e10,progress=None):
    server_only();n=len(xyz);matrix=np.empty((n,n));gl,gw=leggauss(order);nodes=[];weights=[]
    logs=np.arange(np.log10(smin),np.log10(smax)+.5)
    for a,b in zip(logs[:-1],logs[1:]):
        u=(a+b)/2+(b-a)*gl/2;s=10**u
        nodes.extend(s);weights.extend((2/SQRTPI)*np.log(10)*s*gw*(b-a)/2)
    nodes=np.array(nodes);weights=np.array(weights);tic=time.perf_counter()
    def block(lo):
        hi=min(lo+block_rows,n);d=abs(xyz[lo:hi,None]-xyz[None]);a=shapes[lo:hi,None];b=shapes[None]
        rr=(radii[lo:hi,None]**2+radii[None]**2)/2
        wire=(radii[lo:hi,None]>0)&(radii[None]>0)
        active=~wire; da=d[active]; aa=np.broadcast_to(a,d.shape)[active];bb=np.broadcast_to(b,d.shape)[active];ra=rr[active]
        axes=[]
        for axis in range(3):
            # Repeated geometrical 1D intervals share exactly the same integral.
            # No rounding of coordinates and no far/near replacement is used.
            values,inv=np.unique(np.column_stack((da[:,axis],np.minimum(aa[:,axis],bb[:,axis]),np.maximum(aa[:,axis],bb[:,axis]))),axis=0,return_inverse=True)
            axes.append((values,inv))
        rv,ri=np.unique(ra,return_inverse=True)
        value=np.full(len(da),(2/SQRTPI)*smin);min_h=0.
        for s,w in zip(nodes,weights):
            product=np.exp(-s*s*rv)[ri]
            for axis in range(3):
                values,inv=axes[axis];hh=interval_gaussian(s,values[:,0],values[:,1],values[:,2]);min_h=min(min_h,float(hh.min()));product*=hh[inv]
            value+=w*product
        result=np.empty((hi-lo,n));result[active]=value
        # Exact existing thin-wire/line reduced kernel for wire-wire entries.
        R2=np.sum(d*d,axis=2)
        np.divide(1.,np.sqrt(R2+rr),out=result,where=wire)
        for i in range(lo,hi):
            if radii[i]==0:result[i-lo,i]+=self_tail(tuple(shapes[i]),smax)
        return lo,result,min_h
    minimum_h=0.
    with ThreadPoolExecutor(max_workers=workers) as pool:
        futures=[pool.submit(block,lo) for lo in range(0,n,block_rows)]
        for count,future in enumerate(as_completed(futures),1):
            lo,values,mh=future.result();matrix[lo:lo+len(values)]=values;minimum_h=min(minimum_h,mh)
            if progress:progress(dict(blocks_done=count,blocks_total=len(futures),seconds=time.perf_counter()-tic))
    reference=np.array([1/r if r else self_coulomb(tuple(s)) for s,r in zip(shapes,radii)])
    self_error=float(np.max(abs(np.diag(matrix)/reference-1)))
    pair_ratio=float(np.max(matrix/np.sqrt(np.diag(matrix)[:,None]*np.diag(matrix)[None,:])))
    audit=dict(points=n,log_order=order,log_nodes=len(nodes),smin_per_m=smin,smax_per_m=smax,seconds=time.perf_counter()-tic,
               max_analytic_self_relative=self_error,max_pair_Cauchy_Schwarz_ratio=pair_ratio,min_interval_gaussian=minimum_h,
               reciprocity_relative=float(np.linalg.norm(matrix-matrix.T)/np.linalg.norm(matrix)),kernel='distributed-cell averaged Coulomb; old thin-wire radial kernel retained exactly')
    return matrix,audit

def union_quadrature(model):
    lookup={};xyz=[];shapes=[];radii=[];maps=[]
    for xx,ss,rr in [(model['Fxyz'],model['Fshapes'],model['Fradii']),(model['Qxyz'],model['Qshapes'],model['Qradii'])]:
        indices=[]
        for x,shape,r in zip(xx,ss,rr):
            key=tuple(x)+tuple(shape)+(float(r),)
            if key not in lookup:
                lookup[key]=len(xyz);xyz.append(x);shapes.append(shape);radii.append(r)
            indices.append(lookup[key])
        maps.append(np.array(indices))
    return np.array(xyz),np.array(shapes),np.array(radii),maps

def sparse_gram(potential,density):
    B=sparse.csr_matrix(density)
    return np.asarray(B.T@np.asarray((B.T@potential.T).T))
