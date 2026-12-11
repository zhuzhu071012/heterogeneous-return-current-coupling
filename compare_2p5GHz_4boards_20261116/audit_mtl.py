"""Read completed phasors and audit the large-argument GI tanh evaluation."""
import os
for key in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS'):os.environ[key]='1'
from pathlib import Path
import sys,csv,json,warnings,platform
import numpy as np

root=Path(__file__).resolve().parent
assert platform.node().upper()=='DESKTOP-730NDTB'
sys.path.insert(0,str(root/'dependencies'))
import gi_source

rows=list(csv.DictReader((root/'mtl_responses.csv').open()))
finite=all(np.isfinite(float(row[key])) for row in rows for key in row if key.endswith(('_real','_imag')))
checks=json.loads((root/'mtl_checks.json').read_text())
all_checks_finite=all(np.isfinite(row[key]) for row in checks for key in ('V_relative','I_relative','NEXT_cross','FEXT_cross'))
differences=[];warning_count=0
for frequency in np.linspace(1e6,2.5e9,100):
    for sigma in (16500.,3.5e7):
        omega=2*np.pi*frequency
        for alpha in (0.,1.,125.,1250.,7500.):
            q=gi_source.decay(alpha,omega,sigma)
            argument=q*.0013
            # Re(argument)>20 gives an omitted tanh correction smaller than 9e-18.
            stable_tanh=1.+0j if argument.real>20 else np.tanh(argument)
            stable=q*(alpha+q*stable_tanh)/(q+alpha*stable_tanh)
            with warnings.catch_warnings(record=True) as caught:
                warnings.simplefilter('always')
                original=gi_source.surface_decay(alpha,omega,.0013,sigma)
            warning_count+=len(caught)
            assert np.isfinite(original.real) and np.isfinite(original.imag)
            differences.append(float(abs(stable-original)/max(abs(original),1e-300)))
result=dict(phasor_rows=len(rows),all_phasors_finite=finite,all_checks_finite=all_checks_finite,
    max_V_crosscheck=max(row['V_relative'] for row in checks),max_I_crosscheck=max(row['I_relative'] for row in checks),
    tanh_audit_points=len(differences),tanh_warning_count=warning_count,max_surface_decay_relative_difference=max(differences),
    explanation='Large-real-part complex tanh saturation evaluated against its stable limit. Original completed responses retained.')
assert finite and all_checks_finite
(root/'mtl_audit.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print(json.dumps(result))
