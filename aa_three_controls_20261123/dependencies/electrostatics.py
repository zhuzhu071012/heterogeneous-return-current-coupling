"""Independent Fourier-charge collocation for circular PEC wires above PEC ground.

Harmonic expansion and point matching follow Clements 1975 III-C (19)-(22),
with the 1976 erratum checked. Independent implementation, normalized unknowns;
PEC-plane image kernel is an explicit extension. Uniform dielectric only.
Coordinates (x=height,y=transverse), SI. Metal radius != mechanical outer radius.
"""
import numpy as np
from scipy.constants import epsilon_0,mu_0
from scipy.linalg import solve


def potential_matrix(points,centers,radii,harmonics,epsilon=epsilon_0):
    points=np.asarray(points);centers=np.asarray(centers)
    w=points[:,1]+1j*points[:,0];c=centers[:,1]+1j*centers[:,0]
    delta=w[:,None]-c[None,:];mirror=w[:,None]-c.conj()[None,:]
    m=2*harmonics+1
    B=np.empty((len(w),len(c),m))
    B[:,:,0]=np.log(np.abs(mirror)/np.abs(delta))
    for k in range(1,harmonics+1):
        direct=(radii[None,:]/delta)**k;im=(radii[None,:]/mirror)**k
        B[:,:,2*k-1]=(direct.real-im.real)/(2*k)
        B[:,:,2*k]=(-direct.imag-im.imag)/(2*k)
    return B.reshape(len(w),-1)/(2*np.pi*epsilon)


def extract_section(centers,metal_radii,harmonics=6,epsilon_r=1.,loss_model=None):
    """Return full Maxwell C, external L, and explicit PEC R=G=0.

    q coefficients multiply dtheta/(2*pi); constant coefficient is total C/m.
    Analytic circular single-layer harmonics include their self terms exactly.
    No coating, skin/proximity resistance, radiation, or finite ground model.
    """
    if loss_model!="pec_lossless":raise ValueError("Explicit loss_model='pec_lossless' required; metal conductivity unspecified")
    xy=np.asarray(centers,float);n=len(xy);r=np.broadcast_to(metal_radii,(n,)).copy()
    if xy.shape!=(n,2) or np.any(r<=0) or np.any(xy[:,0]<=r):raise ValueError("Invalid circular section or ground intersection")
    d=np.linalg.norm(xy[:,None]-xy[None,:],axis=-1)+np.eye(n)*1e9
    if np.any(d<r[:,None]+r[None,:]):raise ValueError("Overlapping metal circles")
    m=2*harmonics+1;theta=2*np.pi*np.arange(m)/m
    pts=(xy[:,None,:]+r[:,None,None]*np.stack((np.sin(theta),np.cos(theta)),axis=-1)).reshape(-1,2)
    B=potential_matrix(pts,xy,r,harmonics,epsilon_0*epsilon_r)
    target=np.repeat(np.eye(n),m,axis=0)
    q=solve(B,target)
    C=q[::m,:]
    L=mu_0*epsilon_0*epsilon_r*solve(C,np.eye(n))
    # Independent hold-out angular samples, not the collocation points.
    angles=2*np.pi*(np.arange(4*m)+.371)/(4*m)
    held=(xy[:,None,:]+r[:,None,None]*np.stack((np.sin(angles),np.cos(angles)),axis=-1)).reshape(-1,2)
    residual=potential_matrix(held,xy,r,harmonics,epsilon_0*epsilon_r)@q-np.repeat(np.eye(n),len(angles),axis=0)
    return dict(C=C,L=L,R=np.zeros((n,n)),G=np.zeros((n,n)),charge_coefficients=q,
                diagnostics=dict(harmonics=harmonics,unknowns=n*m,
                                 boundary_holdout_max_V=float(np.max(np.abs(residual))),
                                 C_relative_asymmetry=float(np.linalg.norm(C-C.T)/np.linalg.norm(C)),
                                 C_min_eigenvalue_F_per_m=float(np.linalg.eigvalsh((C+C.T)/2).min()),
                                 loss_model=loss_model,epsilon_r=epsilon_r))
