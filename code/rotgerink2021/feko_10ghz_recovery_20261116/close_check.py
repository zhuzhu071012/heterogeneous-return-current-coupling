"""Read-only closure check for this campaign's recorded process identities."""
import json,time,psutil
from pathlib import Path
P=Path(__file__).resolve().parent
active=[];checked=[]
for p in sorted((P/'field').glob('*_launch.json')):
 j=json.loads(p.read_text());pid=j['pid'];item={'record':p.name,'pid':pid,'start':j['start']}
 try:
  q=psutil.Process(pid)
  same=abs(q.create_time()-j['start'])<30
  item.update(same_process_present=same,current_name=q.name())
  if same:active.append(item)
 except psutil.NoSuchProcess:item['same_process_present']=False
 checked.append(item)
for p in P.glob('*_extension.json'):
 j=json.loads(p.read_text());assert 'monitor_finished_epoch' in j,p
 try:
  q=psutil.Process(j['controller_pid'])
  if abs(q.create_time()-j['controller_created'])<1:active.append({'controller':j['controller_pid'],'status':q.status()})
 except psutil.NoSuchProcess:pass
result={'epoch':time.time(),'owned_active_processes':active,'checked':checked,'unrelated_processes_modified':False}
(P/'closure.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print(json.dumps(result));assert not active,'Wait for this campaign exports and monitors to exit'
