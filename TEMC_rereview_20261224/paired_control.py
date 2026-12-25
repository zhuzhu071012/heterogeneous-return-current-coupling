"""Paired FEKO controls. Only writes CSVs next to this script. Uses existing TC kernels."""
import os,sys,csv
from pathlib import Path
for key in ('MKL_NUM_THREADS','OPENBLAS_NUM_THREADS','OMP_NUM_THREADS'): os.environ[key]='1'
import numpy as np
D=Path(__file__).resolve().parent
P=D.parent/'dg_seam_pilot_20261126/campaign_1p5mm_al6061'
sys.path.insert(0,str(P))
from run_tc_causal_m2m4 import CausalMultiSeamModel,rec
def data(name,mode='CM'):
    out={}
    with (P/(name+'.csv')).open(encoding='utf-8-sig') as h:
        for r in csv.DictReader(h):
            if r['mode']!=mode or r.get('level','M1')!='M1':continue
            key=(r['case'],r['method'],round(float(r['f_Hz']),2))
            assert key not in out
            out[key]=np.array([complex(float(r[k+'_'+mode[0].lower()+'_real']),float(r[k+'_'+mode[0].lower()+'_imag'])) for k in ['NEXT','FEXT']])
    return out
def db(z):return 20*np.log10(abs(z))
def ph(z):return np.angle(z,deg=True)
def save(name,fields,rows):
    with (D/name).open('w',newline='',encoding='utf8') as h:
        w=csv.writer(h);w.writerow(fields.split());w.writerows(rows)
def compare():
    A=rec.SIG_AL;C=rec.SIG_CF
    cases=['ACA_double_edge2','ACA_double_shift2']
    z=data('feko_1p5mm_responses_dense')
    z.update(data('feko_1p5mm_causal_m4_sp'))
    z.update(data('dg_1p5mm_causal_m2m4'))
    f=np.array([0.3,1,3,10,30,60,100,150,200,250,300])*1e6
    res={}
    for name,lab in [('FEKO_SK','Mesh1'),('Legacy_DG','Seg'),('TC_DG_MTL','archive')]:
        res[lab]=np.array([[z[c,name,h] for h in f] for c in cases])
    for idx,typ in enumerate(['edge2','inner2']):
        mod=CausalMultiSeamModel([(0.079,0.081,'edge2',A),(0.159,0.161,typ,A)],[(A,A),(C,C),(A,A)],ng=48,target_dx=.014,include_transverse=True)
        L=mod.Ly.copy()
        sta=np.arange(len(L))//(mod.ng-1)
        print(cases[idx],'M',mod.n_nodes,'Ng',mod.ng,flush=True)
        for tag,M in [('full',L),('intra',L*(sta[:,None]==sta[None,:])),('self',np.diag(L.diagonal())),('sheet',np.zeros_like(L))]:
            mod.Ly=M
            mod._ytrans_cache.clear()
            arr=[]
            for h in f:
                v=mod.solve(float(h),extract_currents=False)['CM']['vals']
                arr.append([v['NEXT_c'],v['FEXT_c']])
            res.setdefault(tag,np.zeros_like(res['Mesh1']))[idx]=arr
            if tag=='full':
                e=np.max(abs(res[tag][idx]/res['archive'][idx]-1))
                print('max relative archive difference',e,flush=True)
                assert e<1e-5
    res.pop('archive')
    rows=[];stats=[]
    for k,ch in enumerate(['NEXT','FEXT']):
        ref=res['Mesh1'][:,:,k]
        change=db(ref[1]/ref[0])
        for tag,V in res.items():
            y=V[:,:,k]
            e=db(y/ref);p=ph(y/ref)
            delta=db(y[1]/y[0])
            resid=delta-change
            for i,h in enumerate(f):
                rows.append([ch,tag,h/1e6,*db(y[:,i]),*e[:,i],*p[:,i],delta[i],resid[i],ph((y[1,i]/y[0,i])/(ref[1,i]/ref[0,i]))])
            for low in [0.3,10]:
                m=f>=low*1e6
                stats.append([ch,tag,low,int(m.sum()),int((np.sign(delta[m])==np.sign(change[m])).sum()),delta[m].min(),delta[m].max(),abs(resid[m]).mean(),abs(resid[m]).max(),*abs(e[:,m]).mean(1),*abs(p[:,m]).mean(1)])
                if low==10:print(ch,tag,np.round(stats[-1][4:],5))
    save('paired_points.csv','port model MHz M2_dB M4_dB M2_bias_dB M4_bias_dB M2_bias_deg M4_bias_deg delta_dB delta_bias_dB delta_bias_deg',rows)
    save('paired_summary.csv','port model low_MHz n same_direction min_delta_dB max_delta_dB delta_MAE_dB delta_maxerr_dB M2_MAE_dB M4_MAE_dB M2_MAE_deg M4_MAE_deg',stats)
if __name__=='__main__':compare()

