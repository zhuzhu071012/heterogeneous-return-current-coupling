from plots import *
# Column and reciprocal row bounds for passive four-port if hookups were interchangeable.
R=[];summary=[]
fig,ax=plt.subplots(2,2,figsize=(11,7.6),sharex=True)
for c in range(4):
 for rev in (False,True):
  y=S[c,[0,2,3],:,0 if rev else 1,1 if rev else 0]
  bare=np.sum(abs(y)**2,axis=0)
  refl=abs(S[c,[0,2,3],:,0,0])**2
  lower=bare+refl.min(0)
  upper=bare+refl.max(0)
  for j,t in enumerate(f):
   R.append(dict(case=cases[c],direction='row' if rev else 'col',MHz=t,bare=bare[j],least_reflection=lower[j],largest_reflection=upper[j]))
  for band,I in bands(f):
   summary.append(dict(case=cases[c],direction='row' if rev else 'col',band=band,n=I.sum(),bare_violations=(bare[I]>1).sum(),peak_bare=bare[I].max(),MHz=f[I][np.argmax(bare[I])],with_min_reflection_violations=(lower[I]>1).sum(),peak_with_minimum=lower[I].max()))
  z=ax.flat[c]
  z.plot(f,bare,label='Reverse row' if rev else 'Forward column',color=colors[int(rev)],ls='--' if rev else '-')
  z.set_title(cases[c]);z.set_ylabel('Sum of transmitted powers')
  z.axhline(1,lw=.7,color='black')
v=finish(fig,ax,'Can the three paths share a passive four-port?','power_bound',True,'Thru1, NEXT and FEXT only. Reflected power omitted. A sum above one is incompatible with a common passive network at face value.')
csvout('power_bound',summary);csvout('power_points',R)
for x in summary:
 if x['band']=='all':print(x)
for c in [0,1,2,3]:
 print(cases[c],np.round(np.sum(abs(T[c,[0,2,3]])**2,axis=0)[[0,1,6,30,70,100,200]],5))
for u in [29,30,31]:
 print(f[u],np.linalg.svd(S[:,:2,u],compute_uv=False)[:,:,0].flatten())
