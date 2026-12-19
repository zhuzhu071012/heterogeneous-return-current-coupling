from gate import *
import skrf as rf
import csv
with (D/'metadata.csv').open(encoding='utf-8-sig') as fo:md=list(csv.DictReader(fo))
a=np.load(D/'measured.npz');b=np.load(D/'formal.npz')
e=[]
for row in md:
 n=rf.Network(str(SRC/row['file']))
 assert np.array_equal(n.f,a['f_Hz']) and (n.z0==50).all()
 e.append(float(np.max(abs(n.s-a['S'][cases.index(row['case']),names.index(row['path'])]))))
t=[]
for k,var in enumerate(b['variant']):
 for c,case in enumerate(cases):
  n=rf.Network(str(D/'s4p'/(var+'_'+case+'.s4p')))
  assert np.array_equal(n.f,a['f_Hz']) and (n.z0==50).all()
  t.append(float(np.max(abs(n.s-b['S'][k,c]))))
assert len(e)==16 and len(t)==12 and max(e+t)<1e-12
out={'scikit_rf':rf.__version__,'s2p_max_abs':max(e),'s4p_max_abs':max(t),'s2p_files':len(e),'s4p_files':len(t)}
print(out)
(D/'touchstone_check.json').write_text(json.dumps(out,indent=2))
S=a['S'];f=a['f_Hz']/1e6
d=S[:,:2];q=(abs(d)**2).sum(axis=-2).max(axis=-1)
print((q>1).sum(),q.max(),np.max(db(S[:,:,:,1,0])))
print('C2 18,105',db(S[1,0,[12,70],1,0]),db(np.load(D/'stress.npz')['T'][11:,0,0][:,[12,70]]))
print('C3 Thru2 at 151.6485',db(S[2,1,101]),ph(S[2,1,101,1,0]/S[2,1,101,0,1]))
for c in [0,1,2,3]:
 for j in range(2):
  x=db(S[c,j,:,1,0])
  print(c+1,j+1,round(x.min(),3),f[x.argmin()],np.round(db(S[c,j,0]).flatten(),2),np.round(db(S[c,j,-1]).flatten(),2))
I=(f>=45)&(f<150)
for j in (2,3):
 r=db(S[2,j]/S[3,j])
 print(j,r[I,0,1].mean(),abs(r[I,0,1]-r[I,1,0]).max(),f[r[:,1,0]<0])
assert fingerprint()==json.loads((D/'inputs.json').read_text())
