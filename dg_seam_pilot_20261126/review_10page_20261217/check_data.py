"""Recompute errors from frequency-matched complex data. No FEKO jobs are launched."""
from pathlib import Path
import csv, re
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parent
C=ROOT.parent/'campaign_1p5mm_al6061'
def read(name):
    return pd.read_csv(C/(name+'.csv'),float_precision='round_trip')
def z(d,name):
    return d[name+'_real'].to_numpy()+1j*d[name+'_imag'].to_numpy()
def db(x):
    return 20*np.log10(abs(x))
def stats(q):
    a=np.abs(db(q))
    p=np.abs(np.angle(q,deg=True))
    return [len(q),np.mean(a),np.max(a),np.mean(p),np.max(p)]
def output(label,q):
    print(label,' '.join(f'{x:.4f}' for x in stats(q)))
mv=read("feko_1p5mm_causal_m4_sp")
s=read("feko_1p5mm_responses_dense")
fe=pd.concat([s,mv],ignore_index=True)
f1=fe.query("level=='M1'")
print('FEKO points grouped by mesh and mode',fe.groupby(['level','mode']).size().to_dict())
new=read("feko_1p5mm_m2_convergence")
key=['case','mode','f_Hz']
print('Mesh-2 additional',len(new.drop_duplicates(key[::2])))
print("N, mean abs dB, max abs dB, mean abs deg, max abs deg")
rows=[]
def compare(d,group,ref=f1):
    keys=key if 'mode' in ref else ['case','f_Hz']
    q=d.merge(ref,on=keys,suffixes=('_d','_r'),validate='many_to_one')
    for (case,mode,m),u in q.groupby(['case','mode','method_d']):
        u=u.sort_values('f_Hz')
        for lim in [300,500]:
            if lim==500 and u.f_Hz.max()<=300e6:continue
            b=u[u.f_Hz<=lim*1e6]
            for side in ('NEXT','FEXT'):
                f=side+('_c' if mode=='CM' else '_d')
                t=(b[f+'_real_d']+1j*b[f+'_imag_d'])/(b[f+'_real_r']+1j*b[f+'_imag_r'])
                rows.append([group,case,mode,m,lim,side,*stats(t),b.f_Hz.iloc[np.argmax(np.abs(db(t)))]/1e6])
    return q
a=read('dg_1p5mm_fig2_responses')
e=read('dg_1p5mm_e6_responses')
c=read('dg_1p5mm_causal_m2m4')
hold=read('dg_1p5mm_holdout_responses')
g=read('dg_1p5mm_nonunif_responses')
compare(a,'primary')
compare(e,'multi')
compare(c,'shift')
compare(hold,'perturbations')
compare(g,'graded')
compare(read('dg_1p5mm_diag_ly_responses'),'diagonal')
compare(read('peec_1p5mm_caseS1_responses'),'PEEC')
df=pd.DataFrame(rows,columns=['suite','case','mode','model','limit_MHz','port','n','mae_dB','max_dB','mae_deg','max_deg','peak_abs_dB_at_MHz'])
df.to_csv(ROOT/'error_by_case.csv',index=False)
core=df[(df['mode']=='CM') & (df.limit_MHz==300) &
        (((df.suite=='primary') & df['case'].isin(['AC_edge2','AC_center1'])) |
         ((df.suite=='multi') & (df['case']!='AC_edge2'))) &
        df.model.isin(['Legacy_DG','TC_DG_MTL'])]
assert (core.n==22).all() and len(core)==20
print('Matched five-case comparison, 110 observations per row')
print(core.groupby(['model','port']).agg({'n':'sum','mae_dB':'mean','max_dB':'max','mae_deg':'mean','max_deg':'max'}).round(5).to_string())
def pick(d,case,model=None,limit=300):
    x=d[(d['case']==case)&(d['mode']=='CM')&(d.f_Hz<=limit*1e6)]
    if model:x=x[x.method==model]
    return pd.Series(z(x,'NEXT_c'),index=x.f_Hz.to_numpy()/1e6).sort_index()
tc='TC_DG_MTL'
print('CM NEXT delta due to inward move, dB')
refs=pick(f1,'ACA_double_shift2').index
dd={}
for tag,d,m in [('FEKO',f1,None),('TC',c,tc),('Seg',c,'Legacy_DG')]:
    dd[tag]=db(pick(d,'ACA_double_shift2',m).loc[refs]/pick(d,'ACA_double_edge2',m).loc[refs])
print(pd.DataFrame(dd).round(4))
print('max shift error above 10 MHz',abs(dd['TC']-dd['FEKO']).loc[10:].max())
print('effect of seam over unbroken FEKO')
for case in ['AC_edge2','AC_center1','AC_asym3','ACA_double_edge2','ACA_double_stagger','AC_shift70_edge2']:
    delta=db(pick(f1,case)/pick(f1,'AC_continuous')).dropna().loc[10:]
    print(case,delta.min(),delta.max())
print('500 MHz boundary M3, signed dB and deg')
ratio=pick(e,'ACA_double_stagger',tc,500)/pick(f1,'ACA_double_stagger',None,500)
print(pd.DataFrame({'dB':db(ratio),'deg':np.angle(ratio,deg=True)},index=ratio.index).dropna().loc[300:])
for rr in ['Rc50m','Rc500m']:
    v=pick(f1,'AC_edge2_'+rr)/pick(f1,'AC_edge2')
    print('FEKO',rr,db(v).dropna().round(3).to_dict())
sw=read('dg_1p5mm_anisotropy_zc_sweep').rename(columns={'label':'case'})
print('TC Rc shift 0.1 MHz',db((pick(sw,'Rc_500mOhm')/pick(sw,'Rc_0mOhm')).loc[0.1]))
print('S1,S2,M3 mesh sensitivity at 10,100,300 MHz')
def sp(path):
    S=np.full((8,2),np.nan+0j)
    with path.open(encoding='utf-8-sig') as h:
        for row in csv.DictReader(h):
            i,j=map(int,re.findall(r'\d+',row['parameter']))
            S[i-1,j-1]=complex(float(row['real']),float(row['imag']))
    assert np.isfinite(S).all()
    v=(S+np.eye(8,2))@np.array([.25,.25])
    return np.array([sum(v[4:6]),sum(v[6:])])/sum(v[:2])
m2=[]
for x in new[new['mode']=='CM'].itertuples():
    computed=sp(C/'m2_sp_csvs'/(x.name+'_sp.csv'))
    assert np.allclose(computed,[complex(x.xt_next_real,x.xt_next_imag),complex(x.xt_fext_real,x.xt_fext_imag)],atol=1e-13,rtol=1e-9)
    m2.append((x.case.replace('M3_double_stagger','ACA_double_stagger'),x.f_Hz/1e6,computed[0]))
for x in s[(s['level']=='M2')&(s['mode']=='CM')].itertuples():
    m2.append((x.case,x.f_Hz/1e6,complex(x.NEXT_c_real,x.NEXT_c_imag)))
mr=[]
for case,f,m in sorted(m2):
    p=pick(f1,case).loc[f]
    for tag,d in [('primary',a if case!='ACA_double_stagger' else e),('e6_S1',a if case=='AC_center1' else e)]:
        y=pick(d,case,tc).loc[f]
        mr.append([tag,case,f,*[abs(db(r)) for r in [p/m,y/p,y/m]],*[abs(np.angle(r,deg=True)) for r in [p/m,y/p,y/m]]])
mr=pd.DataFrame(mr,columns=['tc_grid','case','f_MHz','mesh_shift_dB','vs_M1_dB','vs_M2_dB','mesh_shift_deg','vs_M1_deg','vs_M2_deg'])
print(mr.groupby('tc_grid').mean(numeric_only=True).to_string())
print(mr[mr.tc_grid=='primary'].round(4).to_string(index=False))
mr.to_csv(ROOT/'mesh_check.csv',index=False)
print('power app')
pf=read('feko_1p5mm_power_app')
pt=read('dg_1p5mm_power_app')
for ca in pf['case'].unique():
    p=pf[pf['case']==ca].sort_values('f_Hz')
    t=pt[(pt['case']==ca)&(pt.method==tc)].set_index('f_Hz').loc[p.f_Hz].reset_index()
    for k in ['H_next_oc','H_fext_oc','XT_next_c','XT_fext_c','H_next_dm_oc','v_drv_c']:
        output(ca+k,z(t,k)/z(p,k))
    # e(+jwt) harmonics. IFFT on one full 400 ns period sampled every 0.1 ns.
    def reconstruct(d):
        n=4000
        m=np.arange(1,50,2)
        spectrum=np.zeros(n//2+1,dtype=complex)
        H=z(d.set_index('f_Hz').loc[m*2.5e6],'H_next_oc')
        spectrum[m]=n*400/(1j*np.pi*m)*np.sinc(m*15/400)*np.exp(-2j*np.pi*m*25/400)*H
        return np.fft.irfft(spectrum,n)
    vp,vt=reconstruct(p),reconstruct(t)
    for n in [1201,4000]:
        r,u=vp[:n],vt[:n]
        print(ca,n,'peak_ref/TC,RMSE,L2%',max(abs(r)),max(abs(u)),np.sqrt(np.mean((r-u)**2)),np.linalg.norm(r-u)*100/np.linalg.norm(r))
if (ROOT/'discretization.csv').exists():
    d=pd.read_csv(ROOT/'discretization.csv')
    print('new runs: mean absolute differences by case')
    print(d.groupby(['case','M','variant']).agg({'f_MHz':'count',**{p:lambda x:abs(x).mean() for p in ['NEXT_vs_M1_dB','FEXT_vs_M1_dB','NEXT_vs_M1_deg','FEXT_vs_M1_deg']}}).round(4).to_string())
