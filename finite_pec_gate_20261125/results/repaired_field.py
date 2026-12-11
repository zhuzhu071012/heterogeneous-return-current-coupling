"""Same current basis, corrected distributed-cell static interactions."""
from pathlib import Path
import sys
import numpy as np
from scipy import sparse
from scipy.constants import c,mu_0,epsilon_0
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P/'legacy'))
from materials import server_only
from kernels import self_dynamic_rule,radiation_matrix
from averaged_static import sparse_gram

def dynamic_gram(xyz,shapes,radii,density,f,block_rows=128):
    server_only();k=2*np.pi*f/c;n=len(xyz);B=sparse.csr_matrix(density);out=np.zeros((B.shape[1],B.shape[1]),complex)
    diag=[];cache={}
    for shape,r in zip(shapes,radii):
        if r:diag.append(-1j*k);continue
        key=tuple(shape)
        if key not in cache:
            rr,ww=self_dynamic_rule(key);cache[key]=np.sum(ww*np.expm1(-1j*k*rr)/rr)
        diag.append(cache[key])
    for lo in range(0,n,block_rows):
        hi=min(lo+block_rows,n);R=np.linalg.norm(xyz[lo:hi,None]-xyz[None],axis=2)
        G=np.full(R.shape,-1j*k,complex);np.divide(np.expm1(-1j*k*R),R,out=G,where=R>0)
        G[np.arange(hi-lo),np.arange(lo,hi)]=diag[lo:hi]
        GB=np.asarray((B.T@G.T).T);out+=np.asarray(B[lo:hi].T@GB)
    return out

def static_grams(model,potential,indices):
    fi,qi=indices;Fpot=potential[np.ix_(fi,fi)];Qpot=potential[np.ix_(qi,qi)]
    L=sum(sparse_gram(Fpot,model['F'][:,a]) for a in range(3));C=sparse_gram(Qpot,model['Q'])
    return L,C

def assemble_repaired(model,f,static_L,static_C,settings):
    server_only();omega=2*np.pi*f;Ld=np.zeros_like(static_L,dtype=complex)
    for a in range(3):Ld+=dynamic_gram(model['Fxyz'],model['Fshapes'],model['Fradii'],model['F'][:,a],f)
    Cd=dynamic_gram(model['Qxyz'],model['Qshapes'],model['Qradii'],model['Q'],f)
    weak=1j*omega*mu_0/(4*np.pi)*(static_L+Ld)+1/(1j*omega*epsilon_0*4*np.pi)*(static_C+Cd)
    rad=radiation_matrix(model['Fxyz'],model['F'],f,settings.get('radiation_theta',16),settings.get('radiation_phi',32))
    K=rad+1j*weak.imag
    return K,rad,dict(reciprocity_relative=float(np.linalg.norm(K-K.T)/np.linalg.norm(K)),weak_vs_farfield_radiation_relative=float(np.linalg.norm(weak.real-rad)/np.linalg.norm(rad)))
