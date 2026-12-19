import pandas as pd,numpy as np,json
from pathlib import Path
D=Path(__file__).resolve().parent
C=D.parent/'campaign_1p5mm_al6061'
def read(n):return pd.read_csv(C/('dg_1p5mm_'+n+'.csv'),float_precision='round_trip')
a=read('anisotropy_zc_sweep')
a=a[a['mode']=='CM']
a['db']=20*np.log10(abs(a.NEXT_c_real+1j*a.NEXT_c_imag))
p=a.pivot(index='f_Hz',columns='label',values='db')
u=(p.UD_0deg-p.UD_90deg).dropna()
print('UD',u.min(),u.max(),u[u.abs()<.3])
for l,r in [('Rc_500mOhm','Rc_0mOhm'),('Zc_500m_0nH','Rc_500mOhm'),('Zc_500m_2nH','Zc_500m_0nH')]:
 t=p[l]-p[r];print(l,r,t.min(),t.max(),t.loc[30e6:].min(),t.loc[30e6:].max())
m=pd.read_csv(D/'mesh_check.csv').query("tc_grid=='primary'")
print(m.mean(numeric_only=True),sum(m.vs_M2_deg>m.vs_M1_deg))
x=pd.read_csv(D.parent/'review_10page_20261217'/'discretization.csv').query("variant=='centroid' and M<=23")
r=pd.concat([read('fig2_responses'),read('e6_responses').query("case!='AC_edge2'"),read('causal_m2m4').query("case=='ACA_double_shift2'")])
r=r[(r['mode']=='CM')&(r.method=='TC_DG_MTL')].copy()
r['f_MHz']=r.f_Hz/1e6
j=x.merge(r,on=['case','f_MHz'])
print(j.groupby(['case','M']).size())
for k in ('NEXT','FEXT'):
 z=(j[k+'_c_real']+1j*j[k+'_c_imag'])/10**(j[k+'_dB']/20)/np.exp(1j*np.deg2rad(j[k+'_deg']))
 print(k,abs(20*np.log10(abs(z))).max(),abs(np.angle(z,deg=True)).max())
d=json.load(open(C/'rigorous_revision_audits.json'))
for name,t in d['axial_convergence'].items():
 for f,y in t.items():print(name,f,[(z['M'],z['full_NEXT_dB'],z['stat_minus_full_dB'],z['stat_minus_full_deg'],z['full_vs_M2_dB']) for z in y if z['M']>=20])
print(d['magnetic_energy_100MHz'])
o=pd.read_csv('operator_check.csv')
print(o.groupby(['case','stage']).R0_dB.agg(lambda x:abs(x).max()).round(3))
print(pd.read_csv('error_by_case.csv').query("case=='AC_shift70_edge2' and mode=='DM' and model=='TC_DG_MTL'").to_string(index=False))
