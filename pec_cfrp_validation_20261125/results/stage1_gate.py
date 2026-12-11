"""Evaluate fixed PEC gates only; never fits or launches a solve."""
from pathlib import Path
import json,csv,platform
import numpy as np
assert platform.node().upper()=='DESKTOP-730NDTB'
P=Path(__file__).resolve().parent;OLD=P.parent/'heterogeneous_cm_repair_20261124'
def read(path):return list(csv.DictReader(path.open()))
def select(rows,mode,**kw):return sorted([r for r in rows if r['mode']==mode and all(str(r[k])==str(v) for k,v in kw.items())],key=lambda r:int(r['index']))
def z(rows,ch):return np.array([complex(float(r[ch+'_real']),float(r[ch+'_imag'])) for r in rows])
def metric(a,b):
    return dict(relative_complex_L2=float(np.linalg.norm(a-b)/np.linalg.norm(b)),max_abs_dB=float(max(abs(20*np.log10(abs(a/b))))),max_abs_phase_deg=float(max(abs(np.angle(a/b,deg=True)))),median_abs_dB=float(np.median(abs(20*np.log10(abs(a/b))))),median_abs_phase_deg=float(np.median(abs(np.angle(a/b,deg=True)))))
def main():
    assert (P/'stage1_complete.json').exists()
    old=read(OLD/'control_responses.csv');new=read(P/'stage1_new_feko.csv');fine=read(P/'stage1_fine_model.csv');coarse=read(OLD/'wire_sweep_r1.csv')
    rows=[];passed=True
    for mode in ('CM','DM'):
        ref108=select(new,mode,main_segments=108)
        ref96=select(new,mode,main_segments=96)+select([r for r in old if r['plane']=='infinite_PEC'],mode,variant='M3');ref96=sorted(ref96,key=lambda r:int(r['index']))
        ref64=select([r for r in old if r['plane']=='infinite_PEC'],mode,variant='M2')
        model=select(fine,mode);model0=select(coarse,mode,variant='dynamic_r1_m10')
        assert all(len(r)==100 for r in (ref108,ref96,ref64,model,model0))
        for label,a,b,mag,ph,l2 in [('FEKO_64_to_96',ref96,ref64,None,None,None),('FEKO_96_to_108',ref108,ref96,.15,1.,None),('Green_10coarse_to_14fine',model,model0,.2,1.5,None),('Green_fine_vs_FEKO108',model,ref108,1.,5.,.05)]:
            for ch in (('NEXT_c','FEXT_c') if mode=='CM' else ('NEXT_d','FEXT_d')):
                mm=metric(z(a,ch),z(b,ch));ok=(mag is None or mm['max_abs_dB']<=mag) and (ph is None or mm['max_abs_phase_deg']<=ph) and (l2 is None or mm['relative_complex_L2']<=l2)
                rows.append(dict(test=label,mode=mode,channel=ch,pass_numeric=bool(ok),**mm))
                if mode=='CM' and label!='FEKO_64_to_96':passed=passed and bool(ok)
    rr=json.loads((P/'stage1_field_results.json').read_text());warnings=[r for r in rr if r['warnings']];passed=passed and not warnings
    result=dict(passed=bool(passed),scope='CM, infinite PEC, fixed load support, allowed thin-wire meshes; not solid conductor validation',warning_cases=len(warnings),tests=rows)
    (P/'stage1_gate.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
if __name__=='__main__':main()
