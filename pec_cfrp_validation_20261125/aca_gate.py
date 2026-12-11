"""Accept ACA only if same-geometry, same-mesh CM agrees with direct LU."""
from pathlib import Path
import csv,json,platform
import numpy as np
assert platform.node().upper()=='DESKTOP-730NDTB'
import stage1_gate as g
P=Path(__file__).resolve().parent;OLD=P.parent/'heterogeneous_cm_repair_20261124';FULL=P.parent/'heterogeneous_center_grounded_full_20261123'
def main():
    a=g.read(P/'ACA4_probe_responses.csv');new=g.read(P/'stage2_B2_feko.csv');old=g.read(OLD/'control_responses.csv');full=g.read(FULL/'feko_responses.csv');rows=[];passed=True
    for boundary in ('finite_PEC','finite_CFRP'):
        for mode in ('CM','DM'):
            aa=g.select([r for r in a if r['boundary']==boundary],mode)
            if boundary=='finite_PEC':rr=new+[r for r in old if r['plane']=='finite_PEC']
            else:rr=[r for r in full if r['kind']=='CC' and r['variant']=='M2']
            lookup={int(r['index']):r for r in rr if r['mode']==mode};bb=[lookup[int(r['index'])] for r in aa];assert len(aa)==12
            for ch in (('NEXT_c','FEXT_c') if mode=='CM' else ('NEXT_d','FEXT_d')):
                mm=g.metric(g.z(aa,ch),g.z(bb,ch));ok=mm['max_abs_dB']<=.02 and mm['max_abs_phase_deg']<=.2
                rows.append(dict(boundary=boundary,mode=mode,channel=ch,pass_numeric=bool(ok),**mm))
                if mode=='CM':passed=passed and bool(ok)
    results=json.loads((P/'ACA4_probe_results.json').read_text());passed=passed and all(r['finished'] and r['returncode']==0 and not r['warnings'] for r in results)
    for j in results:assert 'HLU' in (P/'field'/(j['name']+'.out')).read_text(errors='replace'),j['name']
    out=dict(passed=bool(passed),same_mesh_LU_control=True,tests=rows)
    (P/'ACA_final_gate.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
if __name__=='__main__':main()
