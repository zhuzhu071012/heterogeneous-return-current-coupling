"""Final evidence archive, preserving the earlier archive and its manifest."""
from pathlib import Path
import json,hashlib,zipfile,time,platform
assert platform.node().upper()=='DESKTOP-730NDTB'
P=Path(__file__).resolve().parent
assert (P/'radiation_consistent_complete.json').exists()
files=[x for x in P.rglob('*') if x.is_file() and x.suffix in ('.py','.md','.json','.csv','.pre','.cfm','.out','.bof','.lua','.log','.err','.os','.ol') and '__pycache__' not in str(x) and x.name not in ('manifest_r1.json','archive_r1_complete.json')]
manifest={x.relative_to(P).as_posix():hashlib.sha256(x.read_bytes()).hexdigest() for x in files}
(P/'manifest_r1.json').write_text(json.dumps(manifest,indent=2),encoding='utf8')
with zipfile.ZipFile(P/'results_r1.zip','w',zipfile.ZIP_DEFLATED) as z:
    for x in files+[P/'manifest_r1.json']:z.write(x,x.relative_to(P))
(P/'archive_r1_complete.json').write_text(json.dumps(dict(epoch=time.time(),items=len(files),zip_bytes=(P/'results_r1.zip').stat().st_size)))
print('FINAL ARCHIVE COMPLETE',len(files),flush=True)
