"""Strict same-discretization material pairing, disabled until a PEC gate passes.

No post-solve port increments: each case solves (K + M_sigma + P R P^T)c=e.
K, basis, ports, loading and all integration data are identical for the pair.
"""
from pathlib import Path
import hashlib,json,sys
import numpy as np
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P/'legacy'))
SOURCE_FILES=('refined_geometry.py','averaged_static.py','averaged_static_fast.py','averaged_static_cached.py','repaired_field.py',
              'legacy/wire_basis.py','legacy/kernels.py','legacy/solver.py','legacy/materials.py','material_pairing.py')
def array_hash(a):
    a=np.ascontiguousarray(a);h=hashlib.sha256();h.update(a.dtype.str.encode());h.update(str(a.shape).encode());h.update(a.view(np.uint8));return h.hexdigest()
def signature(model,cfg):
    """Do not include conductivity; everything else is frozen and audited."""
    h=hashlib.sha256()
    for name in SOURCE_FILES:h.update(name.encode());h.update((P/name).read_bytes())
    frozen={k:v for k,v in cfg.items() if k not in ('materials','boards','scope')}
    frozen['nonconductivity_constitutive']={k:{n:v for n,v in s.items() if n!='sigma_S_m'} for k,s in cfg['materials'].items()}
    h.update(json.dumps(frozen,sort_keys=True,separators=(',',':')).encode())
    for name in ('Fxyz','F','Fradii','Fshapes','Qxyz','Q','Qradii','Qshapes','plate_map','wire_foot','contact_raw'):
        a=np.ascontiguousarray(model[name]);h.update(name.encode());h.update(str(a.shape).encode());h.update(a.dtype.str.encode());h.update(a.view(np.uint8))
    return h.hexdigest()
def paired_solve(model,cfg,f,K,rad,gate_path):
    """Call only with a passing, same-signature, same-frequency PEC record."""
    from materials import server_only
    from solver import solve_loaded
    server_only();gate=json.loads(Path(gate_path).read_text(encoding='utf-8-sig'))
    if not gate.get('PEC_gate_passed',False):raise RuntimeError('PEC gate has not passed; material campaign is disabled')
    if gate.get('signature')!=signature(model,cfg):raise RuntimeError('Geometry/basis/integration/solver changed; redo PEC validation')
    if float(f) not in gate.get('validated_frequencies_Hz',[]):raise RuntimeError('This frequency is outside the verified PEC set')
    operators=gate.get('field_operators',{}).get(str(float(f)),{})
    if operators.get('K_sha256')!=array_hash(K) or operators.get('radiation_sha256')!=array_hash(rad):
        raise RuntimeError('Field operator differs from verified PEC; no material-dependent dynamic operator replacement is allowed')
    for key,limit in (('max_model_dB',1.),('max_model_deg',5.),('max_complex_relative_L2',.05),
                      ('max_model_refinement_dB',.2),('max_model_refinement_deg',1.5),
                      ('max_reference_refinement_dB',.15),('max_reference_refinement_deg',1.)):
        if key not in gate or not np.isfinite(gate[key]) or gate[key]>limit:raise RuntimeError('Failed or missing PEC evidence: '+key)
    specs=cfg['materials'];other=[{k:v for k,v in s.items() if k!='sigma_S_m'} for s in specs.values()]
    if any(s!=other[0] for s in other[1:]):raise ValueError('Pairing permits conductivity changes only')
    # Reuse the same physical K and the exact same model object, not rebuilt cases.
    results={}
    for board in ('PEC','AA','CC','AC','CA'):
        results[board]=solve_loaded(model,K,rad,board,f,specs,schur_check=False)
    return results
