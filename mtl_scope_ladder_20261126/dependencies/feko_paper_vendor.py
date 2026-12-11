"""Server-only finite thin-isotropic-sheet reconstruction of Rotgerink Fig.6."""
import os
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):os.environ[k]='1'
from pathlib import Path
import sys,json,time,hashlib,subprocess,concurrent.futures,zipfile
import numpy as np
from scipy.spatial import Delaunay
import psutil
P=Path(__file__).parent
EXE='E:/software/Altair/2020/feko/bin/runfeko.exe'

def write(path,value):path.write_text(json.dumps(value,indent=2),encoding='utf-8')
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()

def ground_mesh(level):
    dy,dx=(.004,.020) if level=='M0' else (.003,.015)
    inner=np.linspace(-.03,.03,round(.06/dy)+1)
    outer=np.array([.04,.055,.075,.105,.145,.195,.255,.33,.41,.5])
    yy=np.unique(np.r_[-outer[::-1],inner,outer]);pts=[]
    for y in yy:
        step=max(dx,min(.06,dx+max(0,abs(y)-.03)*.5))
        xx=np.linspace(0,1.8,int(np.ceil(1.8/step))+1)
        pts.extend((float(x),float(y)) for x in xx)
    pts=np.array(pts);tri=Delaunay(pts).simplices
    area=np.cross(pts[tri[:,1]]-pts[tri[:,0]],pts[tri[:,2]]-pts[tri[:,0]])
    tri[area<0]=tri[area<0][:,[0,2,1]]
    return pts,tri

def pre(f,kind,level,mesh,n_segments=320):
    n=n_segments;lines=['** Original-paper finite thin-sheet reconstruction; explicit assumptions in PROTOCOL.md']
    ys=[-.0111,-.0089,.0089,.0111]
    for c,y in enumerate(ys):
        for j in range(n+1):lines.append(f'DP: C{c}P{j} : : : : : {1.8*j/n:.17g} : {y:.17g} : 0.004')
        lines += ['IP: : : : : : 0.00055 : 1 : 1',f'LA: {100+c}']
        for j in range(n):lines.append(f'BL: C{c}P{j} : C{c}P{j+1}')
    lines+=['IP: : : : : : 0.000055 : 1 : 1']
    for pair in range(2):
        for side,j in enumerate((0,n)):
            lab=1+2*pair+side;points=[f'C{2*pair}P{j}']
            for k in (1,2):
                pt=f'B{lab}P{k}';points.append(pt)
                lines.append(f'DP: {pt} : : : : : {1.8*side:.17g} : {ys[2*pair]+.0022*k/3:.17g} : .004')
            points.append(f'C{2*pair+1}P{j}')
            for k in range(3):lines += [f'LA: {lab if k==1 else 900+lab}',f'BL: {points[k]} : {points[k+1]}']
    if kind!='free':
        pts,tri=mesh;lines += ['LA: 500','ME: 0 : 0']
        for t in tri:
            a,b,c=pts[t]
            lines += [f'DR: - : - : - : 0 : : {a[0]:.17g} : {a[1]:.17g} : 0 : 0',
                      f'  : : : : : : {b[0]:.17g} : {b[1]:.17g} : 0',
                      f'  : : : : : : {c[0]:.17g} : {c[1]:.17g} : 0']
    lines += ['FP: 0 : 2','EG: 1 : 0 : 0 : : : 1e-6 : : : : : : : 0',
              'PS: 0 : 0 : 0 : 1 : : 1','CG: -1 : : -1','DI: 0 : : -1 : : : 2.5 : : : : 0 : 1000']
    if kind=='tds':lines += ['DI: CFRP16500 : 0 : -1 : : : 2.5 : : 16500 : : : 1000',
        'DL: CFRP_layer : 0 : 1 : CFRP16500 : : 0.0013','SK: 500 : 4 : -1 : CFRP_layer']
    lines += [f'LZ: {lab} : : : : 0 : 100 : 0' for lab in range(1,5)]
    lines += ['PW: 0','A1: 0 : 1 : 0 : : : 1 : 0 : : : : 100',f'FR: 1 : 0 : : : : {f:.17g}','DA: : : : : 0','OS: 3','EN']
    return '\n'.join(lines)+'\n'

def prepare():
    assert not (P/'pilot_jobs.json').exists()
    resources={'host':os.environ.get('COMPUTERNAME'),'available_GiB':psutil.virtual_memory().available/2**30,
        'physical_cores':psutil.cpu_count(logical=False),'processes':[p.info for p in psutil.process_iter(['pid','name','cmdline']) if any(x in (p.info['name'] or '').lower() for x in ('feko','ansys','hfss','python'))]}
    write(P/'resource_before.json',resources);assert resources['available_GiB']>60
    out=P/'field';out.mkdir(exist_ok=False);meshes={}
    for level in ('M0','M1'):
        meshes[level]=ground_mesh(level);xy,t=meshes[level]
        np.savez_compressed(P/f'mesh_{level}.npz',xy_m=xy,triangles=t)
        print(level,'triangles',len(t),'vertices',len(xy),flush=True)
    jobs=[]
    for kind,level in [('tds','M0'),('tds','M1'),('free','M0')]:
        for f in (1e6,31.08e6,125e6):
            name=f'pilot_{kind}_{level}_{int(f)}';j=dict(name=name,kind=kind,level=level,f_Hz=f)
            path=out/(name+'.pre');path.write_text(pre(f,kind,level,meshes[level]),encoding='ascii');j['pre_sha256']=sha(path);jobs.append(j)
    for level in ('M0','M1'):
        name=f'pilot_pec_{level}_31080000';j=dict(name=name,kind='pec',level=level,f_Hz=31.08e6)
        path=out/(name+'.pre');path.write_text(pre(j['f_Hz'],j['kind'],level,meshes[level]),encoding='ascii');j['pre_sha256']=sha(path);jobs.append(j)
    write(P/'pilot_jobs.json',jobs)
    print('PREPARED',len(jobs),flush=True)

def run_one(j):
    folder=P/'field';name=j['name'];assert not (folder/(name+'_launch.json')).exists()
    assert sha(folder/(name+'.pre'))==j['pre_sha256']
    start=time.time();timeout=False
    with (folder/(name+'.launch.log')).open('w') as h:
        proc=subprocess.Popen([EXE,name,'--execute-prefeko','-np','1','--use-gpu','0'],cwd=folder,stdout=h,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW)
        write(folder/(name+'_launch.json'),dict(pid=proc.pid,start=start,cores=1,timeout_s=900))
        try:code=proc.wait(timeout=900)
        except subprocess.TimeoutExpired:
            timeout=True;parent=psutil.Process(proc.pid)
            assert abs(parent.create_time()-start)<30 and name in ' '.join(parent.cmdline())
            children=parent.children(recursive=True)
            for q in reversed(children):
                try:q.terminate()
                except psutil.NoSuchProcess:pass
            parent.terminate();psutil.wait_procs(children+[parent],timeout=10);code=-99
    out=folder/(name+'.out');txt=out.read_text(errors='replace') if out.exists() else ''
    row=dict(**j,returncode=code,finished='Finished:' in txt,seconds=time.time()-start,timed_out=timeout,
        warnings=[s.strip() for s in txt.splitlines() if 'WARNING' in s or 'ERROR' in s])
    write(folder/(name+'_result.json'),row);return row

def export(rows,tag):
    header="""local app=pf.GetApplication()
function export_one(stem)
 app:NewProject();app:OpenFile(stem..'.bof')
 local out=assert(io.open(stem..'_loads.csv','w'))
 out:write('label,frequency_Hz,voltage_real_V,voltage_imag_V,current_real_A,current_imag_A\\n')
 for _,c in ipairs(app.Models[1].Configurations:Items()) do
  for _,load in ipairs(c.Loads:Items()) do
   local d=load:GetDataSet()
   for k=1,#d.Axes['Frequency'] do
    local v=d[k].Voltage;local i=d[k].Current
    out:write(string.format('%s,%.17g,%.17g,%.17g,%.17g,%.17g\\n',load.Label,d.Axes['Frequency']:ValueAt(k),v.re,v.im,i.re,i.im))
   end
  end
 end
 out:close()
end
"""
    ok=[r for r in rows if r['finished'] and r['returncode']==0]
    if not ok:return
    p=P/f'export_{tag}.lua';p.write_text(header+''.join(f"export_one('field/{r['name']}')\n" for r in ok))
    with (P/f'export_{tag}.log').open('w') as h:
        subprocess.run(['E:/software/Altair/2020/feko/bin/postfeko.exe','--non-interactive','--run-script',str(p)],cwd=P,stdout=h,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW,check=True,timeout=600)

def pilot():
    js=json.loads((P/'pilot_jobs.json').read_text());rows=[]
    # First pair validates actual thin-sheet data before submitting the remaining controls.
    groups=[js[:2],js[2:]]
    for group in groups:
        with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
            for fut in concurrent.futures.as_completed([pool.submit(run_one,j) for j in group]):
                r=fut.result();rows.append(r);write(P/'pilot_status.json',rows);print(json.dumps(r),flush=True)
        if any(not r['finished'] or r['returncode'] for r in rows):break
    export(rows,'pilot');write(P/'pilot_done.json',{'cases':len(rows),'success':sum(r['finished'] and r['returncode']==0 for r in rows),'epoch':time.time()})
    print('PILOT COMPLETE',len(rows),flush=True)

if __name__=='__main__':
    assert os.environ.get('COMPUTERNAME')=='DESKTOP-730NDTB','All new numerical work on server'
    {'prepare':prepare,'pilot':pilot}[sys.argv[1]]()

