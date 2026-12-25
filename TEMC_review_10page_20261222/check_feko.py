"""Recalculate matched-frequency errors from the response CSVs without invoking FEKO."""
import numpy as np,csv
from pathlib import Path
R=Path(__file__).resolve().parent
P=R.parent/'dg_seam_pilot_20261126/campaign_1p5mm_al6061'
def data(s):
    with (P/(s+'.csv')).open(encoding='utf-8-sig') as f:
        for r in csv.DictReader(f):
            if r.get('level','M1')!='M1': continue
            c=r['mode'][0].lower()
            yield (r['case'],r['mode'],float(r['f_Hz'])),r['method'],np.array([complex(float(r[k+'_'+c+'_real']),float(r[k+'_'+c+'_imag'])) for k in ['NEXT','FEXT']])
ref={k:v for k,m,v in data('feko_1p5mm_responses_dense') if k[2]<=300e6}
Y={}
for file in ['fig2','e6','holdout','diag_ly']:
    for k,m,v in data('dg_1p5mm_'+file+'_responses'):
        if k in ref and (file!='e6' or k[0].startswith(('AC_shift','ACA_'))):
            Y[m,k]=v
C=['AC_edge2','AC_center1','AC_shift70_edge2','ACA_double_edge2','ACA_double_stagger']
H=['AC_asym3']+[a for a in sorted({k[0] for k in ref}) if a.startswith('AC_edge2_')]
with (R/'feko.csv').open('w',newline='') as out:
    w=csv.writer(out)
    w.writerow('case,mode,model,N,N_MAE_dB,F_MAE_dB,N_peak_dB,F_peak_dB,N_MAE_deg,F_MAE_deg,N_peak_deg,F_peak_deg,worst_N_dB_case,worst_N_dB_MHz'.split(','))
    for tag,group in [('main',C),('perturbations',H)]+[(c,[c]) for c in C+['AC_continuous']+H]:
        for mode in ['CM','DM']:
            for model in ['Legacy_DG','TC_DG_MTL','TC_DG_noLy','TC_DG_diagLy']:
                ks=[k for k in ref if k[0] in group and k[1]==mode and (model,k) in Y]
                if not ks or len({k[0] for k in ks})!=len(group):continue
                q=np.array([Y[model,k]/ref[k] for k in ks])
                mag=abs(20*np.log10(abs(q)))
                ph=abs(np.angle(q,deg=True))
                worst=ks[np.argmax(mag[:,0])]
                w.writerow([tag,mode,model,len(ks),*np.round(np.r_[mag.mean(0),mag.max(0),ph.mean(0),ph.max(0)],5),worst[0],worst[2]/1e6])
                if tag=='main' and mode=='CM' and model=='TC_DG_MTL':
                    print('MHz',sorted(set(k[2]/1e6 for k in ks)))
                    for lo,hi in [(0,30),(30,100),(100,300)]:
                        ix=[i for i,k in enumerate(ks) if lo<k[2]/1e6<=hi]
                        print(lo,hi,len(ix),mag[ix].mean(0),ph[ix].mean(0))
