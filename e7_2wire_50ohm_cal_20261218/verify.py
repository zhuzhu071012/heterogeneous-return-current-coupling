from model import *

import importlib.util
spec=importlib.util.spec_from_file_location("pilot2",pilot);p=importlib.util.module_from_spec(spec);spec.loader.exec_module(p)
A=np.load(D/'formal.npz');F=A['f_Hz'];a=A['S'];ref=np.load(D/'measured.npz')
assert np.array_equal(F,ref['f_Hz']) and json.load(open(D/'inputs.json'))==fingerprint()
b=Bench();rows=[]
for i,tag in enumerate(variants):
 m=p.TwoWireSeamTCDGModel(wire_h=.006,include_transverse=i!=1,include_Ly=False)
 m.include_Ly=(i==0)
 m.bridge_indices=lambda case:b.bids[cases.index(case)]
 for c in range(4):
  m.dx_eff=b.dx[c!=0]
  m.Ly=b.L[c!=0]
  for j in ([0,30,70,100,200] if i==0 else [0,100,200]):
   Z=m.solve_z4('continuous' if not c else cases[c],F[j],sig_R=cf if c else al)
   for r,(h,k) in enumerate(pairs):
    s=p.z4_to_s2_terminated(Z,(h,k),Y_unused=.02)
    u=a[i,c,j][np.ix_([h,k],[h,k])]
    rows.append(dict(variant=tag,case=cases[c],path=names[r],MHz=F[j]/1e6,max_abs=abs(s-u).max(),delta_dB=db(s[1,0]/u[1,0]),delta_deg=ph(s[1,0]/u[1,0])))
csvout('pilot_check',rows)
print('pilot',max(x['max_abs'] for x in rows),max(abs(x['delta_dB']) for x in rows),max(abs(x['delta_deg']) for x in rows))
j=np.array([0,30,70,100,200]);q=Bench(n=12)
rows=[]
for i in j:
 for sig,cs in [(cf,[1,2,3]),(al,[0])]:
  K=q.base(F[i],sig)
  for c in cs:
   z=q.solve(K,F[i],c)
   for t,(u,w) in enumerate(pairs):
    e=z[w,u]/a[0,c,i,w,u]
    rows.append(dict(case=cases[c],path=names[t],MHz=F[i]/1e6,M28_minus_M20_dB=db(e),phase_deg=ph(e)))
csvout('grid_check',rows)
print('grid',max(abs(x['M28_minus_M20_dB']) for x in rows),max(abs(x['phase_deg']) for x in rows))
for i in range(3):
 for c in range(4):
  m=np.fromstring(' '.join((D/'s4p'/(variants[i]+'_'+cases[c]+'.s4p')).read_text().splitlines()[2:]),sep=' ').reshape(-1,33)
  assert np.array_equal(m[:,0],F) and np.max(abs((m[:,1::2]+1j*m[:,2::2]).reshape(-1,4,4)-a[i,c]))<1e-12
print('raw hashes OK, 12 s4p round trips passed')

