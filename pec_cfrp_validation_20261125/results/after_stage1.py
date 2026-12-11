"""Sequential gate: do not start CFRP while PEC verification is incomplete."""
import os
for k in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS'):os.environ[k]='1'
from pathlib import Path
import time,json
P=Path(__file__).resolve().parent
while not (P/'refine18_complete.json').exists():time.sleep(5)
import stage1_gate_refined
stage1_gate_refined.main()
gate=json.loads((P/'stage1_final_gate.json').read_text())
if not gate['passed']:
    print('PEC GATE FAILED; CFRP STAGE NOT STARTED',flush=True)
else:
    print('PEC GATE PASSED; STARTING CFRP STAGE',flush=True)
    import stage2
    stage2.main()
