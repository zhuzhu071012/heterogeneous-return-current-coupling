"""Small source/algebra/quadrature audit, authorized server only. No MTL sweep."""
import os
for key in ('MKL_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS'):
    os.environ[key] = '1'
import hashlib
import json
import platform
import time
from pathlib import Path
import numpy as np
import scipy
from gi_source import (MU0, decay, surface_decay, surface_decay_original21,
                       surface_decay_boundary, ground_impedance)


def main():
    if platform.node().upper() != 'DESKTOP-730NDTB':
        raise RuntimeError('Numerical work restricted to authorized server')
    root = Path(__file__).resolve().parent
    out = root/'gi_results'
    out.mkdir(exist_ok=False)
    tic = time.perf_counter()
    cfg = json.loads((root/'config.json').read_text(encoding='utf-8'))
    f = np.array([1e5, 1e6, 1e7, 31.08e6, 1e8, 2e8])
    alpha = np.geomspace(1e-4, 1e4, 21)
    t, sigma = cfg['ground_thickness_m'], cfg['ground_conductivity_S_m']
    maxima = dict(eq21_relative=0., interface_relative=0., homogeneous_relative=0.,
                  zero_thickness_relative=0., thick_layer_relative=0.)
    for freq in f:
        w = 2*np.pi*freq
        for a in alpha:
            z = surface_decay(a, w, t, sigma)
            maxima['eq21_relative'] = max(maxima['eq21_relative'], float(abs(z-surface_decay_original21(a,w,t,sigma))/abs(z)))
            maxima['interface_relative'] = max(maxima['interface_relative'], float(abs(z-surface_decay_boundary(a,w,t,sigma))/abs(z)))
            q = decay(a,w,sigma)
            maxima['homogeneous_relative'] = max(maxima['homogeneous_relative'],float(abs(surface_decay(a,w,t,sigma,sigma)-q)/abs(q)))
            maxima['zero_thickness_relative'] = max(maxima['zero_thickness_relative'],float(abs(surface_decay(a,w,0.,sigma)-a)/a))
            thick_t = 30/q.real
            maxima['thick_layer_relative'] = max(maxima['thick_layer_relative'],float(abs(surface_decay(a,w,thick_t,sigma)-q)/abs(q)))
    d, a = cfg['pair_center_separation_m'],cfg['intrapair_separation_m']
    x = np.array([-d/2-a/2,-d/2+a/2,d/2-a/2,d/2+a/2])
    xy = np.column_stack((x,np.full(4,cfg['wire_height_above_ground_top_m'])))
    Z, checks, timing = [], [], []
    for freq in f:
        before = time.perf_counter()
        zg, error = ground_impedance(xy,freq,t,sigma)
        zf, ef = ground_impedance(xy,freq,t,sigma,epsabs=1e-12,upper=60.,split=True)
        Z.append(zf)
        checks.append({'f_Hz':float(freq), 'quadrature_relative_fro':float(np.linalg.norm(zg-zf)/np.linalg.norm(zf)),
                       'quadrature_absolute_max_ohm_m':float(np.max(abs(zg-zf))),
                       'estimated_quadrature_error_max_ohm_m':float(ef.max()),
                       'minimum_eigenvalue_ReZg_ohm_m':float(np.linalg.eigvalsh(zf.real).min()),
                       'reciprocity_absolute_ohm_m':float(np.max(abs(zf-zf.T)))})
        timing.append(time.perf_counter()-before)
    np.savez_compressed(out/'ground_impedance.npz', f_Hz=f,xy_m=xy,Zg_ohm_m=np.array(Z))
    passed = (max(maxima.values()) < 1e-9 and
              max(c['quadrature_relative_fro'] for c in checks)<1e-8 and
              min(c['minimum_eigenvalue_ReZg_ohm_m'] for c in checks)>-1e-10)
    report = {'scope':'Equation-source, algebra, interface boundary, limits and quadrature checks only',
              'source_model':'Wedepohl1966 Eq8/21 equal-mu finite slab with sigma_below=0; n1=alpha',
              'literal_rotgerink_eq13_implemented':False,'fullwave_validation':False,
              'mtl_frequency_sweep_run':False,'implementation_checks_pass':bool(passed),
              'algebra_and_limits_max':maxima,'matrix_checks':checks,
              'frequency_seconds':timing,'total_seconds':time.perf_counter()-tic,
              'host':platform.node(),'python':platform.python_version(),'numpy':np.__version__,'scipy':scipy.__version__,
              'input_sha256':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in
                              (root/'gi_source.py',Path(__file__),root/'config.json')}}
    (out/'checks.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    print(json.dumps(report,indent=2),flush=True)
    if not passed:
        raise RuntimeError('GI source checks failed; evidence retained')


if __name__ == '__main__':
    main()
