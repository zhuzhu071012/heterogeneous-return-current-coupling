"""Close an owned paused scheduler after a completed negative decision."""
from pathlib import Path
import json,time,psutil
P=Path(__file__).resolve().parent
assert json.loads((P/'material_negative_gate.json').read_text())['negative_stop']
r=json.loads((P/'scheduler_hold_B3.json').read_text());p=psutil.Process(r['pid'])
assert abs(p.create_time()-r['create_time'])<.01 and 'stage2_serial_r3.py' in ' '.join(p.cmdline()) and Path(p.cwd()).resolve()==P.resolve()
children=p.children(recursive=True)
assert not any('feko' in c.name().lower() or 'postfeko' in c.name().lower() for c in children),'An owned field process remains; do not close'
assert not list((P/'field').glob('*_B4_*_launch.json')),'B4 was launched; review status before stopping'
p.terminate();p.wait(timeout=10)
for c in children:
    try:
        if c.is_running() and c.name().lower()=='conhost.exe':c.terminate()
    except psutil.NoSuchProcess:pass
out=dict(epoch=time.time(),scheduler_pid=r['pid'],scheduler_closed=True,B4_executed=False,reason='Predeclared negative gate met; current CFRP material corrections not validated; no full three-level finite-plate convergence claim',B3_export_preserved=True)
(P/'validation_closure.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
