"""Independent uniform infinite-layer kernel and its explicitly labelled GI limit.

This module does NOT replace the finite-board/contact co-solver. e^(+jwt).
TE/TM reflection uses the same fixed tangential-E orientation on both waves.
"""
import numpy as np
from scipy.constants import mu_0,epsilon_0
from scipy.integrate import quad
from materials import server_only

def stable_tanh(z):
    a=np.expm1(-2*z);return -a/(2+a)

def slab_reflection(kx,ky,f,sigma,thickness,eps_r=1.,quasistatic=False):
    server_only();omega=2*np.pi*f;kt=float(np.hypot(kx,ky));kap0=1j*omega*epsilon_0
    q0=np.complex128(kt) if quasistatic else np.sqrt(np.complex128(kt*kt+1j*omega*mu_0*kap0))
    if abs(q0)<1e-15:raise ValueError('Grazing branch point requires a limiting Sommerfeld quadrature, not direct evaluation')
    if np.isinf(sigma):return dict(q0=q0,rTE=-1.+0j,rTM=-1.+0j,kappa0=kap0)
    kap1=sigma+1j*omega*epsilon_0*eps_r
    q1=np.sqrt(np.complex128(kt*kt+1j*omega*mu_0*(sigma if quasistatic else kap1)))
    th=stable_tanh(q1*thickness)
    y0te=q0/(1j*omega*mu_0);y1te=q1/(1j*omega*mu_0)
    y0tm=kap0/q0;y1tm=kap1/q1
    def reflected(y0,y1):
        yin=y1*(y0+y1*th)/(y1+y0*th)
        return (y0-yin)/(y0+yin)
    return dict(q0=q0,rTE=reflected(y0te,y1te),rTM=reflected(y0tm,y1tm),kappa0=kap0)

def reflected_dyadic(kx,ky,z,zp,f,sigma,thickness,eps_r=1.):
    server_only()
    if min(z,zp)<=0:raise ValueError('External source kernel requires z,zprime>0; galvanic contacts use geometry.py')
    r=slab_reflection(kx,ky,f,sigma,thickness,eps_r);q=r['q0'];kt=float(np.hypot(kx,ky))
    t=np.array([kx/kt,ky/kt,0.]) if kt else np.array([1.,0.,0.]);s=np.cross([0,0,1.],t);zh=np.array([0,0,1.])
    ep=t+1j*kt/q*zh;em=t-1j*kt/q*zh;omega=2*np.pi*f
    return np.exp(-q*(z+zp))*(1j*omega*mu_0/(2*q)*r['rTE']*np.outer(s,s)+q/(2*r['kappa0'])*r['rTM']*np.outer(ep,em))

def gi_surface_derivative(alpha,f,sigma,thickness):
    server_only();q=np.sqrt(np.complex128(alpha*alpha+1j*2*np.pi*f*mu_0*sigma));th=stable_tanh(q*thickness)
    return q*(alpha+q*th)/(q+alpha*th)

def gi_limit_impedance(dy,hsum,f,sigma,thickness,upper=60.,epsabs=1e-12):
    """Quasistatic/longitudinally invariant p.u.l. GI; NOT full dynamic solution."""
    server_only()
    if min(hsum,f,sigma,thickness)<=0:raise ValueError('GI requires positive heights, f, sigma, thickness')
    def integrand(u):
        alpha=u/hsum;aa=gi_surface_derivative(alpha,f,sigma,thickness)
        return np.cos(u*dy/hsum)*np.exp(-u)/(u+hsum*aa)
    value=0j;error=0.
    for lo,hi in zip([0.,.05,.2,1.,4.,12.],[.05,.2,1.,4.,12.,upper]):
        rr,er=quad(lambda x:integrand(x).real,lo,hi,epsabs=epsabs,epsrel=1e-10,limit=300)
        ii,ei=quad(lambda x:integrand(x).imag,lo,hi,epsabs=epsabs,epsrel=1e-10,limit=300)
        value+=rr+1j*ii;error+=er+ei
    factor=1j*2*np.pi*f*mu_0/np.pi
    return factor*value,abs(factor)*error
