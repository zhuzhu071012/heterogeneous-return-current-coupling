"""Server-only, unfitted finite-radius and terminal-inductance diagnostics.

exp(+jwt). This is an engineering hypothesis, not a reproduced paper formula.
All four physical differential ports retain their 100-ohm source/load values.
"""
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'): os.environ[k]='1'
from pathlib import Path
import sys, json, platform, shutil, hashlib, time
import numpy as np
from scipy import linalg
from scipy.constants import epsilon_0,mu_0
from scipy.integrate import quad
P=Path(__file__).resolve().parent
OLD=Path('F:/CodexResearch/rotgerink_paper_10ghz_20261115')

def free_fourier(xy,r,order=8,er=2.5):
    """Net-neutral circular surface-charge solution, conductor4 as voltage reference.

    Add an unknown common potential, enforce sum(q0)=0. Circumferential
    harmonics have analytic self terms, independent holdout angles test BCs.
    The three reference-conductor currents, not a pseudoinverse, define C/L.
    """
    n=len(xy);m=2*order+1;c=xy[:,0]+1j*xy[:,1]
    def mat(points):
        d=points[:,None]-c[None,:];a=np.empty((len(points),n,m))
        a[:,:,0]=-np.log(abs(d))
        for k in range(1,order+1):
            z=(r[None,:]/d)**k
            a[:,:,2*k-1]=z.real/(2*k);a[:,:,2*k]=-z.imag/(2*k)
        return a.reshape(len(points),n*m)
    theta=np.arange(m)*2*np.pi/m
    pts=(c[:,None]+r[:,None]*np.exp(1j*theta)).ravel()
    B=mat(pts);constraint=np.zeros(n*m);constraint[::m]=1
    A=np.block([[B,np.ones((n*m,1))],[constraint[None,:],np.zeros((1,1))]])
    target=np.vstack([np.repeat(np.eye(n)[:,:n-1],m,axis=0),np.zeros((1,n-1))])
    sol=linalg.solve(A,target);Q=sol[:n*m: m]*2*np.pi*epsilon_0*er
    C=Q[:n-1];L=mu_0*epsilon_0*er*linalg.inv(C)
    t=(np.arange(4*m)+.371)*2*np.pi/(4*m)
    held=(c[:,None]+r[:,None]*np.exp(1j*t)).ravel()
    residual=mat(held)@sol[:-1]+sol[-1]-np.repeat(np.eye(n)[:,:n-1],len(t),axis=0)
    return L,C,dict(order=order,holdout_V=float(abs(residual).max()),
        symmetry=float(linalg.norm(C-C.T)/linalg.norm(C)),net_charge=float(abs(Q.sum(axis=0)).max()))

def bridge_matrix(length=.0022,radius=.000055,separation=.020,line_length=1.8,height=.004,plane=False):
    """Neumann partial L, uniform straight bridge current, all orientations -y.

    Self is softened by the actual wire radius; external self approximation.
    Mutual uses distinct finite segments. No fitted terminal inductance.
    For a PEC plane, subtract the anti-parallel image contribution.
    """
    centers=[(0,-separation/2),(line_length,-separation/2),(0,separation/2),(line_length,separation/2)]
    def integ(dx,dy,dz):
        # Reduce the double integral to triangular-weight convolution.
        rho=np.hypot(dx,dz)
        return quad(lambda u:(length-abs(u))/np.sqrt(rho*rho+(dy+u)**2),-length,length,
                    points=[0.],epsabs=1e-14,epsrel=1e-10)[0]
    L=np.empty((4,4))
    for i,(x,y) in enumerate(centers):
        for j,(xx,yy) in enumerate(centers):
            v=(2*(length*np.arcsinh(length/radius)-np.hypot(length,radius)+radius)
               if i==j else integ(x-xx,y-yy,0))
            if plane:v-=integ(x-xx,y-yy,2*height)
            L[i,j]=mu_0/(4*np.pi)*v
    return L

def solve_ports(Z,Y,length,Lb,f,reference4=False):
    """Midpoint exponential with explicit four-branch terminal network.

    v_line = e + (100 I + jw Lb) j, j outward from line into bridge/load.
    The observed resistor/source-gap voltages are e+100j, not v_line.
    """
    n=len(Z);R=100.;Bn=np.zeros((n,4));Bf=np.zeros((n,4))
    b1=np.array([-1.,1.,0.]) if reference4 else np.array([-1.,1.,0.,0.])
    b2=np.array([0.,0.,-1.]) if reference4 else np.array([0.,0.,-1.,1.])
    Bn[:,0]=b1;Bn[:,2]=b2;Bf[:,1]=b1;Bf[:,3]=b2
    zero=np.zeros_like(Z)
    T=linalg.expm(np.block([[zero,Z/R],[R*Y,zero]])*length/2)
    a,b,c,d=T[:n,:n],T[:n,n:],T[n:,:n],T[n:,n:]
    Zb=R*np.eye(4)+1j*2*np.pi*f*Lb
    A=np.block([[c,d,Bn],[-c,d,-Bf],[(Bn+Bf).T@a,(Bn-Bf).T@b,-Zb/R]])
    src=np.r_[np.zeros(2*n),1.,0.,0.,0.]
    rowscale=np.max(abs(A),axis=1);aa=A/rowscale[:,None]
    colscale=np.max(abs(aa),axis=0)
    x=linalg.solve(aa/colscale[None,:],src/rowscale)/colscale
    j=x[-4:]/R;ports=np.array([1.,0.,0.,0.])+R*j
    return dict(NEXT=ports[2]/ports[0],FEXT=ports[3]/ports[0],
        S11=2*ports[0]-1,S21=2*ports[1],S31=2*ports[2],S41=2*ports[3],
        ports=ports,branch_current_A=j,residual=float(linalg.norm(A@x-src)))

def main():
    assert platform.node().upper()=='DESKTOP-730NDTB'
    assert not (P/'corrections_done.json').exists()
    out=P/'mtl';out.mkdir(exist_ok=False)
    deps=P/'dependencies';deps.mkdir(exist_ok=True)
    for name in ('run_validation.py','baseline.py','gi_source.py','config.json'):
        shutil.copy2(OLD/'dependencies'/name,deps/name)
    sys.path.insert(0,str(deps));import run_validation as rv
    import electrostatics as es
    cfg=json.loads((deps/'config.json').read_text(encoding='utf-8-sig'))
    xy,r=rv.old.geometry(cfg,0);f=np.geomspace(1e5,1e10,200)
    # old xy convention is (horizontal, height); free Fourier is rotationally invariant.
    checks={};free=[];pec=[]
    for order in (4,8,12):
        ll,cc,dd=free_fourier(xy,r,order);free.append((ll,cc));checks['free_'+str(order)]=dd
        d=es.extract_section(xy[:,::-1],r,order,2.5,'pec_lossless');pec.append((d['L'],d['C']));checks['pec_'+str(order)]=d['diagnostics']
    checks['free_C_8_vs12']=float(linalg.norm(free[1][1]-free[2][1])/linalg.norm(free[2][1]))
    checks['pec_C_8_vs12']=float(linalg.norm(pec[1][1]-pec[2][1])/linalg.norm(pec[2][1]))
    # Isolated pair analytic finite-radius check: Zdiff=eta/pi acosh(s/2a).
    ll,cc,dd=free_fourier(xy[:2],r[:2],12)
    exact=np.sqrt(mu_0/(epsilon_0*2.5))/np.pi*np.arccosh(.0022/(2*.00055))
    checks['isolated_pair']={'analytic_Zdiff_ohm':float(exact),'Fourier_Zdiff_ohm':float(np.sqrt(ll[0,0]/cc[0,0])),
      'log_Zdiff_ohm':float(np.sqrt(mu_0/(epsilon_0*2.5))/np.pi*np.log(.0022/.00055))}
    Lbf=bridge_matrix();Lbp=bridge_matrix(plane=True)
    np.savez(out/'sections.npz',free_L=free[-1][0],free_C=free[-1][1],pec_L=pec[-1][0],pec_C=pec[-1][1],bridge_free_H=Lbf,bridge_PECimage_H=Lbp)
    checks['bridge_free_nH']= (Lbf*1e9).tolist();checks['bridge_PECimage_nH']=(Lbp*1e9).tolist()
    results={};tic=time.time();zero=np.zeros((4,4))
    for kind in ('free','gi'):
        for section in ('log','finite'):
            for term in ('ideal','self','full'):
                results[f'{kind}_{section}_{term}']={k:[] for k in ('NEXT','FEXT','S11','S21','S31','S41','ports','branch_current_A','residual')}
        for idx,ff in enumerate(f):
            zold,yold=rv.matrices(cfg,kind,0,float(ff));omega=2*np.pi*ff
            if kind=='free':ln,cn=free[-1];zn=1j*omega*ln;yn=1j*omega*cn;lb=Lbf
            else:
                ln,cn=pec[-1];lo,co=rv.old.pec_lc(cfg)
                zn=zold+1j*omega*(ln-lo);yn=1j*omega*cn;lb=Lbp
            for section,z,y in [('log',zold,yold),('finite',zn,yn)]:
                for term,bl in [('ideal',zero),('self',np.diag(np.diag(lb))),('full',lb)]:
                    a=solve_ports(z,y,cfg['length_m'],bl,ff,kind=='free' and section=='finite')
                    for k in a:results[f'{kind}_{section}_{term}'][k].append(a[k])
                    if section=='log' and term=='ideal' and idx in (0,100,199):
                        ref,_=rv.solve_parity(z,y,cfg,0);obs=rv.observables(ref,0)
                        checks[kind+'_zero_bridge_'+str(idx)]={k:float(abs(a[k]-obs[k])) for k in ('NEXT','FEXT')}
            if idx%50==0:print('MTL',kind,idx,flush=True)
    for name,values in results.items():np.savez_compressed(out/(name+'.npz'),f_Hz=f,**{k:np.array(v) for k,v in values.items()})
    checks['seconds']=time.time()-tic
    checks['sources_sha256']={x.name:hashlib.sha256(x.read_bytes()).hexdigest() for x in deps.iterdir() if x.is_file()}
    (P/'corrections_done.json').write_text(json.dumps(checks,indent=2))
    print('DONE',json.dumps(checks),flush=True)
if __name__=='__main__':main()
