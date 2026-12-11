"""Server-only equivalence audit; frozen predictions and kernel remain unchanged."""
import os
for key in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS'):os.environ[key]='1'
from pathlib import Path
import platform,json,csv,warnings,collections,time
import numpy as np
from scipy import linalg
assert platform.node().upper()=='DESKTOP-730NDTB'
import mtl as m,wire_reaction as w,gi_source as gi
import run_four_boards_r2 as run
P=Path(__file__).resolve().parent;I=P/'inputs'
def ports(r):return np.array([complex(float(r[f'port{k}_real']),float(r[f'port{k}_imag'])) for k in range(1,9)])
def main():
    assert not (P/'tanh_audit.json').exists()
    orig=gi.surface_decay;stable_warnings=[];primitive=[];checks=[];tic=time.perf_counter()
    def stable(alpha,omega,thickness,sigma,sigma_below=0.):
        q=gi.decay(alpha,omega,sigma);qb=gi.decay(alpha,omega,sigma_below)
        em1=np.expm1(-2*q*thickness);th=-em1/(2+em1)
        return q*(qb+q*th)/(q+qb*th)
    alpha=np.r_[0.,np.geomspace(1e-8,7500.,400)]
    for sigma in (3.5e7,16500.):
        for f in np.linspace(1e6,2.5e9,100):
            with warnings.catch_warnings():
                warnings.simplefilter('ignore',RuntimeWarning);a=orig(alpha,2*np.pi*f,.0013,sigma)
            b=stable(alpha,2*np.pi*f,.0013,sigma)
            primitive.append(float(np.max(abs(a-b)/np.maximum(abs(b),1e-300))))
    source=json.loads((P/'complete.json').read_text());wc=collections.Counter((r['method'],r['kind'],r['index'],r['message'],r['category']) for r in source['warnings'])
    targets=list(csv.DictReader((P/'unified_predictions.csv').open()));lookup={(r['kind'],r['mode'],int(r['index'])):r for r in targets if r['method']=='GI-MTL'}
    zz=json.loads((I/'dynamic_PEC_Z.json').read_text());refs=json.loads((I/'material_references.json').read_text());L=np.array(json.loads((I/'endpoint_network.json').read_text())['L_H'])
    gi.surface_decay=stable;m.section.cache_clear()
    for i,f in enumerate(np.linspace(1e6,2.5e9,100)):
        zg=np.array(zz[str(i)]['real'])+1j*np.array(zz[str(i)]['imag']);r=refs[f'GI-MTL_{i}'];z0=np.array(r['reference_real'])+1j*np.array(r['reference_imag'])
        for kind in m.KINDS:
            with warnings.catch_warnings(record=True) as ws:
                warnings.simplefilter('always');K,D=m.network(float(f),'GI-MTL',kind);zm,_,_=run.port_model(K,D,float(f),L)
            stable_warnings.extend(dict(kind=kind,index=i,message=str(v.message)) for v in ws)
            for mode in ('DM','CM'):
                p=w.observable(zg+zm-z0,mode);t=lookup[kind,mode,i]
                checks.append(dict(kind=kind,mode=mode,index=i,port_relative=float(linalg.norm(ports(p)-ports(t))/linalg.norm(ports(t))),max_transfer_absolute=max(abs(complex(p[k+'_real'],p[k+'_imag'])-complex(float(t[k+'_real']),float(t[k+'_imag']))) for k in ('NEXT_d','FEXT_d','NEXT_c','FEXT_c'))))
    out=dict(scope='Equivalent expm1 tanh audit only; no physical/kernel/parameter change to frozen outputs',primitive_max_relative=max(primitive),max_full_port_relative=max(r['port_relative'] for r in checks),max_transfer_absolute=max(r['max_transfer_absolute'] for r in checks),stable_warning_count=len(stable_warnings),original_warning_count=len(source['warnings']),grouped_original_warnings=[dict(method=k[0],kind=k[1],index=k[2],message=k[3],category=k[4],count=v) for k,v in sorted(wc.items())],stable_warnings=stable_warnings,checks=checks,seconds=time.perf_counter()-tic)
    out['passed']=out['primitive_max_relative']<1e-12 and out['max_full_port_relative']<1e-10 and not stable_warnings
    (P/'tanh_audit.json').write_text(json.dumps(out,indent=2),encoding='utf8')
    print(json.dumps({k:v for k,v in out.items() if k not in ('checks','grouped_original_warnings','stable_warnings')},indent=2));assert out['passed']
if __name__=='__main__':main()
