"""Local integrity/postprocessing only; no new electromagnetic solves."""
from pathlib import Path
import json,hashlib,re,csv
import pandas as pd
P=Path(__file__).resolve().parent;R=P/'results'
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
m=json.loads((R/'archive_manifest.json').read_text());bad=[]
for r in m['files']:
    f=R/r['path']
    if not f.is_file() or f.stat().st_size!=r['bytes'] or digest(f)!=r['sha256']:bad.append(r['path'])
assert not bad,bad
same=['stage1_new_feko.csv','stage1_refined18_model.csv','stage2_B2_feko.csv','stage2_B3_feko.csv','stage2_models.csv','stage1_final_gate.json','material_negative_gate.json','stage2_numerical_audit.json','validation_closure.json']
for n in same:assert digest(P/n)==digest(R/n),n
baseline=[('baseline/original_feko_responses.csv',P.parent/'center_grounded_full_20261123/results/feko_responses.csv'),('baseline/old_PEC_controls.csv',P.parent/'cm_repair_20261124/control_responses.csv')]
for n,f in baseline:assert digest(R/n)==digest(f),n
for n in ('process_audit.json','validation_complete.json'):(P/n).write_bytes((R/n).read_bytes())
assert not json.loads((P/'process_audit.json').read_text())['remaining_owned_processes']
cc=pd.read_csv(baseline[0][1]);cc=cc[(cc.kind=='CC')&(cc.variant=='M2')].copy()
pc=pd.read_csv(baseline[1][1]);pc=pd.concat([pc[pc.plane=='finite_PEC'],pd.read_csv(P/'stage2_B2_feko.csv')])
hy=pd.read_csv(P/'stage2_models.csv')
sets={'FEKO finite CFRP B2':cc,'FEKO finite PEC B2':pc,'Pure dynamic PEC':pd.read_csv(P/'stage1_refined18_model.csv'),'Dynamic PEC + DG':hy[hy.method=='DG-MTL'],'Dynamic PEC + GI':hy[hy.method=='GI-MTL']}
rows=[]
for label,d in sets.items():
    assert len(d)==200,(label,len(d))
    assert all(len(g)==100 and set(g['index'])==set(range(100)) for _,g in d.groupby('mode'))
    d=d.copy();d.insert(0,'comparison_label',label);rows.append(d)
pd.concat(rows,ignore_index=True).to_csv(P/'comparison_complex_responses.csv',index=False)
missing=[]
for target in re.findall(r'\]\(([^)]+)\)',(P/'REPORT.md').read_text(encoding='utf8')):
    if not target.startswith(('http:','https:')) and not (P/target).exists():missing.append(target)
assert not missing,missing
artifacts=[f for f in P.iterdir() if f.suffix in {'.py','.md','.csv','.json'} and f.name not in {'verification.json','analysis_manifest.json'}]+list((P/'figures').glob('*'))
(P/'analysis_manifest.json').write_text(json.dumps([dict(path=f.relative_to(P).as_posix(),bytes=f.stat().st_size,sha256=digest(f)) for f in sorted(artifacts)],indent=2),encoding='utf8')
out=dict(archive_files_verified=len(m['files']),archive_bad_hashes=bad,analysis_inputs_match_archived_sources=True,baseline_sources_hash_match=True,report_links_exist=True,complex_response_rows=1000,owned_remaining_processes=0,zip_sha256=digest(P/'results.zip'),PEC_CM_pass=True,CFRP_broadband_material_pass=False,B4_executed=False)
(P/'verification.json').write_text(json.dumps(out,indent=2),encoding='utf8');print(json.dumps(out,indent=2))
