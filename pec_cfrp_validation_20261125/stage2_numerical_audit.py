"""Independent loaded-admittance block solve of the same hybrid definition."""
import os
for k in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS'):os.environ[k]='1'
from pathlib import Path
import platform,json,csv
import numpy as np
from scipy import linalg
assert platform.node().upper()=='DESKTOP-730NDTB'
import mtl as m
import wire_reaction as w
P=Path(__file__).resolve().parent;OLD=P.parent/'heterogeneous_cm_repair_20261124';FULL=P.parent/'heterogeneous_center_grounded_full_20261123'
def scaled(A,b):
    r=np.maximum(abs(A).max(axis=1),1e-300);aa=A/r[:,None];c=np.maximum(abs(aa).max(axis=0),1e-300)
    return linalg.solve(aa/c[None,:],b/r)/c
def main():
    zz=json.loads((P/'stage1_refined18_Z.json').read_text());refs=json.loads((OLD/'material_increments.json').read_text());Le=np.array(json.loads((FULL/'endpoint_network.json').read_text())['L_H']);target=list(csv.DictReader((P/'stage2_models.csv').open()));lookup={(r['method'],int(r['index'])):r for r in target if r['mode']=='CM'};checks=[]
    for i,f in enumerate(np.linspace(1e6,2.5e9,100)):
        Zg=np.array(zz[str(i)]['real'])+1j*np.array(zz[str(i)]['imag']);R=50*np.eye(8);e=np.r_[.5,.5,np.zeros(6)]
        for method in ('DG-MTL','GI-MTL'):
            K,D=m.network(float(f),method,'CC');Z=np.diag(np.r_[np.full(8,50.),np.zeros(4)])+1j*2*np.pi*f*Le;A=np.block([[K,D],[D.T,-Z]]);b=np.zeros((len(A),8));b[-12:-4]=-np.eye(8)
            rr=np.maximum(abs(A).max(axis=1),1e-300);aa=A/rr[:,None];cc=np.maximum(abs(aa).max(axis=0),1e-300);x=linalg.solve(aa/cc[None,:],b/rr[:,None])/cc[:,None];Y=x[-12:-4]
            Zm=linalg.solve(Y,np.eye(8))-R
            direct,_=m.solve(K,D,f,Le,'CM');replay=w.observable(Zm,'CM')
            d=refs[f'{method}_{i}'];Z0=np.array(d['reference_real'])+1j*np.array(d['reference_imag']);Y0=linalg.solve(Z0+R,np.eye(8));I=np.eye(8);O=np.zeros((8,8));B=np.block([[Zg+R,I,-I],[-I,Y,O],[-I,O,Y0]])
            sol=scaled(B,np.r_[e,np.zeros(16)]);ip=sol[:8];vp=e-50*ip;den=(vp[0]+vp[1])/2
            h=[(vp[4]+vp[5])/(2*den),(vp[6]+vp[7])/(2*den)];t=lookup[(method,i)]
            checks.append(dict(method=method,index=i,CC_MTL_loadedY_condition=float(np.linalg.cond(Y)),roundtrip_max_relative_CM_transfer=max(abs(complex(replay[k+'_real'],replay[k+'_imag'])-complex(direct[k+'_real'],direct[k+'_imag']))/max(abs(complex(direct[k+'_real'],direct[k+'_imag'])),1e-300) for k in ('NEXT_c','FEXT_c')),hybrid_augmented_max_relative_CM_transfer=max(abs(v-complex(float(t[k+'_real']),float(t[k+'_imag'])))/max(abs(complex(float(t[k+'_real']),float(t[k+'_imag']))),1e-300) for v,k in zip(h,('NEXT_c','FEXT_c'))),augmented_residual=float(linalg.norm(B@sol-np.r_[e,np.zeros(16)])/linalg.norm(e))))
    out=dict(max_MTL_roundtrip=max(r['roundtrip_max_relative_CM_transfer'] for r in checks),max_hybrid_augmented_difference=max(r['hybrid_augmented_max_relative_CM_transfer'] for r in checks),max_augmented_residual=max(r['augmented_residual'] for r in checks),max_loadedY_condition=max(r['CC_MTL_loadedY_condition'] for r in checks),rows=checks)
    (P/'stage2_numerical_audit.json').write_text(json.dumps(out,indent=2));print(json.dumps({k:v for k,v in out.items() if k!='rows'},indent=2))
if __name__=='__main__':main()
