"""Server-only physically grounded 50-ohm center-tap pilot, no old floating ports."""
import os
for key in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS'):os.environ[key]='1'
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor,as_completed
import sys,json,csv,gzip,platform,time,hashlib,zipfile
import numpy as np
import psutil
BASE=Path(__file__).resolve().parent;P=BASE/'attempt2';P.mkdir(exist_ok=True);sys.path.insert(0,str(BASE/'dependencies'))
import feko_base as fb
fb.ROOT=P;fb.FIELD=P/'field'
def save(name,x):fb.save(P/name,x)
def mesh(level):
    nx=30 if level=='M0' else 40
    xx=np.unique(np.round(np.r_[np.linspace(0,.24,nx+1),.02,.22,.12],12))
    yy=np.unique(np.round(np.r_[np.linspace(-.06,.06,nx+1),-.01,.01],12))
    pts=np.array([(x,y) for x in xx for y in yy]);tri=[];ny=len(yy)
    for i in range(len(xx)-1):
        for j in range(ny-1):
            a=i*ny+j;b=(i+1)*ny+j;tri.extend([(a,b,b+1),(a,b+1,a+1)])
    tri=np.array(tri);contacts=[]
    for x in (.02,.22):
        for y in (-.01,.01):
            ids=np.flatnonzero(np.linalg.norm(pts-[x,y],axis=1)<1e-13);assert len(ids)==1
            contacts.append(dict(x_m=x,y_m=y,vertex_index=int(ids[0]),incident_triangles=int(np.sum(np.any(tri==ids[0],axis=1)))))
    assert all(r['incident_triangles']==6 for r in contacts)
    return pts,tri,contacts
def input_text(job):
    level,kind,mode=job['level'],job['kind'],job['mode'];count=job.get('main_segments',48 if level=='M0' else (96 if level=='M3' else 64))
    lines=['** Grounded 50-ohm balanced center-tap; see PROTOCOL.md'];ys=[-.0111,-.0089,.0089,.0111]
    for c,y in enumerate(ys):
        for k in range(count+1):lines.append(f'DP: C{c}P{k} : : : : : {.02+.2*k/count:.17g} : {y:.17g} : .004')
        lines.extend(['IP: : : : : : .00055 : 1 : 1',f'LA: {100+c}'])
        lines.extend(f'BL: C{c}P{k} : C{c}P{k+1}' for k in range(count))
    lines.append('IP: : : : : : .000055 : 1 : 1');segment_metadata=[]
    for pair,cy in enumerate((-.01,.01)):
        for side,kend in enumerate((0,count)):
            x=.02+.2*side;n=f'N{pair}{side}'
            lines.append(f'DP: {n} : : : : : {x:.17g} : {cy:.17g} : .004')
            for leg in (0,1):
                lab=1+4*pair+2*side+leg;y=ys[2*pair+leg];ids=[n]
                for k in (1,2):
                    name=f'A{lab}P{k}';ids.append(name);lines.append(f'DP: {name} : : : : : {x:.17g} : {cy+(y-cy)*k/3:.17g} : .004')
                ids.append(f'C{2*pair+leg}P{kend}')
                for k in range(3):lines.extend([f'LA: {lab if k==1 else 900+lab}',f'BL: {ids[k]} : {ids[k+1]}'])
            ids=[];groundlab=700+2*pair+side
            ground_count=job.get('ground_segments',3)
            for k in range(ground_count):
                name=f'G{pair}{side}P{k}';ids.append(name);lines.append(f'DP: {name} : : : : : {x:.17g} : {cy:.17g} : {.004*k/ground_count:.17g}')
            ids.append(n);lines.append(f'LA: {groundlab}');lines.extend(f'BL: {ids[k]} : {ids[k+1]}' for k in range(ground_count))
    pts,tri,contacts=mesh(level);centres=pts[tri].mean(axis=1);surface=['VV:2','ME: 0 : 0']
    for half in (0,1):
        surface.append(f'LA: {500+half}')
        for tt in tri[(centres[:,0]<.12) if half==0 else (centres[:,0]>.12)]:
            a,b,c=pts[tt];surface.extend([f'DR: - : - : - : 0 : : {a[0]:.17g} : {a[1]:.17g} : 0 : 0',
                f'  : : : : : : {b[0]:.17g} : {b[1]:.17g} : 0',f'  : : : : : : {c[0]:.17g} : {c[1]:.17g} : 0'])
    cfm=fb.FIELD/(job['name']+'_ground.cfm');cfm.write_bytes(gzip.compress(('\n'.join(surface)+'\n').encode('ascii'),mtime=0))
    lines.extend([f'IN   8 1055  "{cfm.name}"','FP: 0 : 2','EG: 1 : 0 : 0 : : : 1e-6 : : : : : : : 0','PS: 0 : 0 : 3 : 1 : : 1','CG: -1 : : -1',
        'DI: 0 : : -1 : : : 1 : : : : 0 : 1000','DI: Aluminum : -1 : 3 : : : : 1 : 35000000 : 0','DI: CFRP : -1 : 3 : : : : 1 : 16500 : 0'])
    for half,mat in enumerate(kind):lines.append(f'SK: {500+half} : 3 : -1 : {"Aluminum" if mat=="A" else "CFRP"} : : .0013')
    lines.extend(f'LZ: {lab} : : : : 0 : 50 : 0' for lab in range(1,9))
    lines.extend(['PW: 0',f'A1: 0 : 1 : 0 : : : .5 : {180 if mode=="DM" else 0} : : : : 50',
        'A1: 1 : 2 : 0 : : : .5 : 0 : : : : 50',f'FR: 1 : 0 : : : : {job["f_Hz"]:.17g}','DA: : : : : 0','OS: 3','EN'])
    fb.save(fb.FIELD/(job['name']+'_geometry.json'),dict(contacts=contacts,triangles=len(tri),ground_labels=[700,701,702,703],source_phases_deg=[180 if mode=='DM' else 0,0]))
    return '\n'.join(lines)+'\n'
fb.input_text=input_text
fb.LUA_HEADER=fb.LUA_HEADER.replace('  for n,current in ipairs(config.SurfaceCurrents:Items()) do',
'''  for n,current in ipairs(config.WireCurrents:Items()) do
   current:ExportData(stem..'_wire'..n,pf.Enums.CurrentsExportTypeEnum.Both,2)
  end
  for n,current in ipairs(config.SurfaceCurrents:Items()) do''')
def parse(job):
    rows=sorted(csv.DictReader((fb.FIELD/(job['name']+'_loads.csv')).open()),key=lambda r:int(r['label'].replace('LZLoad','')))
    assert len(rows)==8
    vl=np.array([complex(float(r['voltage_real_V']),float(r['voltage_imag_V'])) for r in rows]);il=np.array([complex(float(r['current_real_A']),float(r['current_imag_A'])) for r in rows]);assert max(abs(vl-50*il))<1e-10
    es=np.array([-.5,.5] if job['mode']=='DM' else [.5,.5]);drive=es-vl[:2]
    vd=drive[1]-drive[0];vc=(drive[0]+drive[1])/2;Id=(il[1]-il[0])/2;Ic=il[0]+il[1]
    denom=vd if job['mode']=='DM' else vc
    vals=dict(drive_d=vd,drive_c=vc,Zin=vd/Id if job['mode']=='DM' else vc/Ic,
        Iground_near_loadsum=Ic,Iground_far_loadsum=il[2]+il[3])
    for name,inds in [('NEXT',(4,5)),('FEXT',(6,7))]:
        w=-vl[list(inds)];vals[name+'_d']=(w[1]-w[0])/denom;vals[name+'_c']=(w[1]+w[0])/(2*denom)
    row=dict(name=job['name'],kind=job['kind'],mode=job['mode'],level=job['level'],f_Hz=job['f_Hz'])
    for k,v in vals.items():row[k+'_real']=float(v.real);row[k+'_imag']=float(v.imag)
    return row
def main():
    assert platform.node().upper()=='DESKTOP-730NDTB';assert not (P/'started.json').exists();assert psutil.virtual_memory().available>64*2**30
    fb.FIELD.mkdir();save('started.json',dict(epoch=time.time(),host=platform.node()))
    jobs=[dict(name=f'{kind}_{mode}_{level}_1MHz',kind=kind,mode=mode,level=level,f_Hz=1e6) for kind in ('AA','AC') for mode in ('DM','CM') for level in ('M0','M1')]
    results=[]
    with ThreadPoolExecutor(max_workers=8) as pool:
        for f in as_completed([pool.submit(fb.run_one,j) for j in jobs]):results.append(f.result());save('progress.json',results)
    save('field_results.json',results);assert all(r['finished'] and r['returncode']==0 for r in results)
    fb.export(results,'pilot');rows=[parse(j) for j in jobs]
    with (P/'responses.csv').open('w',newline='') as h:
        w=csv.DictWriter(h,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    save('complete.json',dict(solves=len(rows),warning_cases=sum(bool(r['warnings']) for r in results),epoch=time.time()))
    files=[x for x in P.rglob('*') if x.is_file() and x.suffix in ('.py','.md','.json','.csv','.pre','.cfm','.out','.lua','.os','.ol','.log') and '__pycache__' not in str(x)]
    save('manifest.json',{str(x.relative_to(P)):hashlib.sha256(x.read_bytes()).hexdigest() for x in files})
    with zipfile.ZipFile(P/'evidence.zip','w',zipfile.ZIP_DEFLATED) as z:
        for x in files+[P/'manifest.json']:z.write(x,x.relative_to(P))
    print('COMPLETE',len(rows),flush=True)
if __name__=='__main__':main()
