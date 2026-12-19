from pathlib import Path
import numpy as np,csv,hashlib,json,datetime as dt,ast
D=Path(__file__).resolve().parent
P=D.parent
SRC=P/'Measurement20261218'
B=P/'dg_seam_pilot_20261126'
pilot=P/'e7_pilot_2wire_open_20261214'/'tc_dg_mtl_2wire_open.py'
names=['Thru1','Thru2','NEXT','FEXT']
pairs=[(0,1),(2,3),(0,2),(0,3)]
cases=['C1','C2','C3','C4']
def db(a):return 20*np.log10(np.maximum(abs(a),1e-16))
def ph(x):return np.angle(x,deg=True)
def csvout(n,rows):
 with (D/(n+'.csv')).open('w',newline='',encoding='utf-8-sig') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def bands(f):
 for tag,l,h in [('all',0,301),('0.3-10',.3,10),('10-45',10,45),('45-150',45,150),('150-300',150,301),('lt45',0,45),('ge45',45,301)]:
  yield tag,(f>=l)&(f<h)
def fingerprint():
 return {str(p.relative_to(P)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(SRC.iterdir())+[B/'generate_e7_cad.py',B/'tc_dg_mtl.py',pilot] if p.is_file()}
def main():
 hashes=fingerprint()
 if (D/'inputs.json').exists():assert hashes==json.load(open(D/'inputs.json'))
 (D/'inputs.json').write_text(json.dumps(hashes,indent=2))
 geom={}
 for n in ast.parse((B/'generate_e7_cad.py').read_text(encoding='utf-8-sig')).body:
  if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Name):
   try:geom[n.targets[0].id]=ast.literal_eval(n.value)
   except ValueError:pass
 assert geom['FASTENER_Y']==[-40,0,10,40]
 (D/'cad.json').write_text(json.dumps(geom,indent=2))
 S={};meta=[];rows=[];pts=[];ff=None
 for p in sorted(SRC.glob('*.s2p')):
  c=p.name[:2];t=next(x for x in names if '_'+x.lower()+'_' in p.name.lower())
  a=p.read_text(encoding='ascii').splitlines()
  hdr=[x for x in a if x.startswith('!')];opt=next(x for x in a if x.startswith('#'))
  assert opt.lower().split()[:5]==['#','hz','s','db','r'] and float(opt.split()[-1])==50
  u=np.loadtxt([x for x in a if x.strip() and x[0] not in '#!'])
  assert u.shape[1]==9 and np.isfinite(u).all()
  if ff is None:ff=u[:,0]
  assert np.array_equal(ff,u[:,0]) and np.all(np.diff(ff)>0)
  f=ff/1e6
  s=(10**(u[:,1::2]/20)*np.exp(1j*np.deg2rad(u[:,2::2]))).reshape(-1,2,2).transpose(0,2,1)
  assert (c,t) not in S
  S[c,t]=s
  v=s[:,1,0];w=s[:,0,1];m=db(v);sig=np.linalg.svd(s,compute_uv=False)[:,0]
  r=abs(v-w);da=abs(m-db(w));dp=abs(ph(v/w));re={k:db(s[:,j,j]) for j,k in enumerate(('S11','S22'))}
  mid=np.r_[np.nan,abs(m[1:-1]-(m[:-2]+m[2:])/2),np.nan]
  jump=np.r_[np.nan,abs(np.diff(m))]
  flags=(da>1)|(dp>10)|(m<-70)|(mid>3)
  meta.append(dict(file=p.name,case=c,path=t,time=hdr[-1][1:],mtime=dt.datetime.fromtimestamp(p.stat().st_mtime).isoformat(),vna=hdr[0],cal=hdr[1],order=hdr[2],options=opt,Z0=50,start_Hz=ff[0],stop_Hz=ff[-1],n=len(ff),grid='linear' if np.allclose(np.diff(ff),np.diff(ff)[0]) else 'other',min_step_Hz=np.diff(ff).min(),max_step_Hz=np.diff(ff).max(),grid_identical=True,nonzero_all=bool(np.all(s!=0)),**{k+'_min':abs(s[:,i,j]).min() for k,(i,j) in zip(('S11','S21','S12','S22'),[(0,0),(1,0),(0,1),(1,1)])}))
  for band,I in bands(f):
   z=dict(case=c,path=t,band=band,n=int(I.sum()),violations=int((sig[I]>1).sum()),over_001=int((sig[I]>1.001).sum()),max_sigma=sig[I].max(),excess=max(0,sig[I].max()-1),peak_MHz=f[I][sig[I].argmax()],flagged=int(flags[I].sum()))
   for k,x in [('rec',r),('dB',da),('deg',dp),('s21',m),('s12',db(w)),*re.items(),('jump_dB',jump),('curve_dB',mid)]:
    b=x[I];z.update({k+'_min':np.nanmin(b),k+'_avg':np.nanmean(b),k+'_med':np.nanmedian(b),k+'_p95':np.nanpercentile(b,95),k+'_max':np.nanmax(b),k+'_max_MHz':f[I][np.nanargmax(b)]})
   rows.append(z)
   if band=='all': print(c,t,hdr[-1],z['violations'],np.round([z['max_sigma'],z['peak_MHz'],z['rec_max'],z['dB_max'],z['deg_max'],m.min(),m.max(),re['S22'].max()],5))
  for k,x in enumerate(f):pts.append(dict(case=c,path=t,f_MHz=x,sigma=sig[k],rec=r[k],dB=da[k],deg=dp[k],S21=m[k],S12=db(w)[k],S11=re['S11'][k],S22=re['S22'][k],jump=jump[k],curve=mid[k],flag=int(flags[k])))
 A=np.array([[S[c,t] for t in names] for c in cases])
 assert len(S)==16
 print('grid',len(ff),ff[[0,-1]],np.unique(np.diff(ff)))
 csvout('metadata',sorted(meta,key=lambda x:x['time']));csvout('gate',rows);csvout('gate_points',pts)
 np.savez(D/'measured.npz',S=A,f_Hz=ff)
if __name__=='__main__':main()
