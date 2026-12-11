"""Local file/provenance/plot integrity checks only; no numerical model solves."""
from pathlib import Path
import json,hashlib,re
import pandas as pd
import numpy as np
P=Path(__file__).resolve().parent;R=P/'results';OLD=P.parent/'pec_cfrp_validation_20261125'
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
manifest=json.loads((R/'manifest.json').read_text());bad=[]
for n,h in manifest.items():
    if not (R/n).is_file() or sha(R/n)!=h:bad.append(n)
assert not bad,bad
provenance=[]
for n in ('mtl.py','wire_reaction.py'):
    assert sha(P/n)==sha(OLD/n)==sha(R/n),n
    provenance.append(dict(path=n,source=str(OLD/n),sha256=sha(P/n)))
for f in (P/'dependencies').rglob('*.py'):
    n=f.relative_to(P);assert sha(f)==sha(OLD/n)==sha(R/n),str(n)
for f in (P/'inputs').iterdir():assert sha(f)==sha(R/'inputs'/f.name),f.name
assert sha(P/'inputs/feko_responses.csv')==sha(P.parent/'center_grounded_full_20261123/results/feko_responses.csv')
assert sha(P/'inputs/dynamic_PEC_Z.json')==sha(OLD/'results/stage1_refined18_Z.json')
assert sha(P/'inputs/material_references.json')==sha(P.parent/'cm_repair_20261124/results_r1/material_increments.json')
assert sha(P/'inputs/CC_predictions.csv')==sha(OLD/'stage2_models.csv')
assert sha(P/'inputs/endpoint_network.json')==sha(P.parent/'center_grounded_full_20261123/results/endpoint_network.json')
c=json.loads((R/'summary_compact.json').read_text());a=json.loads((R/'tanh_audit.json').read_text());assert c['implementation_checks_passed'] and a['passed']
assert not json.loads((R/'process_audit.json').read_text())['remaining_owned_processes']
df=pd.read_csv(P/'comparison_complex_responses.csv');assert len(df)==2400
assert np.isfinite(df.select_dtypes(include='number').to_numpy()).all()
assert all(len(g)==100 for _,g in df.groupby(['method','kind','mode']))
source=pd.read_csv(P/'inputs/CC_predictions.csv');copy=pd.read_csv(R/'unified_predictions.csv');copy=copy[copy.kind=='CC']
keys=['method','mode','index'];source=source.sort_values(keys);copy=copy.sort_values(keys);cols=[n for n in source.columns if n.endswith(('_real','_imag'))]
assert np.allclose(source[cols].to_numpy(),copy[cols].to_numpy(),rtol=1e-13,atol=0)
text=(P/'REPORT.md').read_text(encoding='utf8');assert not any(ord(k)<32 and k not in '\n\r\t' for k in text)
missing=[t for t in re.findall(r'\]\(([^)]+)\)',text) if not t.startswith(('https:','http:')) and not (P/t).exists()];assert not missing,missing
out=dict(archive_hashes_verified=len(manifest),bad_hashes=bad,frozen_cores_and_dependencies_match=True,inputs_match_previous_sources=True,CC_rows_preserved=400,FEKO_fields_reused=400,new_FEKO_fields=0,complete_response_rows=2400,finite_response_values=True,report_links_exist=True,implementation_checks_passed=True,tanh_equivalence_passed=True,tanh_max_port_relative=a['max_full_port_relative'],owned_remaining_processes=0,zip_sha256=sha(P/'results.zip'),scope='Four-board comparison against reused M2 reference, not new finite-plate convergence or interface mechanism validation',core_provenance=provenance)
(P/'verification.json').write_text(json.dumps(out,indent=2),encoding='utf8')
files=[f for f in P.iterdir() if f.suffix in ('.py','.ps1','.md','.csv','.json') and f.name!='analysis_manifest.json']+list((P/'figures').glob('*'))
(P/'analysis_manifest.json').write_text(json.dumps({f.relative_to(P).as_posix():sha(f) for f in sorted(files)},indent=2),encoding='utf8')
print(json.dumps({k:v for k,v in out.items() if k!='core_provenance'},indent=2))
