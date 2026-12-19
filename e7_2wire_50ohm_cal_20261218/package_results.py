"""Check deliverables and package only analysis output, excluding cache and raw inputs."""
from pathlib import Path
import zipfile,json,hashlib,re
d=Path(__file__).resolve().parent
files=[p for p in sorted(d.iterdir()) if p.suffix.lower() in {'.csv','.npz','.py','.md','.json','.html','.pdf','.png'} and p.name not in {'check.png','compare_check.png'}]+list(sorted((d/'s4p').glob('*.s4p')))
for p in files:
 if p.suffix=='.py':compile(p.read_text(encoding='utf-8-sig'),str(p),'exec')
data=json.loads((d/'summary.json').read_text(encoding='utf-8'))
assert len(data['metadata'])==16 and len(data['formal_error'])==768 and len(data['contrast_error'])==192
for n,x in data['input_sha256'].items():assert hashlib.sha256((d.parent/n).read_bytes()).hexdigest()==x
assert len(list((d/'s4p').glob('*.s4p')))==12
for link in re.findall(r'\]\(([^)]+)\)',(d/'REPORT.md').read_text(encoding='utf8')):
 if not link.startswith('https://') and link!='s4p/':assert d/link in files,link
z=d/'E7_review_20261218.zip'
with zipfile.ZipFile(z,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=5) as arc:
 for p in files:arc.write(p,p.relative_to(d.parent))
with zipfile.ZipFile(z) as arc:assert arc.testzip() is None
print(len(files),'files',z.stat().st_size,'bytes; package, input hashes, syntax, local links and tables OK')
