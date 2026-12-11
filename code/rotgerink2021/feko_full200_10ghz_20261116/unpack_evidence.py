from pathlib import Path
import sys,json,zipfile,hashlib
P=Path(__file__).resolve().parent;E=P/'evidence';E.mkdir(exist_ok=True)
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(4*1024*1024),b''):h.update(b)
 return h.hexdigest()
digest=sha(P/'evidence.zip');assert digest==sys.argv[1]
with zipfile.ZipFile(P/'evidence.zip') as z:
 for info in z.infolist():assert (E/info.filename).resolve().is_relative_to(E.resolve())
 z.extractall(E)
m=json.loads((E/'evidence_manifest.json').read_text())
for n,h in m.items():assert (E/n).resolve().is_relative_to(E.resolve()) and sha(E/n)==h,n
(P/'archive_verification.json').write_text(json.dumps({'verified_files':len(m),'archive_sha256':digest,'all_passed':True},indent=2),encoding='utf-8')
print(json.dumps({'verified_files':len(m),'all_passed':True}))
