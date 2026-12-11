"""Archive completed evidence. No field/model solves or process mutation."""
from pathlib import Path
import os,json,time,hashlib,zipfile,platform,collections
import psutil
P=Path(__file__).resolve().parent
assert platform.node().upper()=='DESKTOP-730NDTB'
def save(n,v):(P/n).write_text(json.dumps(v,indent=2),encoding='utf8')
active=[]
for proc in psutil.process_iter(['pid','name','cmdline','create_time']):
    if proc.pid==os.getpid():continue
    try:
        cwd=Path(proc.cwd()).resolve()
        if cwd==P or P in cwd.parents:
            active.append(dict(proc.info,cwd=str(cwd),status=proc.status()))
    except (psutil.NoSuchProcess,psutil.AccessDenied,OSError):pass
save('process_audit.json',dict(epoch=time.time(),scope=str(P),remaining_owned_processes=active))
assert not active,active
assert json.loads((P/'stage1_final_gate.json').read_text())['passed']
assert json.loads((P/'material_negative_gate.json').read_text())['negative_stop']
assert json.loads((P/'validation_closure.json').read_text())['scheduler_closed']
assert not list((P/'field').glob('*_B4_*_launch.json'))
save('validation_complete.json',dict(epoch=time.time(),PEC_CM_scope_passed=True,CFRP_broadband_material_correction_validated=False,GI_lowband_preliminary_only=True,B4_executed=False,finite_plate_three_level_convergence_completed=False,decision='Current hybrid not validated; no physical parameter refit',negative_stop_added_after_B2_before_B3_analysis=True))
# Native text inputs, reports and complex exports are archived; large binaries stay remote.
ext={'.py','.md','.json','.csv','.pre','.cfm','.out','.lua','.log','.err','.str','.ps1'}
files=[f for f in P.rglob('*') if f.is_file() and '__pycache__' not in f.parts and f.suffix.lower() in ext and f.name!='archive_manifest.json']
rows=[]
for f in sorted(files):
    rows.append(dict(path=f.relative_to(P).as_posix(),bytes=f.stat().st_size,sha256=hashlib.sha256(f.read_bytes()).hexdigest()))
save('archive_manifest.json',dict(files=rows,excluded='binary BOF, matrices, CFX and zip files retained server-side',extensions=dict(collections.Counter(Path(r['path']).suffix for r in rows))))
with zipfile.ZipFile(P/'results.zip','w',compression=zipfile.ZIP_DEFLATED,compresslevel=4) as z:
    for r in rows:z.write(P/r['path'],r['path'])
    z.write(P/'archive_manifest.json','archive_manifest.json')
print(json.dumps(dict(files=len(rows),uncompressed_bytes=sum(r['bytes'] for r in rows),zip_bytes=(P/'results.zip').stat().st_size,owned_remaining=len(active))))
