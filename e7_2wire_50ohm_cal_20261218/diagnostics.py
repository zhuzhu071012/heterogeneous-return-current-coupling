from compare import *
h=np.load(D/'stress.npz');p=np.load(D/'sigma_only.npz');Y=h['T'];L=list(h['labels']);F=p['indices']
A=np.load(D/'formal.npz')['S'][0];assert np.allclose(Y[0],take(A[1:]))
print('0.3 Thru1 Thru2 NEXT FEXT')
for c in range(3):
 print(cases[c+1],np.round(db(T[c+1,:,0]),3),np.round(db(Y[0,c,:,0]),3))
for i,label in enumerate(L):
 print(label,'300k',np.round(db(Y[i,:,:,0]),2).flatten(),'C2 Thru1',np.round(db(Y[i,0,0,[12,30,70]]),2))
extra=[('sigma5k',take(p['S'][0]),F),('sigma40k',take(p['S'][1]),F),('sigma16k5',Y[0][:,:,F],F)]
rows=[];pts=[]
for tag,y,I in [(k,v,np.arange(len(f))) for k,v in zip(L,Y)]+extra:
 for c in range(4):
  for t in range(4):
   x=y[c,t] if c!=3 else y[1,t]/y[2,t]
   q=Y[0,c,t,I] if c!=3 else Y[0,1,t,I]/Y[0,2,t,I]
   m=T[c+1,t,I] if c!=3 else T[2,t,I]/T[3,t,I]
   label=cases[c+1] if c!=3 else 'C3-C4'
   for band,J in bands(f[I]):
    r=x[J]/q[J]
    rows.append(dict(scenario=tag,case=label,path=names[t],band=band,n=J.sum(),mean_change_dB=db(r).mean(),max_abs_change_dB=abs(db(r)).max(),mean_abs_change_deg=abs(ph(r)).mean(),max_abs_change_deg=abs(ph(r)).max(),**stats(x[J],m[J])))
   for i,u in zip(I,x):pts.append(dict(scenario=tag,case=label,path=names[t],MHz=f[i],real=u.real,imag=u.imag))
csvout('sensitivity',rows);csvout('sensitivity_points',pts)
for c in ['C2','C3','C4','C3-C4']:
 print(c,[(r['scenario'],r['path'],round(r['mean_change_dB'],2),round(r['mean_abs_change_deg'],2)) for r in rows if r['case']==c and r['scenario'] in ['sigma5k','sigma40k','Rc_0.5ohm','Rc_20ohm','flange_10ohm','shield_1uH'] and r['path'] in ['NEXT','FEXT'] and r['band']=='45-150'])
u=h['open_C4']
for q in [u,A[3,:,:2,:2]]:
 print('C4 2 unused open / matched',[(r,abs(q[:,r,s]-S[3,0,:,r,s]).mean(),abs(db(q[:,r,s]/S[3,0,:,r,s])).mean()) for r,s in [(1,0),(0,0),(1,1)]])
fig,ax=plt.subplots(2,2,figsize=(12,7.5),sharex=True)
for t,z in enumerate(ax.flat):
 z.plot(f,db(T[1,t]),label='Measured',color='black',lw=2)
 for k,col in zip([0,11,12,13,14],['#154e90','#d39716','#00a596','#ca3061','#7451aa']):
  z.plot(f,db(Y[k,0,t]),label=L[k].replace('shield_','').replace('uH',' µH'),color=col,lw=1.35,ls='--' if k==0 else '-')
 z.set_title(names[t]);z.set_ylabel('Magnitude (dB)')
v.finish(fig,ax,'C2 | external return-path stress test','shield',True,'Fixed: no bypass. Other cases: 0.1 ohm plus indicated inductance across active shields only. High-frequency lumped extrapolation is illustrative.')
fig,ax=plt.subplots(3,2,figsize=(11,10),sharex=True)
for t in (2,3):
 for j,idx in enumerate([[0,1,2,3,4],[0,5,6,7,8],[]]):
  z=ax[j,t-2];z.plot(f,db(T[2,t]/T[3,t]),color='black',label='Measured' if j==0 else None)
  if j==2:
   for (tag,y,i),color in zip(extra,colors):
    z.plot(f[i],db(y[1,t]/y[2,t]),'.-',color=color,label=tag)
  else:
   for k,color in zip(idx,colors+['#8c7018']):
    z.plot(f,db(Y[k,1,t]/Y[k,2,t]),color=color,label=L[k] if j else L[k].replace('Rc_',''))
  if j:z.legend(ncol=2,fontsize=7)
  z.set_title(names[t]+' | '+['bridge resistance','both far flanges','CFRP conductivity'][j]);z.set_ylabel('C3 minus C4 (dB)')
v.finish(fig,ax,'Single-factor tests | topology contrast','contacts',True,'Separate forward scenarios, never used to correct a measurement. Conductivity plot uses the specified subset of the frequency grid.')
# Measure equivalent mismatch-free series loss scale, not a contact extraction
eq=[]
for c in [2,3]:
 for t in [0,1]:
  loss=db(T[0,t]/T[c,t])
  for band,I in bands(f):
   eq.append(dict(case=cases[c],path=names[t],band=band,extra_mean_dB=loss[I].mean(),extra_median_dB=np.median(loss[I]),mean_dB_equiv_ohm=100*(10**(loss[I].mean()/20)-1),first_point_equiv_ohm=100*(10**(loss[I][0]/20)-1)))
csvout('loss_scale',eq)
