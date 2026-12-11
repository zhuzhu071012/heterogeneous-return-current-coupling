"""Archive existing artifacts only. No solves."""
from pathlib import Path
import json,hashlib,zipfile,time,platform
assert platform.node().upper()=='DESKTOP-730NDTB'
P=Path(__file__).resolve().parent
assert (P/'controls_complete.json').exists() and (P/'matched_reference_complete.json').exists()
files=[x for x in P.rglob('*') if x.is_file() and x.suffix in ('.py','.md','.json','.csv','.pre','.cfm','.out','.bof','.lua','.log','.err','.os','.ol') and '__pycache__' not in str(x) and x.name not in ('manifest.json','archive_complete.json')]
manifest={x.relative_to(P).as_posix():hashlib.sha256(x.read_bytes()).hexdigest() for x in files}
(P/'manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf8')
with zipfile.ZipFile(P/'results.zip','w',zipfile.ZIP_DEFLATED) as z:
    for x in files+[P/'manifest.json']:z.write(x,x.relative_to(P))
(P/'archive_complete.json').write_text(json.dumps(dict(epoch=time.time(),items=len(files),zip_bytes=(P/'results.zip').stat().st_size)))
print('ARCHIVE COMPLETE',len(files),flush=True)
