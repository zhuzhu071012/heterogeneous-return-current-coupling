"""Postprocess saved MTL and FEKO samples only; no interpolation or EM solve."""
from pathlib import Path
import csv,json
import numpy as np
P=Path(__file__).resolve().parent
def read(n):return list(csv.DictReader((P/n).open()))
def z(r,k):return complex(float(r[k+'_real']),float(r[k+'_imag']))
def main():
    a=read('s0/responses.csv');b=read('frozen_feko.csv');out=[];summ=[]
    for name,target in [('free','free'),('pec','pec'),('gi','tds'),('dg20','tds'),('dg50','tds'),('dg150','tds')]:
        aa=[r for r in a if r['name']==name]
        for r in aa:
            f=float(r['f_Hz']);refs=[s for s in b if s['kind']==target and float(s['f_Hz'])==f]
            if not refs:continue
            # Finest saved mesh, deterministic filename order for duplicate repeats.
            s=sorted(refs,key=lambda v:(v['level']!='M1',v['name']))[0]
            for ch,rk in [('NEXT','NEXT'),('FEXT','FEXT'),('Zin_DM','Zin_ohm')]:
                x=z(r,ch);y=z(s,rk);ratio=x/y
                out.append(dict(model=name,reference=s['name'],reference_level=s['level'],f_Hz=f,channel=ch,model_real=x.real,model_imag=x.imag,reference_real=y.real,reference_imag=y.imag,model_dB=float(20*np.log10(abs(x))),reference_dB=float(20*np.log10(abs(y))),error_dB=float(20*np.log10(abs(ratio))),error_deg=float(np.angle(ratio,deg=True)),absolute_complex_error=abs(x-y)))
    with (P/'s0_comparison.csv').open('w',newline='') as h:
        w=csv.DictWriter(h,fieldnames=list(out[0]));w.writeheader();w.writerows(out)
    for name in dict.fromkeys(r['model'] for r in out):
        for hi in (31.08e6,150e6,250e6):
            for ch in ('NEXT','FEXT','Zin_DM'):
                rr=[r for r in out if r['model']==name and r['channel']==ch and r['f_Hz']<=hi];x=np.array([complex(r['model_real'],r['model_imag']) for r in rr]);y=np.array([complex(r['reference_real'],r['reference_imag']) for r in rr]);d=np.array([r['error_dB'] for r in rr]);ph=np.array([r['error_deg'] for r in rr]);
                row=dict(model=name,max_frequency_Hz=hi,channel=ch,n=len(rr),median_abs_dB=float(np.median(abs(d))),max_abs_dB=float(max(abs(d))),max_abs_deg=float(max(abs(ph))),complex_relative_L2=float(np.linalg.norm(x-y)/np.linalg.norm(y)))
                summ.append(row)
                if ch=='NEXT' and hi==31.08e6:print(json.dumps(row))
    (P/'s0_summary.json').write_text(json.dumps(summ,indent=2))
    cc=json.loads((P/'s0/checks.json').read_text());print('MAX IMPLEMENTATION VOLTAGE CROSSCHECK',max(r['V_relative_2norm'] for r in cc))
    for f in (1e6,31.08e6,125e6):
        print('PILOT',f,[dict(model=r['model'],dB=round(r['error_dB'],4),deg=round(r['error_deg'],3)) for r in out if r['channel']=='NEXT' and r['f_Hz']==f])
if __name__=='__main__':main()
