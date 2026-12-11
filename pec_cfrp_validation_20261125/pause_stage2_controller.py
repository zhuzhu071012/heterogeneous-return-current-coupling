"""Pause only this campaign's scheduler; let its field processes continue."""
import psutil,json,time
from pathlib import Path
P=Path(__file__).resolve().parent
assert (P/'stage2_B2_feko.csv').exists()
p=psutil.Process(31164);assert 'stage2_serial_r3.py' in ' '.join(p.cmdline());assert Path(p.cwd()).resolve()==P.resolve()
record=dict(pid=p.pid,create_time=p.create_time(),epoch=time.time(),cmdline=p.cmdline(),reason='B2 completed; evaluate numerical accelerator before scheduling more expensive fine grids; field children left running',children=[dict(pid=c.pid,create_time=c.create_time(),cmdline=c.cmdline()) for c in p.children(recursive=True)])
(P/'scheduler_pause.json').write_text(json.dumps(record,indent=2));p.suspend();print('OWN SCHEDULER PAUSED; FIELD JOBS CONTINUE',flush=True)
