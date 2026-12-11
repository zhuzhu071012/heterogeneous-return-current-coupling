"""Resume the owned scheduler, then hold it between B3 and B4 for review."""
from pathlib import Path
import psutil,json,time,csv
P=Path(__file__).resolve().parent
r=json.loads((P/'scheduler_pause.json').read_text());p=psutil.Process(r['pid'])
assert abs(p.create_time()-r['create_time'])<.01 and 'stage2_serial_r3.py' in ' '.join(p.cmdline())
p.resume();print('OWN SCHEDULER RESUMED; WAITING B3 EXPORT',flush=True)
while True:
    if not p.is_running():raise RuntimeError('Scheduler ended before B3 export')
    f=P/'stage2_B3_feko.csv'
    if f.exists():
        try:
            rows=list(csv.DictReader(f.open()))
            if len(rows)==48 and all(row.get('FEXT_c_imag') is not None for row in rows):break
        except (OSError,csv.Error):pass
    time.sleep(.02)
p.suspend()
children=[dict(pid=c.pid,create_time=c.create_time(),cmdline=c.cmdline()) for c in p.children(recursive=True)]
(P/'scheduler_hold_B3.json').write_text(json.dumps(dict(pid=p.pid,create_time=p.create_time(),epoch=time.time(),children=children,reason='B3 export complete; assess numerical uncertainty before B4'),indent=2))
print('B3 COMPLETE; OWN SCHEDULER HELD BEFORE B4',flush=True)
