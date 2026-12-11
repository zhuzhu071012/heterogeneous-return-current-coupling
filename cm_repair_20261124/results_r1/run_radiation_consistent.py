"""R1: physical smooth dynamic kernel; preserve all r0 data, no eigen clipping."""
import os
for k in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS'):os.environ[k]='1'
from pathlib import Path
import platform,json,time
import numpy as np
assert platform.node().upper()=='DESKTOP-730NDTB'
import run_full_models as r
P=Path(__file__).resolve().parent
def main():
    assert not (P/'radiation_consistent_complete.json').exists()
    inc=json.loads((P/'material_increments.json').read_text());wire=[];checks=[];matched=[];mchecks=[];zsaved={}
    configs=[('dynamic_r1_m10',dict(modes=10,cells=40,qmain=8,qarm=16,qground=100),range(100)),('dynamic_r1_m14',dict(modes=14,cells=40,qmain=8,qarm=16,qground=100),r.CHECKS),('dynamic_r1_m14_fine',dict(modes=14,cells=60,qmain=10,qarm=20,qground=140),r.CHECKS),('dynamic_r1_no_end_charge',dict(modes=10,cells=40,qmain=8,qarm=16,qground=100,end_modes=False),r.CHECKS)]
    for variant,kw,indices in configs:
        model=r.w.discretize(**kw)
        for i in indices:
            f=r.F[i];Z,ck=r.w.impedance(model,f);checks.append(dict(variant=variant,index=i,f_Hz=f,**ck))
            for mode in ('CM','DM'):wire.append(dict(method='Wire-Green-experimental',variant=variant,index=i,f_Hz=f,mode=mode,**r.w.observable(Z,mode)))
            if variant=='dynamic_r1_m10':
                zsaved[str(i)]=dict(real=Z.real.tolist(),imag=Z.imag.tolist())
                for method in ('DG-MTL','GI-MTL'):
                    dd=inc[f'{method}_{i}'];delta=np.array(dd['material_increment_real'])+1j*np.array(dd['material_increment_imag']);ZZ=Z+delta
                    for mode in ('CM','DM'):matched.append(dict(method=method,variant='matched_dynamic_Green_r1',index=i,f_Hz=f,mode=mode,**r.w.observable(ZZ,mode)))
                    mchecks.append(dict(method=method,index=i,S_max_singular=r.smax(ZZ),port_reciprocity_relative=float(np.linalg.norm(ZZ-ZZ.T)/max(np.linalg.norm(ZZ),1e-300))))
            if i%20==0 or variant!='dynamic_r1_m10':print(variant,i,ck['minimum_radiation_eigenvalue_ohm'],flush=True)
        r.csvsave('wire_sweep_r1.csv',wire);r.save('wire_checks_r1.json',checks)
        del model
    r.csvsave('matched_sweep_r1.csv',matched);r.save('matched_checks_r1.json',mchecks);r.save('wire_impedances_r1.json',zsaved)
    r.save('radiation_consistent_complete.json',dict(epoch=time.time(),wire_rows=len(wire),matched_rows=len(matched),eigenvalue_clipping=False,fitted=False,kernel='1/sqrt(R0^2+a_eff^2)+(exp(-jkR0)-1)/R0, exact smooth limit at R0=0'))
    print('RADIATION CONSISTENT COMPLETE',flush=True)
if __name__=='__main__':main()
