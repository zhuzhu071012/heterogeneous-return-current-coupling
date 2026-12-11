"""Free-space retarded reaction operator; no PEC image or MTL increment.

Reactive part: weak current/charge Galerkin quadrature with integrated static
self cells. Radiation: the analytically equivalent transverse far-field Gram
integral, not eigenvalue clipping, artificial damping, or FEKO calibration.
"""
from functools import lru_cache
import itertools
import numpy as np
from scipy.integrate import quad
from scipy.constants import mu_0,epsilon_0,c
from numpy.polynomial.legendre import leggauss
from materials import server_only

@lru_cache(maxsize=2048)
def self_coulomb(shape):
    """Double average of 1/R over identical rectangular volume/face cells."""
    server_only();a=np.array([v for v in shape if v>0],float)
    if len(a)==2:
        x,y=a;h=np.hypot(x,y)
        return float((2/3)*(3*np.arcsinh(y/x)/y-1/(h+x)+3*np.arcsinh(x/y)/x-1/(h+y)))
    if len(a)!=3:raise ValueError('Expected rectangular face or volume self cell')
    scale=float(a.max());a=a/scale;result=0.
    # Duffy transform removes the origin singularity; integrate radial variable analytically.
    for axis in range(3):
        aa=a[axis];bb,cc=np.delete(a,axis)
        def outer(v):
            def inner(w):return (1/6-(v+w)/12+v*w/20)/np.sqrt(aa*aa+(bb*v)**2+(cc*w)**2)
            pp=sorted(set(float(v) for v in (aa/cc,bb*v/cc) if 0<v<1))
            return quad(inner,0,1,epsabs=1e-9,epsrel=1e-8,limit=200,points=pp)[0]
        pp=sorted(set(float(v) for v in (aa/bb,cc/bb) if 0<v<1))
        result+=quad(outer,0,1,epsabs=1e-9,epsrel=1e-8,limit=200,points=pp)[0]
    return float(8*result/scale)

@lru_cache(maxsize=2048)
def self_dynamic_rule(shape,order=8):
    """Positive convolution/Duffy quadrature for the smooth self remainder."""
    server_only();a=np.array([v for v in shape if v>0],float);dim=len(a)
    q,w=leggauss(order);q=(q+1)/2;w=w/2;rs=[];ws=[]
    for axis in range(dim):
        for ids in itertools.product(range(order),repeat=dim):
            u=q[ids[0]];ratios=q[list(ids[1:])];v=np.empty(dim);v[axis]=u
            v[np.arange(dim)!=axis]=u*ratios
            wt=(2**dim)*np.prod(1-v)*u**(dim-1)*np.prod(w[list(ids)])
            rs.append(float(np.linalg.norm(a*v)));ws.append(float(wt))
    rr=np.array(rs);ww=np.array(ws)
    if abs(ww.sum()-1)>1e-11:raise ArithmeticError('Self-cell convolution quadrature not normalized')
    return rr,ww

def _self_values(shapes,radii,k):
    values=[];cache={}
    for sh,r in zip(shapes,radii):
        if r>0:values.append(1/r-1j*k);continue
        key=tuple(float(v) for v in sh)
        if key not in cache:
            rr,ww=self_dynamic_rule(key);dynamic=np.sum(ww*np.expm1(-1j*k*rr)/rr)
            cache[key]=self_coulomb(key)+dynamic
        values.append(cache[key])
    return np.array(values)

def potential_gram(xyz,shapes,radii,density,f,block_rows=256):
    """Return B^T G B. density can contain concatenated vector components."""
    server_only();k=2*np.pi*f/c;n=len(xyz);nb=density.shape[1];out=np.zeros((nb,nb),complex)
    selfvals=_self_values(shapes,radii,k)
    for lo in range(0,n,block_rows):
        hi=min(lo+block_rows,n);delta=xyz[lo:hi,None,:]-xyz[None,:,:];R=np.sqrt(np.sum(delta*delta,axis=2))
        static=np.zeros_like(R);np.divide(1.,R,out=static,where=R>0)
        iswire=(radii[lo:hi,None]>0)&(radii[None,:]>0)
        softened=np.sqrt(R*R+(radii[lo:hi,None]**2+radii[None,:]**2)/2)
        np.divide(1.,softened,out=static,where=iswire)
        dyn=np.full(R.shape,-1j*k,complex);np.divide(np.expm1(-1j*k*R),R,out=dyn,where=R>0)
        G=static+dyn
        local=np.arange(hi-lo);G[local,np.arange(lo,hi)]=selfvals[lo:hi]
        out+=density[lo:hi].T@(G@density)
    return out

def radiation_matrix(xyz,F,f,ntheta=16,nphi=32):
    """Maxwell far-field Gram matrix eta*k^2/(16*pi^2)*int F_perp^H F_perp."""
    server_only()
    if nphi%2:raise ValueError('Even phi order is required for antipodal pairing')
    u,w=leggauss(ntheta);phi=2*np.pi*(np.arange(nphi)+.5)/nphi
    U,PH=np.meshgrid(u,phi,indexing='ij');U=U.ravel();PH=PH.ravel();st=np.sqrt(1-U*U)
    directions=np.column_stack((st*np.cos(PH),st*np.sin(PH),U));weights=np.repeat(w,nphi)*(2*np.pi/nphi)
    et=np.column_stack((U*np.cos(PH),U*np.sin(PH),-st));ep=np.column_stack((-np.sin(PH),np.cos(PH),np.zeros(len(PH))))
    k=2*np.pi*f/c;phase=k*(directions@xyz.T);co=np.cos(phase);si=np.sin(phase)
    Fc=np.stack([co@F[:,a] for a in range(3)],axis=1);Fs=np.stack([si@F[:,a] for a in range(3)],axis=1)
    result=np.zeros((F.shape[2],F.shape[2]))
    for polarization in (et,ep):
        for ff in (Fc,Fs):
            z=np.einsum('da,dab->db',polarization,ff)*np.sqrt(weights)[:,None]
            result+=z.T@z
    eta=np.sqrt(mu_0/epsilon_0)
    return result*(eta*k*k/(16*np.pi*np.pi))

def assemble_field(model,f,settings):
    server_only();nw=model['nb'];omega=2*np.pi*f;L=np.zeros((nw,nw),complex)
    for a in range(3):L+=potential_gram(model['Fxyz'],model['Fshapes'],model['Fradii'],model['F'][:,a],f,settings.get('block_rows',256))
    Cq=potential_gram(model['Qxyz'],model['Qshapes'],model['Qradii'],model['Q'],f,settings.get('block_rows',256))
    weak=1j*omega*mu_0/(4*np.pi)*L+1/(1j*omega*epsilon_0*4*np.pi)*Cq
    rad=radiation_matrix(model['Fxyz'],model['F'],f,settings.get('radiation_theta',16),settings.get('radiation_phi',32))
    K=rad+1j*weak.imag
    checks=dict(reciprocity_relative=float(np.linalg.norm(K-K.T)/max(np.linalg.norm(K),1e-300)),
        radiation_min_eigenvalue=float(np.linalg.eigvalsh(rad).min()),radiation_max_eigenvalue=float(np.linalg.eigvalsh(rad).max()),
        weak_vs_farfield_radiation_relative=float(np.linalg.norm(weak.real-rad)/max(np.linalg.norm(rad),1e-300)),
        radiation_method='transverse far-field Gram identity; no eigenvalue clipping/damping; weak-form discrepancy retained as quadrature diagnostic')
    return K,rad,checks
