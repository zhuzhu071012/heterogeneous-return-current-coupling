"""Independent conformal grid avoids narrow insertion cells at ground contacts."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor,as_completed
import csv,json,platform
import numpy as np
import pilot_r1 as p
BASE=Path(__file__).resolve().parent
assert platform.node().upper()=='DESKTOP-730NDTB'
p.P=BASE/'regular_mesh';assert not p.P.exists();p.P.mkdir();p.fb.ROOT=p.P;p.fb.FIELD=p.P/'field';p.fb.FIELD.mkdir()
def regular(level):
    xx=np.round(np.linspace(0,.24,61),12);yy=np.round(np.linspace(-.06,.06,61),12)
    pts=np.array([(x,y) for x in xx for y in yy]);tri=[]
    for i in range(60):
        for j in range(60):
            a=i*61+j;b=(i+1)*61+j;tri.extend([(a,b,b+1),(a,b+1,a+1)])
    tri=np.array(tri);contacts=[]
    for x in (.02,.22):
        for y in (-.01,.01):
            ids=np.flatnonzero(np.linalg.norm(pts-[x,y],axis=1)<1e-13);assert len(ids)==1
            contacts.append(dict(x_m=x,y_m=y,vertex_index=int(ids[0]),incident_triangles=int(np.sum(np.any(tri==ids[0],axis=1)))))
    assert all(r['incident_triangles']==6 for r in contacts)
    return pts,tri,contacts
p.mesh=regular
jobs=[dict(name=f'{kind}_{mode}_M2_1MHz',kind=kind,mode=mode,level='M2',f_Hz=1e6) for kind in ('AA','AC') for mode in ('DM','CM')]
results=[]
with ThreadPoolExecutor(max_workers=4) as pool:
    for f in as_completed([pool.submit(p.fb.run_one,j) for j in jobs]):results.append(f.result());p.save('progress.json',results)
p.save('field_results.json',results);assert all(r['returncode']==0 and r['finished'] for r in results)
p.fb.export(results,'regular');rows=[p.parse(j) for j in jobs]
with (p.P/'responses.csv').open('w',newline='') as h:
    w=csv.DictWriter(h,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
p.save('complete.json',dict(solves=4,warning_cases=sum(bool(r['warnings']) for r in results)))
print('REGULAR COMPLETE',flush=True)
