from pathlib import Path
import json,hashlib,zipfile,time
P=Path(__file__).resolve().parent
assert (P/'solves_complete.json').exists()
for r in json.loads((P/'field_results.json').read_text()):
 for what in ('wire','surface'):assert (P/'field'/(r['name']+f'_{what}_full.csv')).stat().st_size>1000
files=[p for p in P.rglob('*') if p.is_file() and p.suffix in ('.py','.md','.csv','.json','.pre','.cfm','.out','.log','.err','.lua') and '__pycache__' not in str(p) and p.name not in ('manifest.json','complete.json','finalize.py.log','finalize.py.err')]
(P/'manifest.json').write_text(json.dumps({str(p.relative_to(P)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files},indent=2))
(P/'complete.json').write_text(json.dumps(dict(epoch=time.time(),field_cases=9,manifest_items=len(files)),indent=2))
with zipfile.ZipFile(P/'results.zip','w',zipfile.ZIP_DEFLATED) as z:
 for p in files+[P/'manifest.json',P/'complete.json']:z.write(p,p.relative_to(P))
print('ARCHIVE COMPLETE',len(files),flush=True)
