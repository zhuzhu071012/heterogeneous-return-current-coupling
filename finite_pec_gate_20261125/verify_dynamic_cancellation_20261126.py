"""Independent thin-layer counterexample; no production code changes or FEKO run.

Charge = uniform rectangle at z=0 minus same rectangle uniform in [-t,0].
An exact convolution identity reduces the double z integral to
  D_h(r) = h(r,0) - 2 int_0^1 s h(r,t*s) ds.
Derivative integration evaluates the small difference without cancellation.
"""
from pathlib import Path
import os,sys,json,itertools
for n in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS'):os.environ[n]='2'
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P/'legacy'))
import numpy as np
from scipy.constants import c,epsilon_0
from numpy.polynomial.legendre import leggauss
from materials import server_only
from repaired_field import dynamic_gram
server_only()
def gauss(n,lo=0.,hi=1.):
    x,w=leggauss(n);return lo+(x+1)*(hi-lo)/2,w*(hi-lo)/2
def xy_rule(a,b,t,n):
    eta,we=gauss(n);cuts=np.unique([0.,t/max(a,b)/10,t/max(a,b),10*t/max(a,b),.1,1.]);cuts=cuts[(cuts>=0)&(cuts<=1)]
    rs=[];ws=[]
    for lo,hi in zip(cuts[:-1],cuts[1:]):
        rho,wr=gauss(n,lo,hi);rr=rho[:,None];ee=eta[None,:]
        weight=4*rr*(1-rr)*(1-rr*ee)*wr[:,None]*we[None,:]
        for scale in (np.sqrt(a*a+b*b*ee*ee),np.sqrt(a*a*ee*ee+b*b)):
            rs.extend((rr*scale).ravel());ws.extend(weight.ravel())
    return np.array(rs),np.array(ws)
def hprime(R,k):
    x=k*R;re=k*k*(.5*np.sinc(x/(2*np.pi))**2-np.sinc(x/np.pi));im=np.empty_like(x)
    small=abs(x)<.02;v=x[small];im[small]=k*k*(v/3-v**3/30+v**5/840-v**7/45360)
    v=x[~small];im[~small]=k*k*(np.sin(v)-v*np.cos(v))/(v*v)
    return re+1j*im
def consistent(a,t,f,n):
    r,w=xy_rule(a,a,t,n);top=np.sqrt(r*r+t*t)
    stat=float(np.sum(w*t*t/(r*(top+r)**2)))
    zs,wz=gauss(16);v,wv=gauss(8);out=np.zeros_like(r,dtype=complex);k=2*np.pi*f/c
    for z,weight in zip(zs,wz):
        dz=t*z;dr=dz*dz/(np.sqrt(r*r+dz*dz)+r);der=np.zeros_like(out)
        for vv,ww in zip(v,wv):der+=ww*hprime(r+vv*dr,k)
        out-=2*weight*z*dr*der
    return stat,complex(w@out)
def code_value(a,t,f):
    xyz=[];shape=[];q=[]
    for ix,iy,iz in itertools.product(range(2),repeat=3):
        xyz.append([(ix+.5)*a/2,(iy+.5)*a/2,-t+(iz+.5)*t/2]);shape.append([a/2,a/2,t/2]);q.append(1/8)
    for ix,iy in itertools.product(range(2),repeat=2):
        xyz.append([(ix+.5)*a/2,(iy+.5)*a/2,0.]);shape.append([a/2,a/2,0.]);q.append(-1/4)
    return complex(dynamic_gram(np.array(xyz),np.array(shape),np.zeros(12),np.array(q)[:,None],f)[0,0])
rows=[]
for a in (.015,.03):
    for f in (1e8,1.5e9,2.5e9):
        s,d=consistent(a,1e-5,f,32);s2,d2=consistent(a,1e-5,f,64);old=code_value(a,1e-5,f)
        row=dict(cell_width_m=a,thickness_m=1e-5,f_Hz=f,static_consistent=s2,dynamic_code_real=old.real,dynamic_code_imag=old.imag,
                 dynamic_consistent_real=d2.real,dynamic_consistent_imag=d2.imag,quadrature_static_relative=abs(s/s2-1),quadrature_dynamic_relative=abs(d/d2-1),
                 dynamic_code_real_over_static=old.real/s2,charge_contribution_to_weak_real_Ohm=old.imag/(2*np.pi*f*epsilon_0*4*np.pi))
        rows.append(row);print(json.dumps(row),flush=True)
result=dict(scope='single basis thin-layer counterexample; does not establish full-system error attribution',rows=rows)
(P/'dynamic_counterexample_20261126.json').write_text(json.dumps(result,indent=2),encoding='utf8')
