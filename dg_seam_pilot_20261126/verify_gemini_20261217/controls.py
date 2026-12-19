import os,sys,pathlib,shutil,csv,json
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'):os.environ[k]='1'
import numpy as np,pandas as pd
D=pathlib.Path(__file__).resolve().parent
C=D.parent/'campaign_1p5mm_al6061'
sys.path.insert(0,str(C))
import recompute_all_unified_sk3 as r
def data(n): return pd.read_csv(C/n,float_precision='round_trip')
fe=data('feko_1p5mm_responses_dense.csv')
fe=fe[(fe['mode']=='CM')&(fe.level=='M1')&(fe.f_Hz<=300e6)]
def test(t):
 for port in ('NEXT','FEXT'):
  a=np.array([x[port+'_c'] for x in t])
  yield a
def ref(df,k):return np.array(df[k+'_real']+1j*df[k+'_imag'])
def db(z):return 20*np.log10(abs(z))
m=r.UnifiedSingleSeamModel()
seg=r.UnifiedSingleSeamModel(mode_trans='none')
rows=[]
for seam in ['edge2','center1']:
 d=fe[fe['case']=='AC_'+seam]
 assert len(d)==22
 for name,model,tie in [('seg',seg,True),('full_tied',m,True),('full',m,False)]:
  t=[model.solve(seam,f,end_ties=tie)['CM']['vals'] for f in d.f_Hz]
  for port,a in zip(('NEXT','FEXT'),test(t)):
   q=a/ref(d,port+'_c')
   print(seam,name,port,abs(db(q)).mean(),abs(db(q)).max(),abs(np.angle(q,deg=True)).mean(),flush=True)
   rows.extend([seam,name,port,f,v.real,v.imag,db(w),np.angle(w,deg=True)] for f,v,w in zip(d.f_Hz,a,q))
  model._ytrans_cache.clear()
pd.DataFrame(rows,columns='seam model port f_Hz re im dB deg'.split()).to_csv(D/'fixed_ends.csv',index=False)
files=['dg_1p5mm_fig2_responses.csv','dg_1p5mm_diag_ly_responses.csv','dg_1p5mm_current_maps.npz','metrics_1p5mm_al6061_unified_sk3.json']
for n in files:
 if not (D/'backup'/n).exists():shutil.copy2(C/n,D/'backup'/n)
models={'TC_DG_MTL':m,'TC_DG_noLy':r.UnifiedSingleSeamModel(mode_trans='noLy'),'TC_DG_diagLy':r.UnifiedSingleSeamModel(mode_trans='diagLy',shared_Ly=m.Ly)}
for n in files[:2]:
 rows=list(csv.DictReader((D/'backup'/n).open()))
 for row in rows:
  if row['seam']!='continuous' or row['method'] not in models: continue
  if row['mode']=='DM':
   a,b=[r.SIG_AL if t=='A' else r.SIG_CF for t in row['case'][:2]]
   model=models[row['method']]
   ans=model.solve('continuous',float(row['f_Hz']),(a,a),(b,b),extract_currents=True)
   assert np.isclose(model._unbroken.dx_eff.sum(),.240)
   if row['case']=='AC_continuous' and float(row['f_Hz'])==1e8:print(row['method'],ans['CM']['vals']['NEXT_c'],flush=True)
  for k,z in ans[row['mode']]['vals'].items():
   row[k+'_real']=z.real
   row[k+'_imag']=z.imag
 r.write_rows(D/n,rows)
v=dict(np.load(D/'backup'/files[2]))
c=m.solve('continuous',1e8,extract_currents=True)['CM']['currents']
for k in ('x_mid','x_nodes','strip_y','Jx','Jy_nodes'):v['AC_continuous_100M_'+k]=c[k]
np.savez_compressed(D/files[2],**v)
summary=json.loads((D/'backup'/files[3]).read_text())
new=pd.read_csv(D/files[0],float_precision='round_trip')
x=new[(new['case']=='AC_continuous')&(new['mode']=='CM')&(new.method=='TC_DG_MTL')].set_index('f_Hz')
for tag,n in [('ORIG_158','feko_1p5mm_responses.csv'),('DENSE_265','feko_1p5mm_responses_dense.csv')]:
 df=data(n)
 a=df[(df['case']=='AC_continuous')&(df['mode']=='CM')&(df.level=='M1')&(df.f_Hz<=3e8)]
 q,b=[ref(x.loc[a.f_Hz],k)/ref(a,k) for k in ('NEXT_c','FEXT_c')]
 d=dict(n=len(q),mean_N=round(abs(db(q)).mean(),2),mean_F=round(abs(db(b)).mean(),2),max_dB=round(max(abs(db(q)).max(),abs(db(b)).max()),2),phase=round(abs(np.angle(q,deg=True)).mean(),1))
 assert summary[tag]['Cont_TCDG']['n']==len(q)
 print(tag,d,flush=True)
 summary[tag]['Cont_TCDG']=d
(D/files[3]).write_text(json.dumps(summary,indent=2))
for n in files:shutil.copyfile(D/n,C/n)
for f in (1e6,10e6,100e6,300e6):
 z=[m.solve('continuous',f,sig_R_xy=(r.SIG_AL,r.SIG_AL),clip_virtual=t)['CM']['vals']['NEXT_c'] for t in [True,False]]
 print('AA clipped / restored',f,db(z[0]/z[1]),np.angle(z[0]/z[1],deg=True))
