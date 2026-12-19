"""Independent E7 adapter. No measured network samples loaded by the solver."""
import os,sys,time
for k in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
from gate import *
from scipy import linalg as la
sys.path.insert(0,str(B))
from tc_dg_mtl import build_section_lc, partial_inductance_y_patches,sheet_surface_impedance,terminal_admittance_mtl,MU0
cad=json.loads((D/'cad.json').read_text())
fy=np.array(cad['FASTENER_Y'])*1e-3
bridges=[None,[],fy[[0,3]],fy[[1,2]]]
variants=['TC-DG-MTL','Legacy_DG','Zs_only']
al=2e7;cf=16500.
class Bench:
 def __init__(self,ng=48,n=8):
  self.ng=ng
  self.h=.006;self.r=.0005; self.t=.0015
  self.w=cad['W_PLATE']*.001/ng
  self.y=(np.arange(ng)+.5-ng/2)*self.w
  self.wire=np.array(cad['SMA_Y'])*.001
  self.pin=MU0*self.h/(2*np.pi)*(np.log(2*self.h/.000635)-1)
  s=(1-np.cos(np.linspace(0,np.pi,n+1)))/2
  self.x=np.r_[0,.02+.099*s,.121+.099*s,.24]
  self.M=len(self.x);self.sl=n+1
  self.A=np.arange(self.M*ng).reshape(self.M,ng)
  self.W=self.M*ng+np.arange(2*(self.M-2)).reshape(-1,2)
  self.N=self.M*ng+self.W.size
  self.ids=[a if m in (0,self.M-1) else np.r_[self.W[m-1],a] for m,a in enumerate(self.A)]
  self.geom={}
  self.bids=[]
  for i,locs in enumerate(bridges):
   ix=np.arange(ng) if i==0 else np.flatnonzero(np.any([abs(self.y-y)<.0025-1e-10 for y in locs],axis=0)) if len(locs) else np.array([],int)
   assert i<2 or np.isclose(self.w*len(ix),.01)
   self.bids.append(ix)
   self.geom[i]=build_section_lc(self.wire,self.h,self.r,self.y[ix],self.w,True)
  self.geom[-1]=build_section_lc(self.wire,self.h,self.r,self.y,self.w,False)
  self.dx={};self.L={}
  for cut in [True,False]:
   l=np.r_[0,np.diff(self.x)]/2;r=np.r_[np.diff(self.x),0]/2
   if cut:r[self.sl]=0;l[self.sl+1]=0
   dx=l+r;xc=self.x+(r-l)/2
   assert np.isclose(dx.sum(),.238 if cut else .24)
   self.dx[cut]=dx
   xy=np.c_[np.repeat(xc,ng-1),np.tile((self.y[:-1]+self.y[1:])/2,self.M)]
   wh=np.c_[np.repeat(dx,ng-1),np.full(len(xy),self.w)]
   self.L[cut]=partial_inductance_y_patches(xy,wh)
  self.wid=self.W[[0,-1]].T.ravel()
  self.groups=[self.A[m,abs(self.y-y)<.0025-1e-10] for y in self.wire for m in (1,self.M-2)]
  self.gid=np.array([g[0] for g in self.groups])
  assert all(np.isclose(len(g)*self.w,.005) for g in self.groups)
  self.keep=np.r_[self.wid,self.gid,self.ids[self.sl],self.ids[self.sl+1]]
  self.rest=np.setdiff1d(np.arange(self.N),np.r_[self.keep,np.concatenate([g[1:] for g in self.groups])])
 def base(self,f,sigma,kind=0):
  # Remove the centre span for reuse. Exact equipotential 5 mm flange tap by node identification.
  w=2*np.pi*f;ng=self.ng;cut=sigma!=al
  zl,zr=[sheet_surface_impedance(f,k,self.t,False) for k in [al,sigma]]
  K=np.zeros((self.N,self.N),complex)
  span={}
  for m,dx in enumerate(np.diff(self.x)):
   if m==self.sl:continue
   g=-1 if m in (0,self.M-2) else 0
   z=zl if m<self.sl else zr
   key=(g,z,dx)
   if key not in span:
    L,C=self.geom[g]; Z=1j*w*L
    Z[np.diag_indices(len(Z))]+=np.r_[np.zeros(len(Z)-ng),np.full(ng,z/self.w)]
    span[key]=terminal_admittance_mtl(Z,1j*w*C,dx)
   i=np.r_[self.A[m],self.A[m+1]] if g==-1 else np.r_[self.ids[m],self.ids[m+1]]
   K[np.ix_(i,i)]+=span[key]
  if kind==1:
   for j in [0,-1]:
    i=self.A[j];K[np.ix_(i,i)]+=(np.eye(ng)-1/ng)*1e3
  else:
   zm=np.where(np.arange(self.M)<=self.sl,zl,zr)
   zz=np.repeat(zm*self.w/self.dx[cut],ng-1)
   a=self.A[:,:-1].ravel();b=a+1
   if kind==2:
    g=1/zz; K[a,a]+=g;K[b,b]+=g;K[a,b]-=g;K[b,a]-=g
   else:
    Z=np.asfortranarray(1j*w*self.L[cut]);Z[np.diag_indices(len(Z))]+=zz
    G=la.inv(Z,overwrite_a=True,check_finite=False)
    # A.T @ inv(Z) @ A, in the same branch order as L.
    P=np.zeros((self.M*ng,len(a)),complex)
    P[a]-=G;P[b]+=G
    K[:len(P),a]-=P;K[:len(P),b]+=P
    del P,G,Z
  for group in self.groups:
   for j in group[1:]:
    K[group[0],:]+=K[j,:];K[:,group[0]]+=K[:,j]
  I=self.keep;J=self.rest
  A=K[np.ix_(J,J)];d=1/np.sqrt(abs(A.diagonal()))
  A*=d[:,None];A*=d
  rhs=K[np.ix_(J,I)]*d[:,None]
  x=la.lu_solve(la.lu_factor(A.T.copy(order='C').T,overwrite_a=True,check_finite=False),rhs,check_finite=False)
  return K[np.ix_(I,I)]-(K[np.ix_(I,J)]*d)@x
 def solve(self,K,f,c,rc=0,fl=0,shield=None,cgap=0):
  w=2*np.pi*f;M=K.copy();L,C=self.geom[c];Z=1j*w*L
  ix=self.bids[c]
  if len(ix):
   p=np.arange(len(ix))+2
   Z[p,p]+=sheet_surface_impedance(f,al,self.t,False)/self.w+rc*.005/self.w/.002
  j=np.r_[0,1,ix+2]+8;k=j+self.ng+2
  i=np.r_[j,k];M[np.ix_(i,i)]+=terminal_admittance_mtl(Z,1j*w*C,.002)
  if cgap:
   a=np.arange(self.ng)+10;b=a+self.ng+2
   y=1j*w*cgap/self.ng;M[a,a]+=y;M[b,b]+=y;M[a,b]-=y;M[b,a]-=y
  if shield:
   a,b,z=shield
   M[4+a,4+a]+=1/z;M[4+b,4+b]+=1/z;M[4+a,4+b]-=1/z;M[4+b,4+a]-=1/z
  # Matched wave drive. Unit Thevenin excitations on all four columns. 
  U=np.zeros((len(M),4));U[:4]=np.eye(4);U[4:8]=-np.eye(4)
  y=1/(50+1j*w*self.pin+np.array([0,fl,0,fl]))
  M[:8,:8]+=(U[:8]*y)@U[:8].T
  d=1/np.sqrt(abs(M.diagonal()));X=d[:,None]*la.solve(d[:,None]*M*d,d[:,None]*U*y,check_finite=False)
  return np.eye(4)-100*y[:,None]*(np.eye(4)-U.T@X)

def run():
 assert (D/'contrasts.csv').exists()
 fs=np.load(D/'measured.npz')['f_Hz']
 t=time.time();b=Bench()
 out=np.empty((3,4,len(fs),4,4),complex)
 print('initialized',b.M,b.bids,b.pin,time.time()-t,flush=True)
 import concurrent.futures as cfut
 def point(j):
  f=fs[j]
  for k in range(3):
   for sig,cs in [(al,[0]),(cf,[1,2,3])]:
    K=b.base(f,sig,k)
    if k==0 and sig==cf:np.save(D/'cache'/f'cut{j}.npy',K)
    for c in cs:out[k,c,j]=b.solve(K,f,c)
  if j%10==0:print(j,round(time.time()-t,2),abs(out[:,:,j]-out[:,:,j].swapaxes(-1,-2)).max(),np.linalg.svd(out[:,:,j],compute_uv=False).max(),flush=True)
 (D/'cache').mkdir(exist_ok=True)
 with cfut.ThreadPoolExecutor(2) as pool:list(pool.map(point,range(len(fs))))
 assert np.isfinite(out).all()
 np.savez(D/'formal.npz',S=out,f_Hz=fs,variant=variants)
 print('done',time.time()-t,flush=True)
 # Separate material sweep on a predeclared subsample + measured band endpoints
 js=np.unique(np.r_[np.arange(0,len(fs),10),1,6,7,12,16,29,30,70,99,100,101,150,200]).astype(int)
 alt=np.empty((2,3,len(js),4,4),complex)
 def material(j):
  for l,sig in enumerate([5000.,40000.]):
   f=fs[js[j]];K=b.base(f,sig)
   for c in (1,2,3):alt[l,c-1,j]=b.solve(K,f,c)
 with cfut.ThreadPoolExecutor(2) as pool:list(pool.map(material,range(len(js))))
 np.savez(D/'sigma_only.npz',S=alt,indices=js,f_Hz=fs[js])
 print('sigma done',time.time()-t,flush=True)
if __name__=='__main__':run()
