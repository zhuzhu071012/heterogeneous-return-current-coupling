"""Final PEC gate: test actual last numerical increment, retain first failure."""
from pathlib import Path
import json,platform
assert platform.node().upper()=='DESKTOP-730NDTB'
import stage1_gate as g
P=Path(__file__).resolve().parent
def main():
    assert (P/'refine18_complete.json').exists()
    original=json.loads((P/'stage1_gate.json').read_text());old=g.read(P/'stage1_fine_model.csv');new=g.read(P/'stage1_refined18_model.csv');ff=g.read(P/'stage1_new_feko.csv');rows=[]
    passed=original['warning_cases']==0 and all(t['pass_numeric'] for t in original['tests'] if t['mode']=='CM' and t['test']=='FEKO_96_to_108')
    for mode in ('CM','DM'):
        a=g.select(new,mode);b=g.select(old,mode);ref=g.select(ff,mode,main_segments=108)
        for label,r,mag,ph,l2 in [('Green_14fine_to_18finer',b,.2,1.5,None),('Green_18_vs_FEKO108',ref,1.,5.,.05)]:
            for ch in (('NEXT_c','FEXT_c') if mode=='CM' else ('NEXT_d','FEXT_d')):
                mm=g.metric(g.z(a,ch),g.z(r,ch));ok=mm['max_abs_dB']<=mag and mm['max_abs_phase_deg']<=ph and (l2 is None or mm['relative_complex_L2']<=l2)
                rows.append(dict(test=label,mode=mode,channel=ch,pass_numeric=bool(ok),**mm))
                if mode=='CM':passed=passed and bool(ok)
    result=dict(passed=bool(passed),scope=original['scope'],original_failed_gate_preserved=True,thresholds_unchanged=True,tests=rows)
    (P/'stage1_final_gate.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
if __name__=='__main__':main()
