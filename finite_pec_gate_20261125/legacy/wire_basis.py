"""Frozen wire geometry/current basis, without PEC image or field solve.

Geometry/basis adapted from four_board_unified_20261125/wire_reaction.py.
Returns current and interior-divergence quadrature; the plate module cancels
wire-foot boundary traces using explicit composite junction constraints.
"""
import platform
import numpy as np
from numpy.polynomial.legendre import leggauss
def build_wire_basis(modes=6,cells=40,qmain=6,qarm=12,qground=80,end_modes=True):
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
    xyz=np.array(points);weights=np.array(weights);radii=np.array(radii)
    F=np.array(curr)*weights[:,None,None];Q=np.array(div)*weights[:,None]
    foot=np.zeros((4,nb))
    for pair in (0,1):
        for side in (0,1):
            g=2*pair+side
            for leg in (0,1):foot[g,4*pair+2*side+leg]=1.
            foot[g,offset_ground+g]=1.
    if not end_modes:
        nb=8+4*modes;F=F[:,:,:nb];Q=Q[:,:nb];foot=foot[:,:nb]
    return dict(xyz=xyz,weights=weights,radii=radii,F=F,Q=Q,foot=foot,nb=nb,
                foot_xyz=np.array([[x,y,0.] for y in (-.01,.01) for x in (.02,.22)]),
                modes=modes,cells=cells,qmain=qmain,qarm=qarm,qground=qground,
                source='frozen real full-length wire/arm/ground-lead basis; PEC image removed')
