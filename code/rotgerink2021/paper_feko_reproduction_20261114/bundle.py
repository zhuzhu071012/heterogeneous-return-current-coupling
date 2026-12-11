"""Archive completed campaign inputs, native outputs, logs and hashes without deleting anything."""
from pathlib import Path
import hashlib,json,zipfile,time,os,psutil
P=Path(__file__).parent
assert os.environ.get('COMPUTERNAME')=='DESKTOP-730NDTB'
assert (P/'attempt3/pilot_done.json').exists()
assert (P/'curve/done.json').exists()
assert not (P/'evidence.zip').exists()
files=[];remote_only=[]
for p in sorted(P.rglob('*')):
    if not p.is_file() or '__pycache__' in p.parts or p.suffix=='.zip':continue
    name=p.relative_to(P).as_posix()
    if p.stat().st_size>100*1024**2:
        remote_only.append(dict(path=name,bytes=p.stat().st_size));continue
    files.append(p)
manifest={'created_epoch':time.time(),'files':[dict(path=p.relative_to(P).as_posix(),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in files],
          'large_files_retained_on_server':remote_only,'host':os.environ['COMPUTERNAME']}
proc=[]
for q in psutil.process_iter(['pid','name','cmdline']):
    if any(x in (q.info['name'] or '').lower() for x in ('feko','ansys','hfss')):proc.append(q.info)
manifest['field_processes_at_archive']=proc
(P/'manifest.json').write_text(json.dumps(manifest,indent=2))
with zipfile.ZipFile(P/'evidence.zip','x',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
    for p in files:z.write(p,p.relative_to(P).as_posix())
    z.write(P/'manifest.json','manifest.json')
print(json.dumps(dict(files=len(files),unarchived_large_files=remote_only,archive_bytes=(P/'evidence.zip').stat().st_size,sha256=hashlib.sha256((P/'evidence.zip').read_bytes()).hexdigest(),processes=proc)),flush=True)
