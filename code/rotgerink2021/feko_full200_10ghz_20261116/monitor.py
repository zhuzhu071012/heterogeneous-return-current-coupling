from pathlib import Path
import json,re,time,collections
P=Path(__file__).resolve().parent
s=json.loads((P/'state.json').read_text());counts=collections.Counter(c['state'] for c in s['cases'].values())
active=[]
for c in s['cases'].values():
 if c['state']=='running':
  p=P/'field'/(c['name']+'.launch.log');t=p.read_text(errors='replace')
  it=re.findall(r'^\s*(\d+) of (\d+)\s+([\d.E+\-]+)',t,re.M)
  lines=[x.strip() for x in t.splitlines() if x.strip() and '\x08' not in x]
  active.append({'index':c['index'],'GHz':c['f_Hz']/1e9,'seconds':round(time.time()-c['start_epoch']),
    'iteration':int(it[-1][0]) if it else None,'residual':float(it[-1][2]) if it else None,'stage':lines[-1] if lines else ''})
print(json.dumps({'status':s['status'],'counts':dict(counts),'elapsed_s':round(time.time()-s['start_epoch']),'active':active},ensure_ascii=False),flush=True)
if any(c['state'] in ('failed','exception','export_failed') for c in s['cases'].values()):
 print(json.dumps({'failures':[c for c in s['cases'].values() if c['state'] in ('failed','exception','export_failed')]},ensure_ascii=False),flush=True)
