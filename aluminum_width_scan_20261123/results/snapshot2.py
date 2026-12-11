"""Export completed cases only while the width campaign continues."""
import time,json,csv
import run_width as w
from sp_export import export
P=w.P
jobs=[json.loads(p.read_text()) for p in (P/'field').glob('*_result.json')]
accepted=[j for j in jobs if j['finished'] and j['returncode']==0]
todo=[j for j in accepted if not (P/'field'/(j['name']+'_sp.csv')).exists()]
if todo:export(['field/'+j['name'] for j in todo],'snapshot_'+str(int(time.time())))
rows=[]
for j in accepted:
 for r in w.c.parse(P/'field'/j['name'],j):rows.append(dict(width_mm=j['width_mm'],**r))
for r in csv.DictReader((P/'baseline/feko_responses.csv').open()):
 if r['kind']=='AA' and r['variant']=='M2':rows.append(dict(width_mm=120,**r))
w.csvsave('preview.csv',rows);print('PREVIEW ROWS',len(rows),flush=True)
