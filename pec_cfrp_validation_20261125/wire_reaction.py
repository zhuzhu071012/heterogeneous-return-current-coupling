"""Experimental real-basis wire EFIE above PEC; not validated MTL-DG.

All numerical extraction/solves are server-only. e^(+jwt). Thin-wire reduced
radius kernel is an explicit approximation, not an exact cylindrical surface.
No fitted dimensions, permittivity, length, capacitance, damping or delay.
"""
import os
for key in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS'):os.environ[key]='1'
import platform
from pathlib import Path
import numpy as np
from scipy import linalg
from scipy.constants import mu_0,epsilon_0,c
from numpy.polynomial.legendre import leggauss

def discretize(modes=6,cells=40,qmain=6,qarm=12,qground=80,end_modes=True):
    assert platform.node().upper()=='DESKTOP-730NDTB'
    nb=8+4*modes+24
    points=[];weights=[];radii=[];curr=[];div=[]
    def add(xyz,w,r,tangent,I,D):
        points.extend(xyz);weights.extend(w);radii.extend([r]*len(w))
        curr.extend(I[:,None,:]*np.array(tangent)[None,:,None]);div.extend(D)
    def sample(length,ncell,nquad):
        x,w=leggauss(nquad);s=np.concatenate([(k+(x+1)/2)*length/ncell for k in range(ncell)])
        ww=np.tile(w*length/(2*ncell),ncell);return s,ww
    offset_ground=8+4*modes;offset_bubble=offset_ground+4
    offset_N=offset_bubble+4;offset_outer=offset_N+8
    # Port bases: constant unit current along each loaded arm, prescribed main
    # end current, and current from the plane to its common N. Remaining real
    # bases carry zero current in every loaded middle-third segment.
    for wire,y in enumerate((-.0111,-.0089,.0089,.0111)):
        pair,leg=divmod(wire,2);s,w=sample(.2,cells,qmain);u=s/.2
        I=np.zeros((len(s),nb));D=np.zeros_like(I)
        pn=4*pair+leg;pf=pn+2
        I[:,pn]=1-u;I[:,pf]=-u;D[:,pn]=D[:,pf]=-1/.2
        I[:,offset_outer+pn]=1-u;I[:,offset_outer+pf]=-u
        D[:,offset_outer+pn]=D[:,offset_outer+pf]=-1/.2
        for mm in range(1,modes+1):
            k=8+wire*modes+mm-1;I[:,k]=np.sin(mm*np.pi*u);D[:,k]=mm*np.pi/.2*np.cos(mm*np.pi*u)
        add(np.column_stack((.02+s,np.full(len(s),y),np.full(len(s),.004))),w,.00055,(1,0,0),I,D)
    for pair,cy in enumerate((-.01,.01)):
        for side in (0,1):
            x=.02+.2*side;g=2*pair+side
            for leg in (0,1):
                port=4*pair+2*side+leg;sign=-1 if leg==0 else 1
                s,w=sample(.0011,3,qarm);u=s/.0011
                I=np.zeros((len(s),nb));D=np.zeros_like(I);I[:,port]=1
                mask=u<1/3;I[mask,offset_N+port]=1-3*u[mask];D[mask,offset_N+port]=-3/.0011
                mask=u>2/3;I[mask,offset_outer+port]=3*u[mask]-2;D[mask,offset_outer+port]=3/.0011
                add(np.column_stack((np.full(len(s),x),cy+sign*s,np.full(len(s),.004))),w,.000055,(0,sign,0),I,D)
            s,w=sample(.004,1,qground);u=s/.004
            I=np.zeros((len(s),nb));D=np.zeros_like(I)
            for leg in (0,1):
                port=4*pair+2*side+leg;I[:,port]=1
                I[:,offset_N+port]=u;D[:,offset_N+port]=1/.004
            I[:,offset_ground+g]=1-u;D[:,offset_ground+g]=-1/.004
            I[:,offset_bubble+g]=np.sin(np.pi*u);D[:,offset_bubble+g]=np.pi/.004*np.cos(np.pi*u)
            add(np.column_stack((np.full(len(s),x),np.full(len(s),cy),s)),w,.000055,(0,0,1),I,D)
    xyz=np.array(points);w=np.array(weights);rr=np.array(radii)
    # Reduced cylindrical line kernel: fixed geometric radii, symmetric.
    delta=xyz[:,None,:]-xyz[None,:,:]
    R0=np.sqrt(np.sum(delta*delta,axis=2))
    R=np.sqrt(R0**2+(rr[:,None]**2+rr[None,:]**2)/2)
    mirror=xyz.copy();mirror[:,2]*=-1
    Ri=np.linalg.norm(xyz[:,None,:]-mirror[None,:,:],axis=2)
    J=np.array(curr)*w[:,None,None];D=np.array(div)*w[:,None]
    if not end_modes:
        nb=8+4*modes;J=J[:,:,:nb];D=D[:,:nb]
    return dict(R=R,R0=R0,Ri=Ri,J=J,D=D,nb=nb,points=len(w),modes=modes,cells=cells,qmain=qmain,qarm=qarm,qground=qground,end_modes=end_modes)

def impedance(model,f,retarded=True):
    omega=2*np.pi*f;k=omega/c if retarded else 0.
    R,R0,Ri=model['R'],model['R0'],model['Ri']
    # Radius regularisation belongs to the quasistatic singularity. The
    # smooth dynamic remainder uses the filament distance and its exact
    # R0=0 limit -jk. This preserves the free-space radiation kernel instead
    # of silently clipping negative energy eigenvalues from a softened phase.
    dynamic=np.full(R0.shape,-1j*k,complex)
    np.divide(np.expm1(-1j*k*R0),R0,out=dynamic,where=R0>0)
    G=1/R+dynamic;Gi=np.exp(-1j*k*Ri)/Ri
    total=np.zeros((model['nb'],model['nb']),complex)
    for axis in (0,1,2):
        J=model['J'][:,axis,:]
        total+=1j*omega*mu_0/(4*np.pi)*(J.T@(G+Gi if axis==2 else G-Gi)@J)
    D=model['D'];total+=1/(1j*omega*4*np.pi*epsilon_0)*(D.T@(G-Gi)@D)
    symmetry=float(linalg.norm(total-total.T)/max(linalg.norm(total),1e-300))
    # Schur elimination keeps the eight physical feed-gap currents.
    zi=total[8:,8:];coupling=linalg.solve(zi,total[8:,:8]);Z=total[:8,:8]-total[:8,8:]@coupling
    S=np.eye(8)-100*linalg.solve(Z+50*np.eye(8),np.eye(8))
    radiation_eig=np.linalg.eigvalsh((total.real+total.real.T)/2)
    return Z,dict(reciprocity_relative=symmetry,port_reciprocity_relative=float(linalg.norm(Z-Z.T)/max(linalg.norm(Z),1e-300)),S_max_singular=float(linalg.svdvals(S)[0]),minimum_radiation_eigenvalue_ohm=float(radiation_eig[0]),maximum_radiation_eigenvalue_ohm=float(radiation_eig[-1]))

def observable(Z,mode='CM'):
    e=np.zeros(8);e[:2]=[.5,.5] if mode=='CM' else [-.5,.5]
    i=linalg.solve(Z+50*np.eye(8),e);v=e-50*i;vd=v[1]-v[0];vc=(v[0]+v[1])/2;den=vc if mode=='CM' else vd
    values=dict(drive_c=vc,drive_d=vd,Zin=den/(sum(i[:2]) if mode=='CM' else (i[1]-i[0])/2))
    for name,k in [('NEXT',4),('FEXT',6),('through',2)]:values.update({name+'_c':(v[k]+v[k+1])/(2*den),name+'_d':(v[k+1]-v[k])/den})
    values.update({f'port{k+1}':value for k,value in enumerate(v)})
    return {key+s:float(getattr(value,attr)) for key,value in values.items() for s,attr in [('_real','real'),('_imag','imag')]}
