"""Read-only reproducibility metadata; no numerical solve."""
from pathlib import Path
import sys,platform,json,os,time
import numpy,scipy,psutil
P=Path(__file__).resolve().parent
j={'epoch':time.time(),'host':platform.node(),'platform':platform.platform(),'python':sys.version,
 'numpy':numpy.__version__,'scipy':scipy.__version__,'psutil':psutil.__version__,
 'controller_thread_environment':'run_sweep.py explicitly sets OMP/MKL/OPENBLAS_NUM_THREADS=1 before import and child creation',
 'physical_cores':psutil.cpu_count(logical=False),'logical_cores':psutil.cpu_count(),
 'installed_memory_GiB':psutil.virtual_memory().total/2**30,'available_memory_at_snapshot_GiB':psutil.virtual_memory().available/2**30}
(P/'environment_snapshot.json').write_text(json.dumps(j,indent=2),encoding='utf-8');print(json.dumps(j))
