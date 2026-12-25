"""II.D.1. Independent local tests, not simulations of assembled samples."""
from fractions import Fraction as Q
from itertools import product
from mpmath import mp as m

m.dps = 55
F = m.mpf
count = 0
for n in (1, 2, 3):
    for ws in product((1, 2, 5, 17), repeat=n):
        for gap in (Q(1, 2000), Q(1, 500), Q(1, 10**10)):
            assert gap > 0 and min(ws) > 0
            factors = [Q(sum(ws), w)/gap for w in ws]  # Delta Z / Zc
            assert sum(1/(gap*x) for x in factors) == 1
            assert all(gap*x*Q(w, sum(ws)) == 1 for x, w in zip(factors, ws))
            assert all(0*x == 0 for x in factors)
            count += 1
print('exact coefficient tests', count)
for R in [Q(1,20), Q(1,2)]:
    g, wf, tg = Q(2,1000), Q(5,1000), Q(15,10000)
    sigma = g/(R*wf*tg)
    assert g/(sigma*wf*tg) == R
    print('Fig 6b: Rdc, conductivity', R, sigma)
for excess, target in [('0.01882', '0.434'), ('0.03584', '0.827')]:
    rc = 4*50*(m.power(10,F(excess)/20)-1)
    s21 = 2*50/(2*50+rc/2)
    assert abs(-20*m.log10(s21)-F(excess)) < F('1e-50')
    assert abs(rc-F(target)) < F('0.0005')
    print('eq27', excess, m.nstr(rc,13))

def test(split, mhz):
    # Table III central bridge, varying only its internal subdivision.
    mm = F('.001')
    g, t, h, r = 2*mm, F('1.5')*mm, 4*mm, F('.55')*mm
    a,b,c = -F('2.5')*mm, F(split)*mm, F('2.5')*mm
    w = [b-a,c-b]
    assert min(w)>0 and g>0 and h>r and mhz>0
    pos = [(a+b)/2,(b+c)/2] + [F(v)*mm for v in ('-11.1','-8.9','8.9','11.1')]
    dist = [m.sqrt(y*y+(100+(h if i>=2 else 0))**2) for i,y in enumerate(pos)]
    def P(x):
        return x*x*(m.log(x)-F('1.5'))/2
    def H(x):
        return x*m.log(x*x+h*h)/2-x+h*m.atan(x/h)
    def avg(i,k):
        if i==k:
            return m.log(w[i])-F('1.5') if i<2 else m.log(r)
        if i>k:
            return avg(k,i)
        if i>=2:
            return m.log(abs(pos[i]-pos[k]))
        if k<2:
            return (P(c-a)-P(b-a)-P(c-b))/(w[0]*w[1])
        return (H((b,c)[i]-pos[k])-H((a,b)[i]-pos[k]))/w[i]
    mu = 4*m.pi*F('1e-7')
    eps = 1/(mu*299792458**2)
    om = 2*m.pi*mhz*10**6
    L = m.matrix([[mu/(2*m.pi)*(m.log(dist[i]*dist[k]/r)-avg(i,k))
                   for k in range(6)] for i in range(6)])
    lam,U = m.eigsy(L)
    assert min(lam)>0 and m.norm(L-L.T)<F('1e-49')
    root = U*m.diag([m.sqrt(v) for v in lam])*U.T
    D = m.diag([1/v for v in w]+[0]*4)
    e,B = m.eigsy(root**-1*D*root**-1)
    T = root*B
    Y = 1j*om*mu*eps*(L**-1)
    s = m.sqrt(1j*om*mu*24000000)
    zs = s*m.coth(s*t)/24000000
    assert zs.real > 0
    v = m.matrix([F('.5')]*2+[0]*4)
    def port(rc):
        assert rc >= 0
        d = zs+rc*(c-a)/g
        Z = 1j*om*L + d*D
        gam = [m.sqrt(1j*om*mu*eps*(1j*om+d*x)) for x in e]
        assert abs(m.det(Z)) > 0 and abs(m.det(T)) > 0
        assert max(abs(x*g) for x in gam)<1
        assert min(abs(m.sinh(x*g)) for x in gam)>0
        assert m.norm(Z*Y*T-T*m.diag([x*x for x in gam])) < F('1e-42')
        # Eq. 12-13 with V_R = -V_L
        il = Z**-1*T*m.diag([x*(m.coth(x*g)+m.csch(x*g)) for x in gam])*T**-1*v
        # Independent integration of [V,I]' between the banks.
        M = m.zeros(12)
        M[:6,6:] = -Z
        M[6:,:6] = -Y
        A = m.expm(M*g)
        il2 = m.lu_solve(A[:6,6:], -v-A[:6,:6]*v)
        assert m.norm(il-il2) < F('1e-42')
        assert m.norm(A[6:,:6]*v+A[6:,6:]*il2-il2) < F('1e-42')
        z = 1/(il[0]+il[1])
        assert z.real > 0
        return z
    z0,z1 = port(0),port(F('.5'))
    delta = z1-z0
    print('split (mm), MHz',split,mhz,'Z0, Z1, increment, residual (ohm)',
          *(m.nstr(z,15) for z in (z0,z1,delta,delta-F('.5'))))
    assert abs(delta-F('.5'))>F('1e-15')
for split in ('0','-1.5'):
    for mhz in (1,300):
        test(split,mhz)

