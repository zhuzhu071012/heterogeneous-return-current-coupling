from plots import *
from scipy.signal import find_peaks
rows=[];alltr=[]
fig,ax=plt.subplots(2,2,figsize=(11,7),sharex=True)
for c,s in enumerate(S):
 for j,k in enumerate([(0,0,2,0),(0,0,3,0),(1,0,2,1),(1,1,3,1)]):
  t,a,u,b=k
  diff=abs(s[t,:,a,a]-s[u,:,b,b])
  lab=['1: Thru1 / NEXT','1: Thru1 / FEXT','3: Thru2 / NEXT','4: Thru2 / FEXT'][j]
  ax.flat[c].plot(f,diff,label=lab,color=colors[j])
  ax.flat[c].set_title(cases[c]);ax.flat[c].set_ylabel('Absolute complex difference')
  for band,i in bands(f):
   x=diff[i];rows.append(dict(case=cases[c],compare=lab,band=band,mean=x.mean(),med=np.median(x),max=x.max(),MHz=f[i][x.argmax()],minimax_lower=x.max()/2))
 for j,t in enumerate(names):
  m=db(T[c,j]);ii,pp=find_peaks(-m,prominence=1)
  for i,p in zip(ii,pp['prominences']):alltr.append(dict(case=cases[c],path=t,MHz=f[i],dB=m[i],prominence=p))
csvout('port_consistency',rows);csvout('dips',alltr)
finish(fig,ax,'Reconnection check | same SMA reflection across different sweeps','consistency')
# Lossless isolated wire over a PEC plane. No fitting or reference-plane correction.
Z0=60*np.arccosh(6/.5);b=2*np.pi*f*1e6*.2/299792458
den=2*np.cos(b)+1j*(Z0/50+50/Z0)*np.sin(b)
tt=2/den;rr=1j*(Z0/50-50/Z0)*np.sin(b)/den
rows=[]
for i,x in enumerate(f):
 r={'MHz':x,'Z0':Z0,'line_S21':db(tt[i]),'line_S11':db(rr[i]),'line_phase':ph(tt[i])}
 for j in range(2):
  r.update({names[j]+'_'+k:val for k,val in dict(S21=db(T[0,j,i]),phase=ph(T[0,j,i]),S11=db(S[0,j,i,0,0]),S22=db(S[0,j,i,1,1])).items()})
 rows.append(r)
csvout('C1_line',rows)
for j in [0,30,70,100,200]:print(rows[j])
print('dips',alltr)
print('C1 symmetry',[(k,abs(db(T[0,0,i]/T[0,1,i])).mean(),abs(db(T[0,0,i]/T[0,1,i])).max(),abs(ph(T[0,0,i]/T[0,1,i])).max()) for k,i in bands(f)])
for c in range(1,4):
 for j in range(2):
  print('extra IL',cases[c],names[j],np.round([db(T[0,j,i]/T[c,j,i]).mean() for _,i in bands(f)],3))
for j in (2,3):
 v=db(T[2,j]/T[3,j]);print(names[j],'sign switch brackets',[(f[i],f[i+1]) for i in np.where(np.diff(np.sign(v)))[0]])

for j in [2,3]:
 q=S[2,j,:,0,1]/S[3,j,:,0,1]
 print(names[j],'reverse',[(k,round(db(q[i]).mean(),3),round(abs(db(q[i]/(T[2,j,i]/T[3,j,i]))).max(),4)) for k,i in bands(f)])
