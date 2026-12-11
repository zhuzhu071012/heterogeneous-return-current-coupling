from pathlib import Path
import json,csv,time,sys
import campaign as c
from sp_export import export
P=Path(__file__).resolve().parent
finished=[json.loads(x.read_text()) for x in (P/'field').glob('*_result.json')]
accepted=[j for j in finished if j['finished'] and j['returncode']==0]
pending=[j for j in accepted if not (P/'field'/(j['name']+'_sp.csv')).exists()]
if pending:export(['field/'+j['name'] for j in pending],'snapshot_'+str(int(time.time())))
rows=[]
for j in accepted:rows.extend(c.parse(P/'field'/j['name'],j))
with (P/'preview.csv').open('w',newline='') as h:
    w=csv.DictWriter(h,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
print('PREVIEW',len(rows),'rows',flush=True)
