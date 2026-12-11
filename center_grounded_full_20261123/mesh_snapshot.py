import campaign as c
from sp_export import export
import csv,json
jobs=[json.loads(x.read_text()) for x in (c.P/'field').glob('*M3*result.json')]
assert len(jobs)==4 and all(j['finished'] and j['returncode']==0 for j in jobs)
export(['field/'+j['name'] for j in jobs],'mesh_preview_export')
rows=[]
for j in jobs:rows.extend(c.parse(c.P/'field'/j['name'],j))
with (c.P/'mesh_preview.csv').open('w',newline='') as h:
 w=csv.DictWriter(h,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
print('MESH EXPORT COMPLETE',flush=True)
