"""Archive this completed pilot with a per-file SHA-256 manifest."""
from pathlib import Path
import hashlib
import json
import platform
import zipfile

root = Path(__file__).resolve().parent
assert platform.node().upper() == 'DESKTOP-730NDTB'
assert (root/'attempt2'/'sweep_results.json').exists()
assert (root/'currents'/'results.json').exists()
assert not (root/'evidence.zip').exists()
files = sorted(path for path in root.rglob('*') if path.is_file() and '__pycache__' not in path.parts
               and path.name not in ('evidence.zip','evidence_manifest.json','archive_sha256.json'))
records = [{'path':path.relative_to(root).as_posix(),'bytes':path.stat().st_size,
            'sha256':hashlib.sha256(path.read_bytes()).hexdigest()} for path in files]
manifest = root/'evidence_manifest.json'
manifest.write_text(json.dumps(records,indent=2),encoding='utf-8')
with zipfile.ZipFile(root/'evidence.zip','w',compression=zipfile.ZIP_DEFLATED) as archive:
    for path in files+[manifest]:
        archive.write(path,path.relative_to(root).as_posix())
result = dict(files=len(records),bytes=(root/'evidence.zip').stat().st_size,
              sha256=hashlib.sha256((root/'evidence.zip').read_bytes()).hexdigest())
(root/'archive_sha256.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print(json.dumps(result))
