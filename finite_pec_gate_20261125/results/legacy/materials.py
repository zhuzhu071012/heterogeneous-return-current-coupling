"""Local constitutive mass term; all numerical use is restricted to server."""
import platform
import numpy as np
from scipy.constants import epsilon_0

def server_only():
    if platform.node().upper()!='DESKTOP-730NDTB':
        raise RuntimeError('New EM assembly/extraction/solves must run on DESKTOP-730NDTB')

def tensor3(value):
    a=np.asarray(value,dtype=complex)
    if a.ndim==0:a=a*np.eye(3)
    if a.shape!=(3,3):raise ValueError('Expected scalar or 3x3 material tensor')
    if not np.isfinite(a).all():raise ValueError('Non-finite material tensor')
    return a

def inverse_contrast(spec,f):
    server_only()
    sigma=tensor3(spec['sigma_S_m']);eps=tensor3(spec.get('eps_r',1.))
    chi=sigma+1j*2*np.pi*f*epsilon_0*(eps-np.eye(3))
    if np.linalg.norm(chi-chi.T)>1e-12*max(np.linalg.norm(chi),1.):
        raise ValueError('This implementation requires reciprocal material tensors')
    if np.linalg.eigvalsh((chi+chi.conj().T)/2).min()<-1e-12*max(np.linalg.norm(chi),1.):
        raise ValueError('Active material is outside the supported scope')
    if np.linalg.cond(chi)>1e14:
        raise ValueError('Zero/singular contrast: remove inactive region or implement stable alternative; no artificial leakage')
    return np.linalg.solve(chi,np.eye(3))

def material_matrix(model,kind,f,material_specs):
    """Project physical volume chi^-1 integrals through the junction map."""
    server_only()
    if kind=='PEC':return np.zeros((model['nb'],model['nb']),complex)
    if len(kind)!=2 or any(v not in material_specs for v in kind):raise ValueError(kind)
    raw=np.zeros((model['plate_faces'],model['plate_faces']),complex)
    for region,label in enumerate(kind):
        inv=inverse_contrast(material_specs[label],f)
        for a in range(3):
            for b in range(3):raw+=inv[a,b]*model['mass_geometry'][region,a,b]
    B=model['plate_map']
    return B.T@raw@B
