import os,sys,pathlib
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'):os.environ[k]='1'
import numpy as np,pandas as pd
D=pathlib.Path(__file__).resolve().parent
C=D.parent/'campaign_1p5mm_al6061'
sys.path.insert(0,str(C))
import run_peec_topdown_and_harmonics as p
rows=[]
df=pd.read_csv(C/'dg_1p5mm_fig2_responses.csv',float_precision='round_trip')
for s in ['edge2','center1']:
 b=p.TopDownReductionBench(ng=48,n_sub_half=8,seam_type=s)
 a=b.C_3D
 c=b.C_3D_nocross
 mask=np.triu((a!=c),1)
 print(s,'cut pairs',mask.sum(),'positive',np.sum(a[mask]>0),'row residual',abs((a-c).sum(axis=1)).max(),'min eig before/after',np.linalg.eigvalsh(a)[0],np.linalg.eigvalsh(c)[0],flush=True)
 for f in [1,10,30,100,200,300]:
  r=df[(df.method=='TC_DG_MTL')&(df['case']=='AC_'+s)&(df['mode']=='CM')&(df.f_Hz==f*1e6)].iloc[0]
  ref=np.array([complex(r[k+'_c_real'],r[k+'_c_imag']) for k in ['NEXT','FEXT']])
  vals={k:np.array(b.solve_variant(f*1e6,k)) for k in ['R0','R1_gap','R1','R2','R3','R4a','R4b','R4c']}
  for k,v in vals.items():
   for j,port in enumerate(['NEXT','FEXT']):
    z=v[j]
    row=dict(case=s,f_MHz=f,stage=k,port=port,re=z.real,im=z.imag)
    for name,t in [('R0',vals['R0']),('main',ref),('R2',vals['R2']),('R1',vals['R1'])]:
     q=z/t[j]
     row[name+'_dB']=20*np.log10(abs(q))
     row[name+'_deg']=np.angle(q,deg=True)
     row[name+'_rel']=abs(q-1)
    rows.append(row)
  print(s,f,abs(vals['R3']/ref-1),flush=True)
pd.DataFrame(rows).to_csv(D/'operator_check.csv',index=False)
