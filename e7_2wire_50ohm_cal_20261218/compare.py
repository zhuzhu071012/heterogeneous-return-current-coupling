from model import *
import plots as v
from plots import f,S,T,colors,shade,risk,delta,plt,PdfPages
from stress import take
def corr(x,y):
 return np.corrcoef(x,y)[0,1] if min(np.std(x),np.std(y))>1e-10 else np.nan
def stats(q,p):
 # q prediction, p measurement. All phase errors use principal ratio; only shape correlation uses unwrapping.
 e=db(q)-db(p);a=ph(q/p);z=q-p
 return dict(meas_dB=db(p).mean(),sim_dB=db(q).mean(),bias_dB=e.mean(),mae_dB=abs(e).mean(),rmse_dB=np.sqrt(np.mean(e**2)),max_dB=abs(e).max(),r_dB=corr(db(p),db(q)),mae_deg=abs(a).mean(),rmse_deg=np.sqrt(np.mean(a*a)),max_deg=abs(a).max(),r_phase=corr(np.unwrap(np.angle(q)),np.unwrap(np.angle(p))),complex_mae=abs(z).mean(),complex_rmse=np.sqrt(np.mean(abs(z)**2)),rel_l2=np.linalg.norm(z)/np.linalg.norm(p),coherence=abs(np.vdot(p,q))/(np.linalg.norm(p)*np.linalg.norm(q)))
def curves(q,p,label,path,kind,store,flag):
 for band,I in bands(f):
  for k,y in enumerate(q):
   store.append(dict(case=label,path=path,entry=kind,band=band,n=I.sum(),screened_count=flag[I].sum(),variant=variants[k],**stats(y[I],p[I])))
def formal():
 a=np.load(D/'formal.npz');assert np.array_equal(a['f_Hz'],np.load(D/'measured.npz')['f_Hz'])
 X=a['S'];assert X.shape==(3,4,201,4,4)
 A=take(X)
 g=[];allg=[];metrics=[];rat=[]
 for k,y in enumerate(X):
  for c,u in enumerate(y):
   sg=np.linalg.svd(u,compute_uv=False)[:,0];rec=np.max(abs(u-u.swapaxes(-1,-2)),axis=(1,2))
   g.append(dict(variant=variants[k],case=cases[c],points=len(f),max_sigma=sg.max(),peak_MHz=f[sg.argmax()],gt1=(sg>1).sum(),gt1p000001=(sg>1.000001).sum(),max_rec=rec.max()))
   for i,r in enumerate(u):
    row=dict(variant=variants[k],case=cases[c],MHz=f[i],sigma=sg[i],reciprocity=rec[i])
    for m,n in np.ndindex(4,4):
     for tag,num in [('real',r[m,n].real),('imag',r[m,n].imag)]:
      row[f'S{m+1}{n+1}_'+tag]=num
    allg.append(row)
   filename=variants[k]+'_'+cases[c]+'.s4p'
   with (D/'s4p'/filename).open('w') as fo:
    fo.write('! Bare bench model. Ports 1/2 = y -10, 3/4 = y +10, near/far.\n# Hz S RI R 50\n')
    for i,r in enumerate(u):
     for m in range(4):
      fo.write((str(a['f_Hz'][i]) if m==0 else ' ')+' '+' '.join(f'{z.real:.14e} {z.imag:.14e}' for z in r[m])+'\n')
 csvout('solver_quality',g);csvout('full_matrix',allg)
 print(g)
 for c in range(4):
  for j,(i,o) in enumerate(pairs):
   for r,s,key in [(1,0,'S21'),(0,1,'S12'),(0,0,'S11'),(1,1,'S22')]:
    curves(X[:,c,:,(i,o)[r],(i,o)[s]],S[c,j,:,r,s],cases[c],names[j],key,metrics,risk(S[c,j]))
 csvout('formal_errors',metrics)
 for i,j in delta:
  for t,name in enumerate(names):
   mask=risk(S[i,t])|risk(S[j,t])
   curves(A[:,i,t]/A[:,j,t],T[i,t]/T[j,t],cases[i]+'-'+cases[j],name,'ratio',rat,mask)
 csvout('contrast_errors',rat)
 for table in [metrics,rat]:
  for r in table:
   if r['entry'] in ('S21','ratio') and r['band'] in ('45-150','150-300') and (r['case']=='C3-C4' or len(r['case'])==2) and r['path'] in ('NEXT','FEXT'):
    print(r['case'],r['path'],r['band'],r['variant'],np.round([r[x] for x in ['meas_dB','sim_dB','mae_dB','mae_deg','r_dB']],3))
 def page(tag,data,sim,c,reflect=False):
  fig,ax=plt.subplots(4,2,figsize=(11,10.4),sharex=True)
  for t in range(4):
   for l in range(2):
    z=ax[t,l];pm=(data[t,:,l,l] if reflect else data[t])
    qm=(sim[:,t,:,l,l] if reflect else sim[:,t])
    fun=db if (reflect or l==0) else ph
    z.plot(f,fun(pm),c='black',lw=1.5,label='Measured',zorder=5)
    for k in range(3):z.plot(f,fun(qm[k]),lw=1.3,ls=['-','--','-.'][k],color=['#027866','#b84121','#6055ae'][k],label=variants[k])
    z.set_ylabel(names[t]+(' (deg)' if fun==ph else ' (dB)'))
    if t==0:z.set_title((['S11','S22'] if reflect else ['Magnitude','Phase'])[l])
    if not reflect:
     for q in c:shade(z,risk(S[q,t]))
  v.finish(fig,ax,tag,None,foot='50 ohm ports | dashed vertical line at 45 MHz | gold: measured transmission screen | no post-processing correction')
 with PdfPages(D/'comparison.pdf') as book:
  v.book=book
  for c in range(4):
   page(cases[c]+' | transmission',T[c],A[:,c],[c])
   H=np.stack([X[:,c][:,:,[i,o],:][:,:,:,[i,o]] for i,o in pairs],axis=1)
   page(cases[c]+' | reflections by hookup',S[c],H,[c],True)
  for a,b in delta:
   page(cases[a]+' minus '+cases[b]+' | contrast',T[a]/T[b],A[:,a]/A[:,b],[a,b])
 for log in [False,True]:
  fig,ax=plt.subplots(2,2,figsize=(11.5,7),sharex=True)
  for j in [2,3]:
   for l,func in enumerate([db,ph]):
    z=ax[l,j-2]
    shade(z,risk(S[2,j])|risk(S[3,j]))
    z.plot(f,func(T[2,j]/T[3,j]),c='k',label='Measured',lw=2)
    for k in range(3):
     z.plot(f,func(A[k,2,j]/A[k,3,j]),label=variants[k],color=['#027866','#b84121','#6055ae'][k],ls=['-','--','-.'][k])
    z.axhline(0,color='k',lw=.6);z.set_ylabel(['Difference (dB)','Relative phase (deg)'][l])
    if l==0:z.set_title(names[j])
  v.finish(fig,ax,'C3 minus C4 | two edge straps versus two inner straps','topology_'+('log' if log else 'linear'),log,'Positive dB: stronger coupling for edge straps. Gold: local dip / unreliable contrast screen. No data excluded.')
if __name__=='__main__':
 (D/'s4p').mkdir(exist_ok=True);formal()
