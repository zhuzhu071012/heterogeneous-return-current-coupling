"""Independent S1/S2 reference-distance test from pp. 2-6. SI units."""
import os
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):
    os.environ[k]='1'
import numpy as np
import mpmath as mp
from numpy.linalg import norm,inv,solve,cholesky,eigh
pi=np.pi
mu=4*pi*1e-7
eps=1/(mu*299792458**2)
w,h,r=.0025,.004,.00055
yg=(np.arange(48)-23.5)*w
yw=np.array([-11.1,-8.9,8.9,11.1])*.001
yl=np.r_[yg,yw]
zl=np.r_[yg*0,yw*0+h]
def F(t):
    return .5*t*t*(np.log(np.where(t==0,1,abs(t)))-1.5)
def H(t):
    return t*(np.log(t*t+h*h)/2-1)+h*np.arctan(t/h)
t=np.arange(48)[:,None]-np.arange(48)
gg=(F(t+1)+F(t-1)-2*F(t))+np.log(w)
t=yg[:,None]-yw
gw=(H(t+w/2)-H(t-w/2))/w
ww=np.log(abs(yw[:,None]-yw)+r*np.eye(4))
gmd=np.block([[gg,gw],[gw.T,ww]])
def line(d):
    a=np.log(np.hypot(yl,d+zl))
    return 2e-7*(a[:,None]+a-gmd-np.log(r))
def probe():
    mp.mp.dps=60
    a,b,rad,z=map(mp.mpf,['.005','.004','.00055','100'])
    m=mp.matrix([[2*mp.log(z)-mp.log(a)+mp.mpf('1.5')-mp.log(rad),0],[0,2*mp.log((z+b)/rad)]])
    q=mp.quad(lambda t:mp.log(t*t+b*b)/2,[-a/2,a/2])/a
    m[1,0]=m[0,1]=mp.log(z*(z+b)/rad)-q
    p=mp.matrix([1,-1])
    e=mp.matrix([1,1])
    assert mp.det(m)>0 and m[0,0]>0
    c=2*mp.pi/(4*mp.pi*mp.mpf('1e-7')*299792458**2)
    print('1 strip + wire: sum C (pF/m), loop C (pF/m)',mp.nstr(1e12*c*(e.T*m**-1*e)[0],14),mp.nstr(1e12*c/(p.T*m*p)[0],14))
    P=np.eye(52)-np.ones((52,52))/52
    for d in (100.,1000.,1e6,1e30):
        L=line(d)
        cholesky(L)
        assert norm(P@(L-line(100))@P)<1e-17
        C=mu*eps*inv(L)
        print('52 conductors D, sum C pF/m, mS/m at 300MHz:',d,C.sum()*1e12,C.sum()*2*pi*3e11)
probe()
# Choose a half-cosine clustering towards the gap. Exact x grid not tabulated.
xl=np.r_[0.,20+99*np.sin(np.arange(9)*pi/16)]*.001
x=np.r_[xl,.24-xl[::-1]]
dx=np.diff(x)
dl=np.r_[0,dx]
dr=np.r_[dx,0]
dl[10]=dr[9]=0
lo=x-dl/2
hi=x+dr/2
span=hi-lo
assert np.isclose(span.sum(),.238)
def B(u,v):
    u,v=abs(u),abs(v)
    return (u*v*v*np.arcsinh(u/np.where(v==0,1,v))+v*u*u*np.arcsinh(v/np.where(u==0,1,u)))/2-np.hypot(u,v)**3/6
# d^4 B/(du^2 dv^2) = 1/sqrt(u^2+v^2). Integrate (19) at rectangle endpoints.
def R(u):
    a=u[:,:,None]
    b=np.arange(47)*w
    return B(a,b+w)+B(a,b-w)-2*B(a,b)
J=(R(hi[:,None]-lo)+R(lo[:,None]-hi)-R(lo[:,None]-lo)-R(hi[:,None]-hi))*1e-7/(span[:,None]*span)[:,:,None]
idx=np.arange(47)
Ly=J[:,:,abs(idx[:,None]-idx)].transpose(0,2,1,3).reshape(940,940)
assert np.allclose(Ly,Ly.T,atol=1e-17)
Ly=(Ly+Ly.T)/2
cholesky(Ly)
ground=np.arange(960).reshape(20,48)
wire=np.arange(960,1032).reshape(18,4)
tap=np.arange(1032,1036).reshape(2,2)
left=ground[:,:-1].ravel()
right=left+1
def sheet(s,om):
    u=np.sqrt(1j*om*mu*s)
    return u/s/np.tanh(u*.0015)
def shared(f):
    om=f*1e6*2*pi
    za,zc=sheet(24e6,om),sheet(16500.,om)
    Zy=1j*om*Ly+np.diag(np.repeat(w*np.repeat([za,zc],10)/span,47))
    U=inv(Zy)
    Y=np.zeros((1036,1036),complex)
    for i,si in [(left,-1),(right,1)]:
        for j,sj in [(left,-1),(right,1)]:
            Y[np.ix_(i,j)]+=si*sj*U
    E=np.zeros((8,2))
    E[:2]=[[.5,-.5],[.5,.5]]
    N=np.zeros((1036,8))
    arm=1e-7*.0022*(np.log(.0022/.000055)-1)
    pin=2e-7*h*(np.log(2*h/.000055)-1)
    z=50+1j*om*arm
    for q in range(4):
        end=q%2
        pair=q//2
        node=tap[pair,end]
        for g in ground[[1,18][end],abs(yg-[-.01,.01][pair])<w]:
            Y[np.ix_([g,node],[g,node])]+=np.array([[1,-1],[-1,1]])*.5/(1j*om*pin)
        for k in range(2):
            N[wire[[0,-1][end],pair*2+k],2*q+k]=1
            N[node,2*q+k]=-1
    Y+=N@N.T/z
    return Y,N,E,z,U,om,za,zc
def test(data,bridge,d,check):
    Y,N,E,z,U,om,za,zc=data
    Y=Y.copy()
    L=line(d or 100.)
    anchor=bridge[0]
    cache={}
    for m,t in enumerate(dx):
        at_gap=m==9
        wires=0<m<18
        ids=bridge if at_gap else np.arange(48)
        i=np.r_[ids,48:52] if wires else ids
        a=np.r_[ground[m,ids],wire[m-1]] if wires else ground[m,ids]
        b=np.r_[ground[m+1,ids],wire[m]] if wires else ground[m+1,ids]
        key=(at_gap,wires)
        if key not in cache:
            D=np.eye(len(i))
            if d is None:
                D=np.delete(D-D[:,np.where(i==anchor)[0][0],None],np.where(i==anchor)[0][0],axis=1)
                assert np.max(abs(D.sum(0)))==0
            A=D.T@L[np.ix_(i,i)]@D
            W=inv(cholesky(A))
            val,V=eigh(W@D.T@np.diag((i<48)*1.)@D@W.T)
            zero_modes=(4-int(d is None)) if wires else 0
            assert np.count_nonzero(abs(val)<1e-5)==zero_modes, val
            val[:zero_modes]=0
            cache[key]=(val,D@W.T@V)
        val,T=cache[key]
        zz=1j*om+(za if m<=9 else zc)*val/w
        gamma=np.sqrt(zz*1j*om*mu*eps)
        assert np.min(abs(np.sinh(gamma*t)))>1e-8
        AA=(T*(gamma/np.tanh(gamma*t)/zz))@T.T
        BB=(T*(-gamma/np.sinh(gamma*t)/zz))@T.T
        Y[np.ix_(a,a)]+=AA
        Y[np.ix_(b,b)]+=AA
        Y[np.ix_(a,b)]+=BB
        Y[np.ix_(b,a)]+=BB
        if at_gap: gauge=(AA,BB,a,b)
    keep=np.ones(1036,bool)
    if d is None:
        keep[ground[:,anchor]]=False
    src=N@E/z
    V=np.zeros_like(src)
    V[keep]=solve(Y[np.ix_(keep,keep)],src[keep])
    residual=norm(Y@V-src)/norm(src)
    assert residual<1e-6,residual
    I=(E-N.T@V)/z
    v=(E-50*I).reshape(4,2,2)
    H=np.column_stack([v[:,:,0].mean(1),np.diff(v[:,:,1],axis=1)])
    if check:
        A,B,a,b=gauge
        print('S1 100 MHz bridge mA',1000*abs((A@V[a,0]+B@V[b,0])[:4].reshape(2,2).sum(1)),'KCL',residual)
    assert np.min(abs(H))>1e-12
    return H[2:]/H[0]
errors=[]
for f in [100,300,10,1,.3]:
    data=shared(f)
    for y in [.04,0.]:
        bridge=np.flatnonzero(abs(abs(yg)-y)<w)
        assert len(bridge)==(4 if y else 2)
        a,b,c=[test(data,bridge,d,f==100 and y>0 and d==100) for d in (100,1000,None)]
        for name,other in [('1000',b),('limit',c)]:
            eta=a/other
            diff=np.stack([abs(20*np.log10(abs(eta))),abs(np.angle(eta,deg=True))])
            errors.append(diff)
            print(f,'S1' if y else 'S2', name,'max dB/deg',diff.max(axis=(1,2)), 'CM NEXT dB/deg',diff[:,0,0],flush=True)
print('combined max dB/deg, rows NE FE, columns CM DM',np.max(errors,axis=0))
