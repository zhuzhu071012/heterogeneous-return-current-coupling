from model import *
def take(x):
 return np.stack([x[...,j,i] for i,j in pairs],axis=-2)
def main():
 base=np.load(D/'formal.npz');F=base['f_Hz'];A=base['S'][0];assert F.size==201
 b=Bench()
 labels=['fixed']+[f'Rc_{r}ohm' for r in [.05,.5,5,20]]+[f'flange_{r}ohm' for r in [.1,1,10,30]]+['gap_1pF','gap_10pF']+[f'shield_{r}uH' for r in [.1,1,3,10]]
 z=np.zeros((len(labels),3,4,len(F)),complex)
 z[0]=take(A[1:])
 op=np.empty((len(F),2,2),complex)
 for j,f in enumerate(F):
  K=np.load(D/'cache'/f'cut{j}.npy')
  for c in (1,2,3):
   for i,r in enumerate([.05,.5,5,20],1):
    z[i,c-1,:,j]=take(b.solve(K,f,c,rc=r)[None])[:,0] if c!=1 else z[0,c-1,:,j]
   for i,r in enumerate([.1,1,10,30],5):
    z[i,c-1,:,j]=take(b.solve(K,f,c,fl=r)[None])[:,0]
   for i,r in enumerate([1,10],9):
    z[i,c-1,:,j]=take(b.solve(K,f,c,cgap=r*1e-12)[None])[:,0]
   for i,L in enumerate([.1,1,3,10],11):
    for k,(a,d) in enumerate(pairs):
     sh=(a,d,.1+2j*np.pi*f*L*1e-6)
     z[i,c-1,k,j]=b.solve(K,f,c,shield=sh)[d,a]
  s=A[3,j]
  op[j]=s[:2,:2]+s[:2,2:]@la.solve(np.eye(2)-s[2:,2:],s[2:,:2])
  if j%30==0:print(j,flush=True)
 np.savez(D/'stress.npz',T=z,f_Hz=F,labels=labels,open_C4=op)
if __name__=='__main__':main()
