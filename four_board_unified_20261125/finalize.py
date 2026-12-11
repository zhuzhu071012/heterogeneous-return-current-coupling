"""Read-only evidence/process audit and final archive, no model solves."""
from pathlib import Path
import os,json,hashlib,zipfile,time,platform,collections
import psutil
P=Path(__file__).resolve().parent
assert platform.node().upper()=='DESKTOP-730NDTB'
def save(n,v):(P/n).write_text(json.dumps(v,indent=2),encoding='utf8')
summary=json.loads((P/'complete.json').read_text());ws=summary.pop('warnings');summary['original_warning_count']=len(ws)
summary['warning_groups']=dict(collections.Counter(r['message'] for r in ws));summary['tanh_equivalence_audit']=json.loads((P/'tanh_audit.json').read_text())['passed']
save('summary_compact.json',summary)
assert summary['implementation_checks_passed'] and summary['tanh_equivalence_audit']
active=[]
for proc in psutil.process_iter(['pid','name','cmdline','create_time']):
    if proc.pid==os.getpid():continue
    try:
        cwd=Path(proc.cwd()).resolve()
        if cwd==P or P in cwd.parents:active.append(dict(proc.info,cwd=str(cwd),status=proc.status()))
    except (psutil.NoSuchProcess,psutil.AccessDenied,OSError):pass
save('process_audit.json',dict(epoch=time.time(),remaining_owned_processes=active));assert not active,active
old=P/'manifest.json'
if old.exists() and not (P/'core_manifest.json').exists():(P/'core_manifest.json').write_bytes(old.read_bytes())
files=[f for f in P.rglob('*') if f.is_file() and f.suffix in ('.py','.md','.json','.csv','.ps1','.log','.err') and '__pycache__' not in f.parts and f.name not in ('manifest.json','finalize.py.log','finalize.py.err')]
save('manifest.json',{f.relative_to(P).as_posix():hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted(files)})
with zipfile.ZipFile(P/'results.zip','w',zipfile.ZIP_DEFLATED,compresslevel=4) as z:
    for f in files+[P/'manifest.json']:z.write(f,f.relative_to(P))
print(json.dumps(dict(archive_files=len(files),zip_bytes=(P/'results.zip').stat().st_size,owned_remaining=len(active),summary={k:v for k,v in summary.items() if k not in ('warning_groups',)}),indent=2))
