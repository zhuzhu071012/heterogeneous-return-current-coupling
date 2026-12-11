"""Symbolic identities only. No electromagnetic numerical solve or parameter fit."""
from pathlib import Path
import json,hashlib
import sympy as s
P=Path(__file__).resolve().parent
q0,q1,q2,T,C=s.symbols('q0 q1 q2 T C',nonzero=True)
y0,y1,y2=q0/C,q1/C,q2/C
yin=y1*(y2+y1*T)/(y1+y2*T)
A=q1*(q2+q1*T)/(q1+q2*T)
r=(q0-A)/(q0+A)
checks={}
def check(name,expr):
    v=s.simplify(expr.rewrite(s.exp));checks[name]=bool(v==0);assert v==0,(name,v)
check('TE_input_admittance_to_surface_derivative',C*yin-A)
check('GI_reflection_difference_integrand',(r+1)/(2*q0)-1/(q0+A))
asym=s.symbols('A',positive=True)
check('PEC_tangential_reflection_limit',s.limit((q0-asym)/(q0+asym),asym,s.oo)+1)
check('matched_media_reflection_zero',r.subs({q1:q0,q2:q0}))
u=s.symbols('u')
check('stable_tanh_exponential_identity',s.tanh(u)-(1-s.exp(-2*u))/(1+s.exp(-2*u)))
q,xi=s.symbols('q xi',nonzero=True)
kappa=(q*q-xi*xi)/C
ex=s.Matrix([1,0,0]);ey=s.Matrix([0,1,0]);ez=s.Matrix([0,0,1])
ep=ex+s.I*xi/q*ez;em=ex-s.I*xi/q*ez
v=s.Matrix([s.I*xi,0,-q]);direct=C/(2*q)*(s.eye(3)+v*v.T/(xi*xi-q*q))
refPEC=-C/(2*q)*(ey*ey.T)-q/(2*kappa)*(ep*em.T)
for i in range(3):
    for j in range(3):check(f'PEC_full_dyadic_image_{i}{j}',refPEC[i,j]-(direct*s.diag(-1,-1,1))[i,j])
rte,rtm=s.symbols('rte rtm')
ref=C/(2*q)*rte*(ey*ey.T)+q/(2*kappa)*rtm*(ep*em.T)
for i in range(3):
    for j in range(3):check(f'spectral_reciprocity_{i}{j}',ref[i,j]-ref.subs(xi,-xi)[j,i])
a,b,c,R,E=s.symbols('a b c R E',nonzero=True)
x,y=s.symbols('x y')
sol=s.solve([(a+R)*x+b*y-E,b*x+c*y],[x,y])
check('loaded_block_elimination',sol[x]-E/(a+R-b*b/c))
sig,eps=s.symbols('sigma epsilon_contrast_omega',positive=True,real=True)
check('passive_material_inverse_realpart',s.re(1/(sig+s.I*eps))-sig/(sig*sig+eps*eps))
u,v,w=s.symbols('u v w',nonzero=True)
nonadd=s.factor((a+u)-(b+v)**2/(c+w)-(a-b*b/c)-(u-v*v/w))
assert nonadd!=0
out=dict(scope='Formal symbolic algebra only; no new field solve or validation of junction discretization/singular quadrature/Sommerfeld contour',all_symbolic_checks_passed=all(checks.values()),checks=checks,Schur_nonadditivity_expression=str(nonadd),sympy_version=s.__version__)
(P/'symbolic_checks.json').write_text(json.dumps(out,indent=2),encoding='utf8')
print(json.dumps(out,indent=2))
