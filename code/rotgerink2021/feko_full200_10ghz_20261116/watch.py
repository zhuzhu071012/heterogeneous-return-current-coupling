"""Compact read-only progress stream; exiting it never terminates field jobs."""
from pathlib import Path
import json,re,time,collections
P=Path(__file__).resolve().parent
while True:
 s=json.loads((P/'state.json').read_text());counts=collections.Counter(c['state'] for c in s['cases'].values())
 high=[]
 for c in s['cases'].values():
  if c['state']=='running' and c['f_Hz']>1.5e9:
   log=(P/'field'/(c['name']+'.launch.log')).read_text(errors='replace')
   it=re.findall(r'^\s*(\d+) of (\d+)\s+([\d.E+\-]+)',log,re.M)
   high.append([round(c['f_Hz']/1e9,4),int(it[-1][0]) if it else None,float(it[-1][2]) if it else None])
 print(json.dumps({'elapsed_min':round((time.time()-s['start_epoch'])/60,1),'status':s['status'],'counts':dict(counts),'active_high_GHz_iteration_residual':high}),flush=True)
 if s['status']!='running':break
 time.sleep(50)
