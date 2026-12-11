"""Predeclared frequency sweep and numerical controls; no FEKO fitting."""
import os
for k in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS'):os.environ[k]='1'
from pathlib import Path
import platform,json,csv,time,hashlib,zipfile
import numpy as np
from scipy import linalg
assert platform.node().upper()=='DESKTOP-730NDTB'
import wire_reaction as w
import mtl as m
P=Path(__file__).resolve().parent
F=np.linspace(1e6,2.5e9,100);CHECKS=(0,26,27,30,54,58,82,86,99)
def save(name,v):
    (P/name).write_text(json.dumps(v,indent=2),encoding='utf8')
def csvsave(name,rows):
    with (P/name).open('w',newline='') as h:
        a=csv.DictWriter(h,fieldnames=list(rows[0]));a.writeheader();a.writerows(rows)
def port_impedance(K,D,f,L):
    Z=np.diag(np.r_[np.full(8,50.),np.zeros(4)])+1j*2*np.pi*f*L
    A=np.block([[K,D],[D.T,-Z]]);b=np.zeros((len(A),8));b[-12:-4,:]=-np.eye(8)
    r=np.maximum(abs(A).max(axis=1),1e-300);aa=A/r[:,None];c=np.maximum(abs(aa).max(axis=0),1e-300)
    x=linalg.solve(aa/c[None,:],b/r[:,None])/c[:,None]
    loaded=x[-12:-4,:];ZZ=linalg.solve(loaded,np.eye(8))-50*np.eye(8)
    return ZZ,float(linalg.norm(A@x-b)/linalg.norm(b))
def pec_K_D(f):
    # Same reference planes, log-section PEC parameters, zero plate impedance.
    n=4;K,D=m.network(f,'GI-MTL','AA');K=np.zeros_like(K)
    L,C=m.rv.old.pec_lc(m.dg.CONFIG);q,_=m.rv.exact_load_basis(m.dg.CONFIG,0)
    y=m.dg.section_admittance(1j*2*np.pi*f*(q.T@L@q),1j*2*np.pi*f*(q.T@C@q),.1,'modal')
    for st in (0,1):
        ids=np.arange(st*n,(st+2)*n);K[np.ix_(ids,ids)]+=y
    return K,D
def smax(Z):return float(linalg.svdvals(np.eye(8)-100*linalg.solve(Z+50*np.eye(8),np.eye(8)))[0])
def main():
    assert not (P/'full_models_started.json').exists(),'Do not relaunch'
    save('full_models_started.json',dict(epoch=time.time(),fitted=False,geometry_frozen=True))
    configurations=[('m10_dynamic',dict(modes=10,cells=40,qmain=8,qarm=16,qground=100),True,range(100)),('m10_static',dict(modes=10,cells=40,qmain=8,qarm=16,qground=100),False,range(100)),('m14_dynamic_check',dict(modes=14,cells=40,qmain=8,qarm=16,qground=100),True,CHECKS),('m14_fine_quad_check',dict(modes=14,cells=60,qmain=10,qarm=20,qground=140),True,CHECKS),('m10_no_end_charge_check',dict(modes=10,cells=40,qmain=8,qarm=16,qground=100,end_modes=False),True,CHECKS)]
    rows=[];checks=[];dynamic={};static={}
    for variant,kw,dynamic_kernel,indices in configurations:
        model=w.discretize(**kw);save(variant+'_discretization.json',{k:v for k,v in model.items() if not isinstance(v,np.ndarray)})
        for i in indices:
            f=F[i];Z,ck=w.impedance(model,f,dynamic_kernel);checks.append(dict(variant=variant,index=i,f_Hz=f,**ck))
            for mode in ('CM','DM'):rows.append(dict(method='Wire-Green-experimental',variant=variant,index=i,f_Hz=f,mode=mode,**w.observable(Z,mode)))
            if variant=='m10_dynamic':dynamic[i]=Z
            if variant=='m10_static':static[i]=Z
            if i%10==0 or variant.endswith('check'):print(variant,i,ck['S_max_singular'],flush=True)
        csvsave('wire_sweep.csv',rows);save('wire_checks.json',checks)
        del model
    L=np.array(json.loads((P.parent/'heterogeneous_center_grounded_full_20261123/endpoint_network.json').read_text())['L_H'])
    hybrid=[];hycheck=[];zmat={};basereplay=[]
    baseline=list(csv.DictReader((P.parent/'heterogeneous_center_grounded_full_20261123/mtl_responses.csv').open()))
    lookup={(r['method'],r['mode'],int(r['index'])):r for r in baseline if r['kind']=='AA' and r['variant']=='geometry_L'}
    for i,f in enumerate(F):
        K,D=pec_K_D(float(f));Zref,res=port_impedance(K,D,f,L)
        for method in ('DG-MTL','GI-MTL'):
            K,D=m.network(float(f),method,'AA');Zbase,rs=port_impedance(K,D,f,L)
            for mode in ('CM','DM'):
                obs=w.observable(Zbase,mode);rr=lookup[(method,mode,i)]
                vv=np.array([complex(obs[f'port{k+1}_real'],obs[f'port{k+1}_imag']) for k in range(8)]);vr=np.array([complex(float(rr[f'port{k+1}_real']),float(rr[f'port{k+1}_imag'])) for k in range(8)])
                basereplay.append(float(linalg.norm(vv-vr)/linalg.norm(vr)))
            variants={'full_geometry_Green_correction':Zbase+dynamic[i]-Zref,'static_geometry_Green_correction':Zbase+static[i]-Zref}
            # This third variant changes mutual coupling only and restores the
            # self radiation resistance. Its unmodelled self reactive correction
            # is explicit; do not claim a broadband causal macromodel.
            Zmut=Zbase.copy();Zmut[:4,4:]=dynamic[i][:4,4:];Zmut[4:,:4]=dynamic[i][4:,:4]
            for b in (slice(0,4),slice(4,8)):Zmut[b,b]+=dynamic[i][b,b].real
            variants['mutual_only_dynamic_diagnostic']=Zmut
            for variant,ZZ in variants.items():
                for mode in ('CM','DM'):hybrid.append(dict(method=method,variant=variant,index=i,f_Hz=f,mode=mode,**w.observable(ZZ,mode)))
                hycheck.append(dict(method=method,variant=variant,index=i,port_reciprocity_relative=float(linalg.norm(ZZ-ZZ.T)/max(linalg.norm(ZZ),1e-300)),S_max_singular=smax(ZZ),boundary_residual=rs))
            zmat[f'{method}_{i}']=dict(base_real=Zbase.real.tolist(),base_imag=Zbase.imag.tolist(),ref_real=Zref.real.tolist(),ref_imag=Zref.imag.tolist(),wire_dynamic_real=dynamic[i].real.tolist(),wire_dynamic_imag=dynamic[i].imag.tolist(),wire_static_real=static[i].real.tolist(),wire_static_imag=static[i].imag.tolist())
        if i%10==0:print('HYBRID',i,flush=True)
    csvsave('hybrid_sweep.csv',hybrid);save('hybrid_checks.json',hycheck);save('network_impedances.json',zmat)
    save('baseline_replay.json',dict(max_relative_port_difference=max(basereplay)))
    assert max(basereplay)<1e-9
    save('full_models_complete.json',dict(epoch=time.time(),wire_rows=len(rows),hybrid_rows=len(hybrid),fitted=False))
    print('FULL MODELS COMPLETE',flush=True)
if __name__=='__main__':main()
