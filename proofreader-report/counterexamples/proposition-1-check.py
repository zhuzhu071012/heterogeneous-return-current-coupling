"""Proposition 1, short deterministic scan. No project solver imported."""
from itertools import product
from functools import lru_cache
from mpmath import mp as m
import sys
m.dps=int(sys.argv[1]) if len(sys.argv)>1 else 65
mm=m.mpf("1e-3")
w=mm*5/2
t=mm/20
h=mm*4
r=mm*55/100
mu=4*m.pi*m.mpf("1e-7")
eps=1/(mu*299792458**2)
D=[m.sqrt(100**2+(w/2)**2)]*2+[100+h]
g0=m.log(w)-m.mpf(3)/2
g1=g0+2*m.log(2)
g2=m.log(w**2+h**2)/2-1+h/w*m.atan(w/h)
gmd=m.matrix([[g0,g1,g2],[g1,g0,g2],[g2,g2,m.log(r)]])
L=m.matrix(3)
for i,j in product(range(3), repeat=2):
    L[i,j]=mu/(2*m.pi)*(m.log(D[i]*D[j]/r)-gmd[i,j])
assert m.eigsy(L,eigvals_only=True)[0]>0 and not m.norm(L-L.T)
@lru_cache(None)
def F(x): # self integral of 1/R for a strip rectangle x by w
    x=abs(x)
    if not x: return m.mpf(0)
    return (2*x*w*(x*m.asinh(w/x)+w*m.asinh(x/w))+
            2*(x**3+w**3-(x*x+w*w)**m.mpf("1.5"))/3)
def transverse(ed,sites,zs,jw):
    n=len(sites)
    K=m.zeros(n,11)
    Z=m.zeros(n)
    for i,(a,b) in enumerate(zip(ed,ed[1:])):
        assert a<b
        K[i,3*sites[i]]=-1
        K[i,3*sites[i]+1]=1
        for j,(c,d) in enumerate(zip(ed,ed[1:])):
            integral=(F(b-c)+F(a-d)-F(b-d)-F(a-c))/2
            Z[i,j]=jw*mu/(4*m.pi)*integral/((b-a)*(d-c))
        Z[i,i]+=zs*w/(b-a)
    assert not m.norm(K*m.ones(11,1)) and m.norm(Z-Z.T)<tol
    return K,Z
def stamp(Y,i,j,y):
    Y[i,i]+=y
    Y[j,j]+=y
    Y[i,j]-=y
    Y[j,i]-=y
def ports(d,Z,Y):
    A=m.zeros(6)
    A[:3,3:]=-Z
    A[3:,:3]=-Y
    H=m.expm(d*A)
    U,V,W,X=H[:3,:3],H[:3,3:],H[3:,:3],H[3:,3:]
    assert abs(m.det(V))>tol
    B=V**-1
    G=m.zeros(6)
    G[:3,:3]=-B*U
    G[:3,3:]=B
    G[3:,:3]=X*B*U-W
    G[3:,3:]=-X*B
    assert m.norm(G-G.T)/m.norm(G)<tol
    return G
def scan(a,b,sigma,f,sd):
    a,b=a*mm,b*mm
    jw=2*m.pi*f*m.j
    q=m.sqrt(jw*mu*sigma)
    zs=q*m.coth(q*t)/sigma
    assert zs.real>0
    Z=jw*L+m.diag([zs/w,zs/w,0])
    Y=mu*(sd+jw*eps)*(L**-1)
    assert abs(m.det(Z))>tol
    X=m.zeros(11)
    X[:6,:6]=ports(a,Z,Y)
    X[3:9,3:9]+=ports(b,Z,Y)
    pin=mu*h/(2*m.pi)*(m.log(2*h/(mm*55/1000))-1)
    for i,tap in ((0,9),(6,10)):
        stamp(X,i+2,tap,m.mpf(1)/50)
        for k in (0,1): stamp(X,i+k,tap,1/(2*jw*pin))
    K,C=transverse([0,a/2,a+b/2,a+b],[0,1,2],zs,jw)
    Ks,S=transverse([0,a/2,a,a+b/2,a+b],[0,1,1,2],zs,jw)
    P=m.matrix([[1,0,0],[0,a/(a+b),0],[0,b/(a+b),0],[0,0,1]])
    assert m.norm(P.T*Ks-K)<tol and m.norm(P.T*S*P-C)/m.norm(C)<tol
    exact=X+K.T*(C**-1)*K
    rebuilt=X+Ks.T*P*((P.T*S*P)**-1)*P.T*Ks
    tied=X+Ks.T*(S**-1)*Ks
    sym=m.norm(exact-exact.T)/m.norm(exact)
    mineig=m.eighe((exact+exact.H)/2,eigvals_only=True)[0]
    residual=m.norm(exact*exact**-1-m.eye(11))
    assert sym<tol and mineig>=-tol and residual<tol
    after=m.norm(exact-rebuilt)/m.norm(exact)
    before=m.norm(exact-tied)/m.norm(exact)
    assert after<tol
    return sym,mineig,after,before
tol=m.mpf(10)**(22-m.dps)
cases=[(a,b,s,f,d) for (a,b),s,f,d in product([(10,10),(10,15),(15,10)],(16500,24000000),(1,10**6,10**8,3*10**8),(0,m.mpf("1e-6")))]
rows=[scan(*c) for c in cases]
print("n",len(rows),"dps",m.dps)
print("lossy minimum",m.nstr(min(row[1] for case,row in zip(cases,rows) if case[-1]),12))
for k,name in enumerate(["sym","min_eig_S","rebuilt","nodes_only"]):
    vals=[row[k] for row in rows]
    print(name,"range",m.nstr(min(vals),12),m.nstr(max(vals),12),"argmax",cases[vals.index(max(vals))])
# Connect the two banks only on the equal-voltage subspace.
zgrid=m.zeros(6,3)
zgrid[:3,:]=m.eye(3)
zgrid[3:,:]=m.eye(3)
jw=2*m.pi*3*10**8*m.j
sigma=24000000
q=m.sqrt(jw*mu*sigma)
zs=q*m.coth(q*t)/sigma
Z=jw*L+m.diag([zs/w,zs/w,0])
Y=mu*jw*eps*(L**-1)
for g in map(m.mpf,("1e-4","1e-6","1e-8")):
    span=ports(g,Z,Y)
    print("g_m, raw_norm_S, tied_norm_S, rel_scaled_raw, rel_scaled_tied",
          *[m.nstr(x,10) for x in (g,m.norm(span),m.norm(zgrid.T*span*zgrid),
            m.norm(g*span[:3,:3]-Z**-1)/m.norm(Z**-1),
            m.norm(zgrid.T*span*zgrid/g-Y)/m.norm(Y))])


