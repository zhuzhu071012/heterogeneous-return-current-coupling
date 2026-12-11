"""Contract checks using synthetic arrays; no material field solve."""
from pathlib import Path
import json,copy
import numpy as np
from material_pairing import signature,paired_solve,array_hash
from materials import server_only
server_only();P=Path(__file__).resolve().parent
keys=('Fxyz','F','Fradii','Fshapes','Qxyz','Q','Qradii','Qshapes','plate_map','wire_foot','contact_raw')
dummy={k:np.arange(3,dtype=float) for k in keys};cfg=json.loads((P/'config_baseline.json').read_text());s0=signature(dummy,cfg);checks={}
c=copy.deepcopy(cfg);c['materials']['A']['sigma_S_m']/=2;checks['conductivity_alone_preserves_signature']=signature(dummy,c)==s0
for section,key in [('geometry','width_m'),('wire','modes'),('mesh','nx')]:
    c=copy.deepcopy(cfg);c[section][key]*=2;checks[section+'_change_invalidates_signature']=signature(dummy,c)!=s0
c=copy.deepcopy(cfg);c['materials']['C']['eps_r']=2;checks['permittivity_change_invalidates_signature']=signature(dummy,c)!=s0
checks['operator_change_changes_hash']=array_hash(np.eye(2))!=array_hash(2*np.eye(2))
try:paired_solve(None,{},1.5e9,None,None,P/'final_PEC_status.json')
except RuntimeError as exc:checks['failed_PEC_blocks_before_any_material_solve']='PEC gate has not passed' in str(exc)
else:checks['failed_PEC_blocks_before_any_material_solve']=False
(P/'material_lock_check.json').write_text(json.dumps(dict(checks=checks,all_pass=all(checks.values()),scope='synthetic contract checks; no material field solves'),indent=2));print(json.dumps(checks));assert all(checks.values())
