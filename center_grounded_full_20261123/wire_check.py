"""Two independent main-wire discretization controls near first AA CM feature."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import csv,json
import campaign as c
from sp_export import export
p=c.p;P=c.P;p.P=P;p.fb.ROOT=P;p.fb.FIELD=P/'field'
p.mesh=lambda level:c.grid('M2')
p.fb.input_text=lambda j:c.input_text(dict(j,level='M3'))
jobs=[dict(name=f'AA_W96_i{i:03d}',kind='AA',index=i,mode='DM',level='W96',f_Hz=float(c.np.linspace(1e6,2.5e9,100)[i])) for i in (26,29)]
with ThreadPoolExecutor(max_workers=2) as pool:results=list(pool.map(p.fb.run_one,jobs))
assert all(r['finished'] and r['returncode']==0 for r in results)
export(['field/'+j['name'] for j in jobs],'wire_check_export')
rows=[]
for j in jobs:rows.extend(c.parse(P/'field'/j['name'],j))
with (P/'wire_responses.csv').open('w',newline='') as h:
 w=csv.DictWriter(h,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
(P/'wire_results.json').write_text(json.dumps(results,indent=2));print('WIRE CHECK COMPLETE',flush=True)
