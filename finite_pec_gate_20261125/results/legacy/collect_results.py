"""Read-only provenance/results audit and archive; no EM model solves."""
from pathlib import Path
import json,time,platform,hashlib,csv,zipfile,os,sys
import psutil
import numpy as np
import scipy
P=Path(__file__).resolve().parent
assert platform.node().upper()=='DESKTOP-730NDTB'
def save(name,v):(P/name).write_text(json.dumps(v,indent=2),encoding='utf8')
def read(name):return json.loads((P/name).read_text())
def rows(name):return list(csv.DictReader((P/name).open()))
def cv(r,k):return complex(float(r[k+'_real']),float(r[k+'_imag']))
def main():
    for tag in ('smoke_r2','quad_q2','api_final'):
        assert (P/(tag+'_complete.json')).exists(),tag+' not complete'
    runs={tag:read(tag+'_complete.json') for tag in ('smoke_r1','smoke_r2','quad_q2')}
    api=read('api_final_complete.json');assert api['implementation_passed']
    constitutive=read('constitutive_checks.json');assert constitutive['passed']
    data=np.load(P/'api_final_states.npz');ncell=read('api_final_geometry.json')['cells'];api_shapes={}
    for mode in ('CM','DM'):
        key=f'CC_0_{mode}_plate_cell_center_J_A_m2';assert data[key].shape==(ncell,3) and np.isfinite(data[key]).all()
        keyq=f'CC_0_{mode}_plate_cell_charge_density_C_m3';assert data[keyq].shape==(ncell,) and np.isfinite(data[keyq]).all()
        api_shapes[mode]=dict(current=list(data[key].shape),charge=list(data[keyq].shape))
    replay=[]
    for r in rows('api_final_responses.csv'):
        ref=next(v for v in rows('quad_q2_responses.csv') if v['kind']=='CC' and v['mode']==r['mode'] and abs(float(v['f_Hz'])-float(r['f_Hz']))<1e-6)
        a=np.array([cv(r,f'port{k}') for k in range(1,9)]);b=np.array([cv(ref,f'port{k}') for k in range(1,9)]);replay.append(float(np.linalg.norm(a-b)/np.linalg.norm(b)))
    assert max(replay)<1e-12,'Adding current/charge output changed port solution'
    before=np.load(P/'smoke_r1_states.npz');after=np.load(P/'smoke_r2_states.npz');unchanged={}
    for key in before.files:
        if key.endswith('loaded_matrix'):
            unchanged[key]=float(np.max(abs(before[key]-after[key])))
            assert unchanged[key]==0.,'Physics matrix changed during solver refinement'
    comparison=[]
    for coarse in rows('smoke_r2_responses.csv'):
        fine=next((r for r in rows('quad_q2_responses.csv') if r['index']==coarse['index'] and r['kind']==coarse['kind'] and r['mode']==coarse['mode']),None)
        if not fine:continue
        for ch in (('NEXT_d','FEXT_d') if coarse['mode']=='DM' else ('NEXT_c','FEXT_c')):
            a,b=cv(fine,ch),cv(coarse,ch);comparison.append(dict(kind=coarse['kind'],mode=coarse['mode'],f_Hz=float(coarse['f_Hz']),channel=ch,coarse_dB=float(20*np.log10(abs(b))),fine_dB=float(20*np.log10(abs(a))),change_dB=float(20*np.log10(abs(a/b))),phase_change_deg=float(np.angle(a/b,deg=True))))
    with (P/'quadrature_changes.csv').open('w',newline='') as h:
        w=csv.DictWriter(h,fieldnames=list(comparison[0]));w.writeheader();w.writerows(comparison)
    refpath=P.parent/'heterogeneous_center_grounded_full_20261123/feko_responses.csv'
    ref=list(csv.DictReader(refpath.open()));refrows=[]
    for tag in ('smoke_r2','quad_q2'):
        for row in rows(tag+'_responses.csv'):
            if row['kind']=='PEC':continue
            old=next((r for r in ref if r['kind']==row['kind'] and r['variant']=='M2' and r['mode']==row['mode'] and abs(float(r['f_Hz'])-float(row['f_Hz']))<1e-6),None)
            if old is None:continue
            for ch in (('NEXT_d','FEXT_d') if row['mode']=='DM' else ('NEXT_c','FEXT_c')):
                a,b=cv(row,ch),cv(old,ch);refrows.append(dict(run=tag,kind=row['kind'],mode=row['mode'],channel=ch,f_Hz=float(row['f_Hz']),prototype_dB=float(20*np.log10(abs(a))),FEKO_dB=float(20*np.log10(abs(b))),error_dB=float(20*np.log10(abs(a/b))),phase_error_deg=float(np.angle(a/b,deg=True))))
    if refrows:
        with (P/'unvalidated_reference_diagnostic.csv').open('w',newline='') as h:
            w=csv.DictWriter(h,fieldnames=list(refrows[0]));w.writeheader();w.writerows(refrows)
    active=[]
    for proc in psutil.process_iter(['pid','name','cmdline','create_time']):
        if proc.pid==os.getpid():continue
        try:
            cwd=Path(proc.cwd()).resolve()
            if cwd==P or P in cwd.parents:active.append(dict(proc.info,cwd=str(cwd),status=proc.status()))
        except (psutil.NoSuchProcess,psutil.AccessDenied,OSError):pass
    save('process_audit.json',dict(epoch=time.time(),remaining_owned_processes=active));assert not active,active
    runtime=dict(python=sys.version.split()[0],numpy=np.__version__,scipy=scipy.__version__,machine=platform.node())
    summary=dict(runtime=runtime,runs=runs,final_api=api,constitutive=constitutive,final_api_shapes=api_shapes,final_api_port_replay_relative=max(replay),solver_refinement_loaded_matrix_max_changes=unchanged,quadrature_max_abs_dB_change=max(abs(r['change_dB']) for r in comparison),quadrature_max_phase_change_deg=max(abs(r['phase_change_deg']) for r in comparison),
        matched_FEKO_diagnostic_rows=len(refrows),matched_reference_sha256=hashlib.sha256(refpath.read_bytes()).hexdigest(),
        physical_accuracy_validated=False,spatial_convergence_completed=False,new_FEKO_solves=0,scope='Code implementation with coarse finite-volume/contact approximations; no 100-point physical accuracy claim')
    save('implementation_summary.json',summary)
    files=[f for f in P.iterdir() if f.is_file() and f.suffix in ('.py','.ps1','.json','.csv','.npz','.md','.log','.err','.txt') and f.name not in ('manifest.json','collect_results.py.log','collect_results.py.err')]
    save('manifest.json',{f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted(files)})
    with zipfile.ZipFile(P/'results.zip','w',zipfile.ZIP_DEFLATED) as z:
        for f in files+[P/'manifest.json']:z.write(f,f.name)
    print(json.dumps(dict(files=len(files),archive_bytes=(P/'results.zip').stat().st_size,run_passed={k:v['implementation_passed'] for k,v in runs.items()},physical_accuracy_validated=False,quadrature_max_abs_dB_change=summary['quadrature_max_abs_dB_change'],owned_remaining=len(active))))
if __name__=='__main__':main()
