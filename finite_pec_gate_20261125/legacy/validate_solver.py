"""Server smoke/physical-identity checks. This is not FEKO accuracy validation."""
import os
for k in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS'):os.environ[k]='4'
from pathlib import Path
import argparse,platform,json,time,csv,warnings,hashlib,zipfile
import numpy as np
from scipy import linalg
from scipy.constants import mu_0,epsilon_0,c
from materials import server_only,material_matrix
from geometry import build_model
from kernels import radiation_matrix,assemble_field,self_coulomb
from solver import solve_loaded,scaled_solve
from layered import slab_reflection,reflected_dyadic,gi_surface_derivative
P=Path(__file__).resolve().parent
def save(path,v):
    dest=P/path;tmp=dest.with_suffix(dest.suffix+'.tmp');tmp.write_text(json.dumps(v,indent=2),encoding='utf8');os.replace(tmp,dest)
def csvsave(name,rows):
    with (P/name).open('w',newline='',encoding='utf8') as h:
        w=csv.DictWriter(h,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def kernel_identity_checks():
    server_only();f=1e6;length=.001;F=np.zeros((1,3,1));F[0,0,0]=length
    rad=radiation_matrix(np.zeros((1,3)),F,f,12,24)[0,0];eta=np.sqrt(mu_0/epsilon_0);expected=eta*(2*np.pi*f/c)**2*length**2/(6*np.pi)
    checks=dict(Hertzian_radiation_relative=abs(rad/expected-1))
    vals=[];rec=[];matched=[]
    for ff in (1e6,1e8,1.5e9):
        for alpha in (10.,100.,1000.):
            r=slab_reflection(0,alpha,ff,16500.,.0013,quasistatic=True);aa=gi_surface_derivative(alpha,ff,16500.,.0013)
            vals.append(abs((r['rTE']+1)/(2*alpha)*(alpha+aa)-1))
        kx,ky=21.,37.
        a=reflected_dyadic(kx,ky,.004,.006,ff,16500.,.0013);b=reflected_dyadic(-kx,-ky,.006,.004,ff,16500.,.0013)
        rec.append(linalg.norm(a-b.T)/linalg.norm(a))
        r=slab_reflection(kx,ky,ff,0.,.0013);matched.extend([abs(r['rTE']),abs(r['rTM'])])
    checks.update(GI_limit_integrand_relative=float(max(vals)),layered_reciprocity_relative=float(max(rec)),matched_layer_reflection_abs=float(max(matched)))
    # Scaling identity exercises actual weak self-cell integration, not fitted references.
    a=self_coulomb((.003,.004,.005));b=self_coulomb((.006,.008,.010));checks['volume_self_length_scaling_relative']=abs(2*b/a-1)
    assert max(checks.values())<1e-9,checks
    return checks
def main():
    server_only();parser=argparse.ArgumentParser();parser.add_argument('--config',default='config_smoke.json');parser.add_argument('--output',default='run');args=parser.parse_args()
    tag=args.output
    if '/' in tag or '\\' in tag:raise ValueError('Output tag must be a filename component')
    assert not (P/(tag+'_started.json')).exists(),'Do not rerun/overwrite completed or partial numerical work'
    cfg=json.loads((P/args.config).read_text(encoding='utf-8-sig'));tic=time.perf_counter()
    save(tag+'_started.json',dict(epoch=time.time(),host=platform.node(),config=cfg,scope='implementation checks, not converged FEKO validation',pid=os.getpid()))
    source={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in P.iterdir() if f.is_file() and f.suffix in ('.py','.json','.md','.ps1') and not f.name.endswith(('_started.json','_progress.json'))}
    save(tag+'_source_manifest.json',source)
    checks=kernel_identity_checks();save(tag+'_kernel_checks.json',checks)
    print('KERNEL IDENTITIES',json.dumps(checks),flush=True)
    model=build_model(cfg);save(tag+'_geometry.json',model['metadata']);print('GEOMETRY',json.dumps({k:v for k,v in model['metadata'].items() if k not in ('grid_edges_m','cell_centers_m','raw_face_metadata')}),flush=True)
    assert model['metadata']['contact_trace_relative']<1e-12
    assert model['metadata']['net_divergence_relative']<1e-8
    assert model['metadata']['divergence_first_moment_relative']<1e-6
    equal={'A':dict(sigma_S_m=16500.,eps_r=1.),'C':dict(sigma_S_m=16500.,eps_r=1.)}
    aa=material_matrix(model,'AA',1e8,equal);ac=material_matrix(model,'AC',1e8,equal)
    checks['equal_material_label_matrix_relative']=float(linalg.norm(aa-ac)/linalg.norm(aa));assert checks['equal_material_label_matrix_relative']<1e-13
    states={};allrows=[];allchecks=[];warning_rows=[]
    for index,f in enumerate(cfg['frequencies_Hz']):
        start=time.perf_counter()
        with warnings.catch_warnings(record=True) as ws:
            warnings.simplefilter('always');K,rad,kcheck=assemble_field(model,float(f),cfg['integration'])
        warning_rows.extend(dict(index=index,stage='field',message=str(v.message),category=v.category.__name__) for v in ws)
        kcheck['field_reciprocity_relative']=kcheck.pop('reciprocity_relative')
        high=radiation_matrix(model['Fxyz'],model['F'],float(f),cfg['integration']['radiation_theta']+8,cfg['integration']['radiation_phi']+16)
        kcheck['radiation_angular_refinement_relative']=float(linalg.norm(high-rad)/max(linalg.norm(high),1e-300))
        for kind in cfg['boards']:
            with warnings.catch_warnings(record=True) as ws:
                warnings.simplefilter('always');rows,check,state,mat=solve_loaded(model,K,rad,kind,float(f),cfg['materials'],schur_check=index==1)
            warning_rows.extend(dict(index=index,kind=kind,stage='solve',message=str(v.message),category=v.category.__name__) for v in ws)
            for row in rows:row['index']=index
            allrows.extend(rows);allchecks.append(dict(index=index,f_Hz=f,kind=kind,**kcheck,**check))
            for mode,st in state.items():
                for name,value in st.items():states[f'{kind}_{index}_{mode}_{name}']=value
            if index==1 and kind in ('PEC','CC'):states[f'{kind}_{index}_loaded_matrix']=mat['loaded'];states[f'{kind}_{index}_S']=mat['S']
            csvsave(tag+'_responses.csv',allrows);save(tag+'_checks.json',dict(kernel=checks,rows=allchecks,warnings=warning_rows))
        save(tag+'_progress.json',dict(frequency_done=index+1,frequencies=len(cfg['frequencies_Hz']),rows=len(allrows),last_frequency_seconds=time.perf_counter()-start,elapsed_seconds=time.perf_counter()-tic))
        print('FREQUENCY COMPLETE',index+1,len(allrows),round(time.perf_counter()-tic,3),flush=True)
    np.savez_compressed(P/(tag+'_states.npz'),**states)
    allfinite=all(np.isfinite(v) for r in allrows for v in r.values() if isinstance(v,(float,np.floating)))
    summary=dict(scope='Coarse implementation-only run; no FEKO accuracy/convergence claim',rows=len(allrows),seconds=time.perf_counter()-tic,all_finite=allfinite,
        max_residual=max(r['residual'] for r in allchecks),max_S_singular=max(r['max_S_singular'] for r in allchecks),
        max_reciprocity=max(r['reciprocity_relative'] for r in allchecks),max_Schur_difference=max(r.get('full_vs_same_system_Schur_relative',0) for r in allchecks),
        max_power_balance_relative=max(r['power_balance_relative'] for r in allrows),max_junction_flux_relative=max(r['junction_flux_relative'] for r in allrows),
        max_radiation_angular_change=max(r['radiation_angular_refinement_relative'] for r in allchecks),
        max_weak_vs_farfield_radiation_difference=max(r['weak_vs_farfield_radiation_relative'] for r in allchecks),warnings=len(warning_rows))
    summary['implementation_passed']=allfinite and summary['max_residual']<1e-8 and summary['max_Schur_difference']<1e-7 and summary['max_power_balance_relative']<1e-8 and summary['max_S_singular']<=1+1e-8 and summary['max_junction_flux_relative']<1e-10 and summary['max_radiation_angular_change']<1e-4
    save(tag+'_complete.json',summary);print('COMPLETE',json.dumps(summary),flush=True)
    assert summary['implementation_passed'],'Failed checks preserved; do not label as validated'
if __name__=='__main__':main()



