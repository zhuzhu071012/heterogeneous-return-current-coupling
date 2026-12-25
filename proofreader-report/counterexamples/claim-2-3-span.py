"""Check the unnumbered Jx formula following (23) against exact MTL integration."""
import mpmath as m
m.mp.dps=42
q=m.mpf
mm=q('0.001')
mu=4*m.pi*q('1e-7')
eps=1/(mu*299792458**2)
r=q('.55')*mm
th=q('1.5')*mm
def sheet(f,s):
    a=m.sqrt(2j*m.pi*f*mu*s)
    z=a/s*m.coth(a*th)
    assert s>0 and z.real>0 and a.real>0
    return z

# Local differential mode of two adjacent equal-width strips in a plate overhang.
def odd(f,length):
    w=60*mm
    l=length*mm
    om=2*m.pi*f
    L=mu/(2*m.pi)*2*m.log(2)  # (6), adjacent-strip mutual log = self + 2 log(2)
    Z=1j*om*L+sheet(f,16500)/w
    Y=1j*om*mu*eps/L
    g=m.sqrt(Z*Y)
    z=g*l
    assert f>0 and l>0 and L>0 and z.real>0 and z.imag>0 and Z.real>0
    u=m.exp(-z)
    A=g*(1+u*u)/(-m.expm1(-2*z))/Z
    B=-2*g*u/(-m.expm1(-2*z))/Z
    for vl,vr in [(1,0),(1,1),(0,1)]:
        il,ir=A*vl+B*vr,B*vl+A*vr
        def I(x):
            return g*(vl*m.cosh(g*(l-x))-vr*m.cosh(g*x))/(Z*m.sinh(z))
        assert abs(I(0)-il)+abs(I(l)+ir)<q('1e-28')
        paper_result=(il-ir)/(2*w)
        correct_result=(vl-vr)/(Z*l*w)
        assert abs(m.quad(I,[0,l])/(l*w)-correct_result)<q('1e-28')
        if vl==vr:
            assert paper_result==correct_result==0
            continue
        ratio=paper_result/correct_result
        assert abs(ratio-z*m.coth(z/2)/2)<q('1e-30') and abs(ratio-1)>q('1e-25')
        if vl==1:
            print('odd mode Hz mm, gamma*l, J_end, J_int, error %, phase deg', f,length,
                  *[m.nstr(v,12) for v in [z,paper_result,correct_result,100*abs(ratio-1),m.degrees(m.arg(ratio))]])
for freq in [1,10**8,3*10**8]:
    for length in [2,12,99]: odd(freq,length)

# Four-wire CM, S2 geometry, independently chosen coarse grid. SI units.
f=10**8
jw=2j*m.pi*f
xs=[x*mm for x in [0,20,119,121,220,240]]
ys=[q(x)*mm for x in ['-60','-12.5','-7.5','-2.5','2.5','7.5','12.5','60']]
c=[(a+b)/2 for a,b in zip(ys,ys[1:])]
w=[b-a for a,b in zip(ys,ys[1:])]
assert m.almosteq(sum(w),120*mm) and min(w)>0 and all(m.almosteq(w[k],5*mm) for k in (1,3,5))
h=4*mm
wy=[q(y)*mm for y in ['-11.1','-8.9','8.9','11.1']]
D=[m.hypot(y,100) for y in c]+[m.hypot(y,100+h) for y in wy]
def G(x):
    return x*x*(m.log(abs(x))-q('1.5'))/2 if x else 0
def F(x):
    return x*m.log(x*x+h*h)/2-x+h*m.atan(x/h)
def logg(i,j):
    if i>j:return logg(j,i)
    if i>=7:return m.log(r if i==j else abs(wy[i-7]-wy[j-7]))
    a,b=ys[i:i+2]
    if j>=7:return (F(b-wy[j-7])-F(a-wy[j-7]))/w[i]
    d,e=ys[j:j+2]
    return (G(b-d)-G(b-e)-G(a-d)+G(a-e))/(w[i]*w[j])
def H(x,y): # H_xxyy = 1/sqrt(x^2+y^2), Eq. (19)
    x,y=abs(x),abs(y)
    z=-m.hypot(x,y)**3/6
    return z+(x*x*y*m.asinh(y/x)+x*y*y*m.asinh(x/y))/2 if x*y else z
def mutual(P,Q):
    a,b,d,e=P
    u,v,t,s=Q
    return mu/(4*m.pi)*sum((-1)**(i+j+k+l)*H(x-X,y-Y)
         for i,x in enumerate((a,b)) for j,X in enumerate((u,v))
         for k,y in enumerate((d,e)) for l,Y in enumerate((t,s)))/((b-a)*(v-u))
def node(i,k):return 7*i+k if k<7 else 42+4*(i-1)+k-7
N=62
T=m.zeros(N)
src=m.zeros(N,1)
def stamp(M,a,b,val):
    M[a,a]+=val
    M[b,b]+=val
    M[a,b]-=val
    M[b,a]-=val
ra=q('.055')*mm
dw=q('2.2')*mm
arm=mu*dw/(4*m.pi)*(m.log(dw/ra)-1)
pin=mu*h/(2*m.pi)*(m.log(2*h/ra)-1)
ports=[]
for pair in [0,1]:
    for side,i in enumerate([1,4]):
        tap=58+pair*2+side
        stamp(T,tap,node(i,1+4*pair),1/(jw*pin))
        for k in [7+2*pair,8+2*pair]:
            a=node(i,k)
            z=50+jw*arm
            E=q('.5') if pair==side==0 else q(0)
            stamp(T,a,tap,1/z)
            src[a]+=E/z
            src[tap]-=E/z
            ports.append((a,tap,E,z))
al=sheet(f,24000000)
cf=sheet(f,16500)
spans=[]
for i in range(5):
    l=xs[i+1]-xs[i]
    ix=([3] if i==2 else list(range(7)))+([7,8,9,10] if i in [1,2,3] else [])
    n=len(ix)
    L=m.matrix([[mu/(2*m.pi)*(m.log(D[a]*D[b]/r)-logg(a,b)) for b in ix] for a in ix])
    m.cholesky(L)
    R=m.diag([((al if i<=2 else cf)/w[a]) if a<7 else 0 for a in ix])
    Z=jw*L+R
    Y=jw*mu*eps*(L**-1)
    assert l>0 and abs(m.det(Z))>0
    vals=m.eigsy((m.cholesky(L)**-1)*R.apply(m.re)*(m.cholesky(L)**-1).T,eigvals_only=True)
    assert min(vals)>-q('1e-33') and 2*m.pi*f*l/299792458<m.pi
    P=m.zeros(2*n)
    P[:n,n:]=-Z
    P[n:,:n]=-Y
    U=m.expm(l*P)
    B=U[:n,n:]**-1
    A=-B*U[:n,:n]
    assert m.norm(A-A.T)+m.norm(B-B.T)<q('1e-30')
    ids=[[node(j,k) for k in ix] for j in (i,i+1)]
    for a,aa in enumerate(ids):
        for b,bb in enumerate(ids):
            for s,x in enumerate(aa):
                for t,y in enumerate(bb):
                    T[x,y]+=(A if a==b else B)[s,t]
    spans.append((ids,A,B,Z,l,U))
patch=[]
K=m.zeros(36,N)
diag=[]
for i,x in enumerate(xs):
    a=x if i in [0,3] else (x+xs[i-1])/2
    b=x if i in [2,5] else (x+xs[i+1])/2
    for k in range(6):
        K[6*i+k,node(i,k+1)]=1
        K[6*i+k,node(i,k)]=-1
        patch.append((a,b,c[k],c[k+1]))
        diag.append((al if i<=2 else cf)*(c[k+1]-c[k])/(b-a))
Ly=m.matrix([[mutual(p,q1) for q1 in patch] for p in patch])
assert m.norm(Ly-Ly.T)<q('1e-38') and min(v.real for v in diag)>0
T+=K.T*((m.diag(diag)+jw*Ly)**-1)*K
V=m.lu_solve(T,src)
assert m.norm(T*V-src)<q('1e-32') and m.norm(T-T.T)<q('1e-30')
def xt():
    v=[E-50*(E+V[b]-V[a])/z for a,b,E,z in ports]
    return [(v[k]+v[k+1])/(v[0]+v[1]) for k in (4,6)]
base=xt()
for i,(ids,A,B,Z,l,U) in enumerate(spans):
    vl,vr=[m.matrix([V[j] for j in row]) for row in ids]
    il,ir=A*vl+B*vr,B*vl+A*vr
    assert m.norm(U*m.matrix(list(vl)+list(il))-m.matrix(list(vr)+list(-ir)))<q('1e-30')
    k=0 if i==2 else 1
    wk=w[ids[0][k]%7]
    paper_result=(il[k]-ir[k])/(2*wk)
    correct_result=m.lu_solve(Z,vl-vr)[k]/(l*wk)
    ratio=paper_result/correct_result
    print('S2 coarse span, J_end, J_int, error %, phase deg',i,*[m.nstr(v,12) for v in
        [paper_result,correct_result,100*abs(ratio-1),m.degrees(m.arg(ratio))]])
    if i==1:assert abs(ratio-1)>q('0.003')
assert xt()==base
print('CM NE, FE',*[m.nstr(v,12) for v in base])
