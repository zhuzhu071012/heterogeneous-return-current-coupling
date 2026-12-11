"""Local code/data integrity and release packaging only; no EM solve."""
from pathlib import Path
import ast,json,hashlib,re,zipfile
import numpy as np
P=Path(__file__).resolve().parent;R=P/'results'
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
manifest=json.loads((R/'manifest.json').read_text());bad=[n for n,h in manifest.items() if not (R/n).is_file() or sha(R/n)!=h];assert not bad,bad
core=['geometry.py','wire_basis.py','materials.py','kernels.py','layered.py','solver.py','validate_solver.py','run_project.py']
for n in core:assert sha(P/n)==sha(R/n),n
for f in P.glob('*.py'):ast.parse(f.read_text(encoding='utf-8-sig'),filename=str(f))
s=json.loads((R/'implementation_summary.json').read_text());assert not s['physical_accuracy_validated']
assert s['runs']['smoke_r2']['implementation_passed'] and s['runs']['quad_q2']['implementation_passed']
assert not s['runs']['smoke_r1']['implementation_passed']
assert all(v==0 for v in s['solver_refinement_loaded_matrix_max_changes'].values())
assert s['final_api_port_replay_relative']<1e-12 and s['constitutive']['passed']
assert not json.loads((R/'process_audit.json').read_text())['remaining_owned_processes']
state=np.load(R/'api_final_states.npz');assert all(np.isfinite(state[n]).all() for n in state.files)
for name in ('REPORT.md','README.md','IMPLEMENTATION.md','STATUS.md'):
    text=(P/name).read_text(encoding='utf-8-sig');assert not [v for v in text if ord(v)<32 and v not in '\n\r\t']
    missing=[v for v in re.findall(r'\]\(([^)]+)\)',text) if not v.startswith(('http:','https:')) and not (P/v).exists()];assert not missing,(name,missing)
v=dict(archive_files_verified=len(manifest),bad_hashes=bad,core_source_hashes_match_server=True,all_local_python_AST_passed=True,
    implementation_checks_passed=True,physical_accuracy_validated=False,spatial_convergence_completed=False,
    failed_check_history_preserved=True,solver_refinement_did_not_change_loaded_matrices=True,
    final_current_charge_arrays_finite=True,all_report_links_exist=True,owned_remaining_processes=0,
    raw_archive_sha256=sha(P/'results.zip'),scope='Working prototype only; observed CC CM 1MHz amplitude discrepancy about 20.6dB retained')
(P/'verification.json').write_text(json.dumps(v,indent=2),encoding='utf8')
local=[f for f in P.iterdir() if f.is_file() and f.suffix in ('.py','.md','.json','.ps1','.txt') and f.name!='analysis_manifest.json']
(P/'analysis_manifest.json').write_text(json.dumps({f.name:sha(f) for f in sorted(local)},indent=2),encoding='utf8')
# Complete source release, current documentation plus preserved server evidence.
with zipfile.ZipFile(P/'solver_release.zip','w',zipfile.ZIP_DEFLATED) as z:
    for f in local+[P/'analysis_manifest.json']:z.write(f,f.name)
    for f in R.iterdir():
        if f.is_file():z.write(f,'results/'+f.name)
print(json.dumps(v,indent=2));print('solver_release.zip bytes', (P/'solver_release.zip').stat().st_size)
