"""Archive all failed inputs and completed grounded-topology pilots."""
from pathlib import Path
import json,hashlib,zipfile
P=Path(__file__).resolve().parent
assert (P/'attempt2/complete.json').exists() and (P/'regular_mesh/complete.json').exists()
files=[p for p in P.rglob('*') if p.is_file() and p.suffix in ('.py','.md','.pre','.cfm','.out','.json','.csv','.lua','.os','.ol','.log') and '__pycache__' not in str(p) and p.name not in ('manifest.json','full_manifest.json')]
manifest={str(p.relative_to(P)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files}
(P/'full_manifest.json').write_text(json.dumps(manifest,indent=2))
with zipfile.ZipFile(P/'evidence_full.zip','w',zipfile.ZIP_DEFLATED) as z:
    for p in files:z.write(p,p.relative_to(P))
    z.write(P/'full_manifest.json','manifest.json')
print('ARCHIVED',len(files))
