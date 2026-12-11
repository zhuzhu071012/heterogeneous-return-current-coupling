"""Geometry-driven quasistatic wire endpoint circuit; explicit softened kernels.

This exploratory discretization is not a validated full-wave PEEC implementation.
All extraction and solves run on the authorized server.
"""
import numpy as np
from scipy.constants import mu_0,epsilon_0
from scipy import linalg
from numpy.polynomial.legendre import leggauss

def geometry(stub=.003125,nlead=2,narm=1):
    nodes=[];edges=[];ports=[];loads=[];stub_edges=[]
    ys=[-.0111,-.0089,.0089,.0111]
    def node(x,y):nodes.append([x,y,.004]);return len(nodes)-1
    def edge(a,b,r):edges.append((a,b,r));return len(edges)-1
    for side in (0,1):
        xe=.02 if side==0 else .22;direction=1 if side==0 else -1
        outer=[]
        for c,y in enumerate(ys):
            ids=[node(xe+direction*stub*(1-k/nlead),y) for k in range(nlead+1)]
            ports.append(ids[0]);outer.append(ids[-1])
            for k in range(nlead):stub_edges.append((side,k,c,edge(ids[k],ids[k+1],.00055)))
        for pair in range(2):
            lo=ys[2*pair];hi=ys[2*pair+1];gaplo=lo+.0022/3;gaphi=lo+2*.0022/3
            ids=[outer[2*pair]]+[node(xe,y) for y in np.linspace(lo,gaplo,narm+1)[1:]]
            for a,b in zip(ids[:-1],ids[1:]):edge(a,b,.000055)
            upper=node(xe,gaphi);loads.append((pair,side,edge(ids[-1],upper,.000055)))
            ids=[upper]+[node(xe,y) for y in np.linspace(gaphi,hi,narm+1)[1:-1]]+[outer[2*pair+1]]
            for a,b in zip(ids[:-1],ids[1:]):edge(a,b,.000055)
    return np.array(nodes),edges,ports,loads,stub_edges

def extract(stub=.003125,nlead=2,narm=1,quad=40):
    xyz,edges,ports,loads,stub_edges=geometry(stub,nlead,narm)
    x,w=leggauss(quad);t=(x+1)/2;w=w/2
    samples=[];weights=[];radii=[];tangent=[];dual=[[] for _ in xyz]
    D=np.zeros((len(xyz),len(edges)))
    for i,(a,b,r) in enumerate(edges):
        pa,pb=xyz[a],xyz[b];length=np.linalg.norm(pb-pa)
        samples.append(pa+t[:,None]*(pb-pa));weights.append(w*length);radii.append(r);tangent.append((pb-pa)/length)
        D[a,i]=1;D[b,i]=-1
        mid=(pa+pb)/2
        for k,p0,p1 in [(a,pa,mid),(b,mid,pb)]:
            dual[k].append((p0+t[:,None]*(p1-p0),w*(length/2),r))
    def integral(p,wp,r,q,wq,s):
        direct=np.sum((p[:,None,:]-q[None,:,:])**2,axis=-1)+(r*r+s*s)/2
        im=q.copy();im[:,2]*=-1
        image=np.sum((p[:,None,:]-im[None,:,:])**2,axis=-1)+(r*r+s*s)/2
        return float(wp@(1/np.sqrt(direct)-1/np.sqrt(image))@wq)
    ne=len(edges);L=np.empty((ne,ne))
    for i in range(ne):
        for j in range(i+1):
            v=mu_0/(4*np.pi)*np.dot(tangent[i],tangent[j])*integral(samples[i],weights[i],radii[i],samples[j],weights[j],radii[j])
            L[i,j]=L[j,i]=v
    nn=len(xyz);P=np.zeros((nn,nn));total=np.array([sum(w.sum() for p,w,r in a) for a in dual])
    for i in range(nn):
        for j in range(i+1):
            v=sum(integral(p,wp,r,q,wq,s) for p,wp,r in dual[i] for q,wq,s in dual[j])/(4*np.pi*epsilon_0*total[i]*total[j])
            P[i,j]=P[j,i]=v
    C=linalg.solve(P,np.eye(nn),assume_a='pos')
    return dict(nodes=xyz,edges=edges,ports=ports,loads=loads,stub_edges=stub_edges,D=D,L=L,C=C,P=P,stub=stub,nlead=nlead,narm=narm,
        checks=dict(nodes=nn,edges=ne,quad=quad,L_min_H=float(linalg.eigvalsh(L).min()),C_min_F=float(linalg.eigvalsh(C).min()),
                    C_symmetry=float(linalg.norm(C-C.T)/linalg.norm(C))))
