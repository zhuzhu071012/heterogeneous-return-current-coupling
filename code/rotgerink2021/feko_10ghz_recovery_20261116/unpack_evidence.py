"""Verify a server-produced archive and every declared member before postprocessing."""
from pathlib import Path
import hashlib,json,zipfile,sys
P=Path(__file__).resolve().parent;z=P/'evidence.zip';E=P/'evidence';E.mkdir(exist_ok=True)
digest=hashlib.sha256(z.read_bytes()).hexdigest();assert digest==sys.argv[1]
with zipfile.ZipFile(z) as a:
 for item in a.infolist():
  target=(E/item.filename).resolve();assert target.is_relative_to(E.resolve()),item.filename
 a.extractall(E)
manifest=json.loads((E/'evidence_manifest.json').read_text())
for name,h in manifest.items():
 target=(E/name).resolve();assert target.is_relative_to(E.resolve())
 assert hashlib.sha256(target.read_bytes()).hexdigest()==h,name
(P/'archive_verification.json').write_text(json.dumps({'archive_sha256':digest,'verified_files':len(manifest),'all_passed':True},indent=2),encoding='utf-8')
print(json.dumps({'archive_sha256':digest,'verified_files':len(manifest),'all_passed':True}))
