"""Archive completed numerical evidence; no field assembly or solve."""
from pathlib import Path
import json,hashlib,zipfile,platform
P=Path(__file__).resolve().parent
assert platform.node().upper()=='DESKTOP-730NDTB'
required=['repair_complete.json','wire_refined/complete.json','plate_cached/complete.json','plate_finer/complete.json','boundary_layers/complete.json','slab_cfie_complete.json','slab_m4_complete.json','slab_isolation_complete.json']
assert all((P/n).exists() for n in required),'Do not archive a still-running required campaign'
excluded={'bundle.zip','results.zip','manifest.json'}
retained=[q for q in P.rglob('*') if q.is_file() and (q.suffix=='.npy' or (q.name.startswith('state_') and q.suffix=='.npz'))]
(P/'remote_retained_arrays.json').write_text(json.dumps({str(q.relative_to(P)):dict(bytes=q.stat().st_size,sha256=hashlib.sha256(q.read_bytes()).hexdigest()) for q in retained},indent=2),encoding='utf8')
files=[q for q in P.rglob('*') if q.is_file() and '__pycache__' not in str(q) and q.name not in excluded and q not in retained and q.suffix in ('.py','.md','.txt','.json','.csv','.pre','.cfm','.out','.log','.err','.lua','.npz','.png')]
# Large raw static potential is retained on server, projected matrices/states are archived.
manifest={str(q.relative_to(P)):dict(sha256=hashlib.sha256(q.read_bytes()).hexdigest(),bytes=q.stat().st_size) for q in files}
(P/'manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf8')
with zipfile.ZipFile(P/'results.zip','w',zipfile.ZIP_DEFLATED) as z:
    for q in files+[P/'manifest.json']:z.write(q,q.relative_to(P))
print('ARCHIVED',len(files),'files', (P/'results.zip').stat().st_size,'bytes',flush=True)
