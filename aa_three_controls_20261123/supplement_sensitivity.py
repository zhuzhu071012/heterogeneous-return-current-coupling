"""Full-band characterization of failed endpoint controls; do not select a fit."""
import platform,time,zipfile,hashlib
from pathlib import Path
import run_study as r
from end_network import extract
P=Path(__file__).resolve().parent
assert platform.node().upper()=='DESKTOP-730NDTB'
assert not (P/'full_sensitivity_started.json').exists()
r.save('full_sensitivity_started.json',dict(epoch=time.time(),reason='Baseline endpoint failed predeclared controls; characterize full-band effect, retain original baseline'))
rows=[]
for name,e in [('cut1p5625',extract(stub=.0015625,nlead=1)),('cut6p25',extract(stub=.00625,nlead=4)),('lead4_arm2',extract(nlead=4,narm=2))]:
    for index,f in enumerate(r.FREQ):
        a,x,res=r.endpoint_solve(f,e)
        rows.append(dict(control=name,index=index,f_Hz=f,residual=res,**a))
    print('SENSITIVITY',name,'100 points',flush=True)
r.csvsave('full_sensitivity.csv',rows)
r.save('full_sensitivity_complete.json',dict(rows=len(rows),epoch=time.time(),baseline_replaced=False))
files=[p for p in P.rglob('*') if p.is_file() and p.suffix in ('.py','.md','.json','.csv','.npz') and '__pycache__' not in str(p) and p.name not in ('manifest.json','full_manifest.json')]
r.save('full_manifest.json',{str(p.relative_to(P)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files})
with zipfile.ZipFile(P/'evidence_full.zip','w',zipfile.ZIP_DEFLATED) as z:
    for p in files:z.write(p,p.relative_to(P))
    z.write(P/'full_manifest.json','manifest.json')
print('COMPLETE FULL SENSITIVITY',len(rows),flush=True)
