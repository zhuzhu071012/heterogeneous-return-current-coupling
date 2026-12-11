"""Archive completed experiments only; no field or model solve."""
from pathlib import Path
import hashlib,json,zipfile
P=Path(__file__).resolve().parent
assert (P/'complete.json').exists() and (P/'supplement_r165/complete.json').exists()
files=[x for x in P.rglob('*') if x.is_file() and x.suffix.lower() in ('.py','.md','.pre','.cfm','.out','.json','.csv','.log','.lua') and '__pycache__' not in str(x) and x.name not in ('manifest.json','final_manifest.json')]
manifest={str(x.relative_to(P)):hashlib.sha256(x.read_bytes()).hexdigest() for x in files}
(P/'final_manifest.json').write_text(json.dumps(manifest,indent=2))
with zipfile.ZipFile(P/'evidence_final.zip','w',zipfile.ZIP_DEFLATED) as z:
    for x in files:z.write(x,x.relative_to(P))
    z.write(P/'final_manifest.json','manifest.json')
print('ARCHIVED',len(files))
