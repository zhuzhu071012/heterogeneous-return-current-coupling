"""Read existing results and resume exports only. Never launches field solves."""
from pathlib import Path
import json,csv,platform
assert platform.node().upper()=='DESKTOP-730NDTB'
import run_controls as r
P=Path(__file__).resolve().parent

def main():
    jobs=json.loads((P/'control_results.json').read_text())
    assert len(jobs)==118,(len(jobs),'Field completion not established; no solve auto-relaunch')
    assert all(j['finished'] and j['returncode']==0 for j in jobs)
    rows=[];pending=[]
    for j in jobs:
        stem=P/'field'/j['name'];path=Path(str(stem)+'_sp.csv')
        try:
            parsed=r.c.parse(stem,j)
        except (OSError,AssertionError,ValueError):pending.append(j);continue
        rows.extend(dict(plane=j['plane'],**row) for row in parsed)
    (P/'export_resume_status.json').write_text(json.dumps(dict(total=len(jobs),need_export=len(pending))))
    for start in range(0,len(pending),20):
        batch=pending[start:start+20]
        r.sp_export.export(['field/'+j['name'] for j in batch],f'resumed_export_{start:03d}')
        for j in batch:
            rows.extend(dict(plane=j['plane'],**row) for row in r.c.parse(P/'field'/j['name'],j))
    assert len(rows)==236
    with (P/'control_responses.csv').open('w',newline='') as h:
        w=csv.DictWriter(h,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    print('EXPORT RESUME COMPLETE',len(rows),flush=True)
if __name__=='__main__':main()
