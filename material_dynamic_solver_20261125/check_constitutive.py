"""Independent volume-quadrature check of the RT0 tensor material energy."""
import os
for key in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS'):os.environ[key]='4'
from pathlib import Path
import json
import numpy as np
from numpy.polynomial.legendre import leggauss
from geometry import build_model
from materials import server_only,material_matrix,inverse_contrast
P=Path(__file__).resolve().parent
def main():
    server_only();assert not (P/'constitutive_checks.json').exists(),'Do not overwrite'
    config=json.loads((P/'config_smoke.json').read_text());model=build_model(config);f=1e8
    theta=np.pi/6;U=np.array([[np.cos(theta),-np.sin(theta),0],[np.sin(theta),np.cos(theta),0],[0,0,1.]])
    tensor=U@np.diag([16500.,5500.,500.])@U.T
    specs={'A':dict(sigma_S_m=35000000.,eps_r=1.),'C':dict(sigma_S_m=tensor.tolist(),eps_r=3.)}
    rng=np.random.default_rng(20261125);coef=rng.normal(size=model['nb'])+1j*rng.normal(size=model['nb']);flux=model['plate_map']@coef
    q,w=leggauss(3);q=(q+1)/2;w=w/2;errors=[];powers=[]
    for kind in ('AA','CC','AC','CA'):
        M=material_matrix(model,kind,f,specs);value=np.vdot(coef,M@coef);direct=0j
        for cell in model['cells']:
            inv=inverse_contrast(specs[kind[cell['region']]],f);V=cell['volume']
            for i in range(3):
                for j in range(3):
                    for k in range(3):
                        pos=np.array([q[i],q[j],q[k]]);J=np.zeros(3,complex)
                        for rid,axis,side in cell['supports']:
                            J[axis]+=flux[rid]*(pos[axis] if side else 1-pos[axis])*cell['size'][axis]/V
                        direct+=w[i]*w[j]*w[k]*V*np.vdot(J,inv@J)
        error=abs(value-direct)/abs(direct);assert error<1e-12
        assert value.real>=0;errors.append(float(error));powers.append(dict(kind=kind,quadratic_form_real=float(value.real),quadrature_relative=float(error)))
    scalar=material_matrix(model,'CC',f,config['materials']);iso=dict(config['materials']);iso['C']=dict(sigma_S_m=(16500.*np.eye(3)).tolist(),eps_r=np.eye(3).tolist())
    equal=material_matrix(model,'CC',f,iso);rel=float(np.linalg.norm(scalar-equal)/np.linalg.norm(scalar));assert rel<1e-14
    result=dict(passed=True,max_independent_volume_energy_relative=max(errors),scalar_vs_isotropic_tensor_relative=rel,rotated_tensor_eigenvalues_S_m=np.linalg.eigvalsh(tensor).tolist(),cases=powers)
    (P/'constitutive_checks.json').write_text(json.dumps(result,indent=2),encoding='utf8');print(json.dumps(result,indent=2))
if __name__=='__main__':main()
