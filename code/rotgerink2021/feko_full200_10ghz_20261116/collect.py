"""Close and archive a completed native sweep. Never fabricate absent samples."""
from pathlib import Path
import json,csv,hashlib,zipfile,time,re
import psutil
P=Path(__file__).resolve().parent
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(4*1024*1024),b''):h.update(b)
 return h.hexdigest()
def wr(p,v):p.write_text(json.dumps(v,indent=2),encoding='utf-8')
s=json.loads((P/'state.json').read_text());assert s['status']!='running'
active=[]
for p in list((P/'field').glob('*_launch.json'))+list(P.glob('export_*_launch.json')):
 j=json.loads(p.read_text())
 try:
  q=psutil.Process(j['pid'])
  if abs(q.create_time()-j['start'])<30:active.append({'record':p.name,'pid':q.pid,'name':q.name()})
 except psutil.NoSuchProcess:pass
assert not active,active
wr(P/'closure.json',{'epoch':time.time(),'active_owned_processes':active,'unrelated_processes_modified':False})
config=json.loads((P/'config.json').read_text());rows=list(csv.DictReader((P/'responses.csv').open()))
accepted=[]
for row in rows:
 idx=int(row['index']);c=s['cases'][str(idx)];r=c['result']
 assert c['state']=='exported' and r['accepted'] and r['finished'] and r['returncode']==0
 if r['solution_method']=='MLFMM':assert r['last_residual']<=1e-6
 assert abs(float(row['f_Hz'])/config['frequencies_Hz'][idx]-1)<1e-13
 stem=P/'field'/r['name'];assert sha(Path(str(stem)+'.pre'))==r['pre_sha256']
 assert sha(Path(str(stem)+'_loads.csv'))==c['loads_sha256']
 txt=Path(str(stem)+'.out').read_text(errors='replace')
 extra={}
 for key,pattern in [('plate_loss_W',r'Total loss in triangles:\s*([\d.E+\-]+)'),('active_power_W',r'total active power:\s*([\d.E+\-]+)')]:
  m=re.search(pattern,txt);extra[key]=float(m.group(1)) if m else None
 accepted.append(dict(**r,**extra))
summary={'requested_count':200,'accepted_exported_count':len(accepted),'complete':len(accepted)==200,
 'wall_clock_limit_s':None,'elapsed_s':s['end_epoch']-s['start_epoch'],'cases':accepted,
 'failed_cases':[c for c in s['cases'].values() if c['state']!='exported'],
 'all_native_jobs_exited':True,'spatial_convergence_tested':False}
wr(P/'execution_summary.json',summary)
suffixes={'.pre','.cfm','.fek','.bof','.out','.str','.csv','.json','.log','.lua','.npz','.py','.ps1','.md'}
files=[p for p in P.rglob('*') if p.is_file() and p.suffix in suffixes and '__pycache__' not in p.parts
 and p.name not in {'collection.log','evidence_manifest.json','archive_result.json'}]
wr(P/'evidence_manifest.json',{p.relative_to(P).as_posix():sha(p) for p in files})
with zipfile.ZipFile(P/'evidence.zip','w',zipfile.ZIP_DEFLATED) as z:
 for p in files+[P/'evidence_manifest.json']:z.write(p,p.relative_to(P).as_posix())
meta={'files':len(files),'accepted_count':len(accepted),'complete':len(accepted)==200,
 'archive_bytes':(P/'evidence.zip').stat().st_size,'archive_sha256':sha(P/'evidence.zip')}
wr(P/'archive_result.json',meta);print(json.dumps(meta),flush=True)
