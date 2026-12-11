"""Stop only the owned slow integral evaluation; preserve its logs/configuration."""
from pathlib import Path
import json,time,platform
import psutil
assert platform.node().upper()=='DESKTOP-730NDTB'
P=Path(__file__).resolve().parent
audit=json.loads((P/'interval_cache_check.json').read_text());assert audit['relative_max_error']<1e-12
p=psutil.Process(20664)
assert Path(p.exe()).name.lower()=='python.exe'
assert any(Path(arg).name=='run_plate_refined_pec.py' for arg in p.cmdline())
assert Path(p.cwd()).resolve()==P.resolve()
record=dict(pid=p.pid,cmdline=p.cmdline(),created=p.create_time(),epoch=time.time(),reason='Equivalent cached interval evaluation verified; restart same geometry/current basis/constitutive settings under new output directory',equivalence_check=audit)
(P/'plate_refined/aborted_for_equivalent_cache.json').write_text(json.dumps(record,indent=2))
p.terminate();p.wait(timeout=30)
print('STOPPED ONLY OWNED SLOW EVALUATION',record['pid'],flush=True)
import run_plate_cached_pec
run_plate_cached_pec.main()
