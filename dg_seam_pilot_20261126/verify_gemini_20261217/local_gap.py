exec(open('verify_operators.py',encoding='utf-8-sig').read().split('rows=[]')[0])
rows=[]
for s in ('edge2','center1'):
 b=p.TopDownReductionBench(ng=48,n_sub_half=8,seam_type=s)
 all_cut=b.C_3D_nocross.copy()
 mask=b.cross_plate_mask
 left=np.flatnonzero(mask[mask.nonzero()[1][0]])
 right=np.flatnonzero(mask[left[0]])
 assert len(left)==len(right)==480 and left[-1]<right[0]
 for n in [1,2,4,10]:
  a=b.C_3D.copy()
  pairs=np.ix_(left[-48*n:],right[:48*n])
  cut=np.zeros_like(a)
  cut[pairs]=a[pairs]
  cut=cut+cut.T
  a-=cut
  a[np.diag_indices_from(a)]+=cut.sum(axis=1)
  if n==10: assert np.allclose(a,all_cut,atol=1e-26)
  b.C_3D_nocross=a
  for f in [1,10,30,100,200,300]:
   o=pd.read_csv(D/'operator_check.csv',float_precision='round_trip')
   u=o[(o['case']==s)&(o.f_MHz==f)&(o.stage=='R0')]
   z=np.array(b.solve_variant(f*1e6,'R1_gap'))/(u.re.to_numpy()+1j*u.im.to_numpy())
   for port,q in zip(u.port,z):rows.append((s,n,f,port,20*np.log10(abs(q)),np.angle(q,deg=True)))
  print(s,n,rows[-2:],flush=True)
pd.DataFrame(rows,columns='case depth f_MHz port dB deg'.split()).to_csv(D/'local_gap.csv',index=False)

