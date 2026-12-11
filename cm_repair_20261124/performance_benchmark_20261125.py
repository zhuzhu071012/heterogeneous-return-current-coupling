"""Server-only timings of existing algorithms; no parameter fitting."""
import os
for k in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS'):os.environ[k]='1'
from pathlib import Path
import time,json,platform
import numpy as np,psutil
assert platform.node().upper()=='DESKTOP-730NDTB'
import wire_reaction as w
import mtl as m
P=Path(__file__).resolve().parent
def main():
    target=P/'performance_20261125.json'
    assert not target.exists(),'Do not repeat completed benchmark'
    proc=psutil.Process();result=dict(host=platform.node(),logical_cpus=psutil.cpu_count(),physical_cpus=psutil.cpu_count(logical=False),threads_requested=1,frequencies=100,frequency_range_Hz=[1e6,2.5e9],basis=72,quadrature_points=2064,fit=False,stages={})
    L=np.array(json.loads((P/'baseline_L_for_timing.json').read_text())['L_H']) if (P/'baseline_L_for_timing.json').exists() else np.array(json.loads((P.parent/'heterogeneous_center_grounded_full_20261123/endpoint_network.json').read_text())['L_H'])
    F=np.linspace(1e6,2.5e9,100)
    def stage(label,fn):
        start=time.perf_counter();cpu0=time.process_time();out=fn()
        result['stages'][label]=dict(wall_s=time.perf_counter()-start,process_cpu_s=time.process_time()-cpu0,rss_at_end_MiB=proc.memory_info().rss/2**20)
        print(label,result['stages'][label],flush=True);return out
    def original(method):
        m.section.cache_clear()
        for f in F:
            K,D=m.network(float(f),method,'AA')
            for mode in ('CM','DM'):m.solve(K,D,f,L,mode)
    for method in ('GI-MTL','DG-MTL'):stage(method+'_original_100freq_DM_CM',lambda:original(method))
    model=stage('Green_geometry_setup',lambda:w.discretize(modes=10,cells=40,qmain=8,qarm=16,qground=100))
    def build():
        matrices=[]
        for i,f in enumerate(F):
            Z,_=w.impedance(model,f);matrices.append(Z)
            for mode in ('CM','DM'):w.observable(Z,mode)
            if i%25==0:print('Green timing',i,flush=True)
        return matrices
    matrices=stage('Green_PEC_100freq_DM_CM_with_checks',build)
    del model
    increments=json.loads((P/'material_increments.json').read_text())
    def combine():
        for i,Z in enumerate(matrices):
            for method in ('DG-MTL','GI-MTL'):
                d=increments[f'{method}_{i}'];ZZ=Z+np.array(d['material_increment_real'])+1j*np.array(d['material_increment_imag'])
                for mode in ('CM','DM'):w.observable(ZZ,mode)
    stage('combine_precomputed_material_increments_100freq_both_methods',combine)
    def cached():
        for repetition in range(10):
            for Z in matrices:
                for mode in ('CM','DM'):w.observable(Z,mode)
    stage('cached_Z_100freq_DM_CM_repeated_10times',cached)
    result['limitations']=['Import/startup/CSV I/O excluded','One run per stage, not a statistical benchmark','Green cost includes reciprocity, radiation eigenvalue and S singular-value checks','Material increment first-build cost NOT included in precomputed-combination stage','Cached-network reuse is also available to ordinary MTL','Wall and process CPU times recorded; no comparison with FEKO parallel campaign wall time']
    target.write_text(json.dumps(result,indent=2),encoding='utf8')
    print('BENCHMARK COMPLETE',flush=True)
if __name__=='__main__':main()
