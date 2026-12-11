"""Server-only 200-point finite-CFRP sweep, explicitly WITHOUT wall-clock cutoff."""
import os
for k in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS'):os.environ[k]='1'
from pathlib import Path
import sys,json,time,re,hashlib,shutil,subprocess,platform,threading,csv,traceback,importlib.util
from concurrent.futures import ThreadPoolExecutor,wait,FIRST_COMPLETED
import numpy as np
import psutil
P=Path(__file__).resolve().parent
OLD=Path('F:/CodexResearch/rotgerink_paper_10ghz_20261115')
REC=Path('F:/CodexResearch/rotgerink_feko_10ghz_recovery_20261116')
FEKO='E:/software/Altair/2020/feko/bin/runfeko.exe'
POST='E:/software/Altair/2020/feko/bin/postfeko.exe'
LOCK=threading.RLock();STATE={};RESPONSES=[]

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,v):
 tmp=p.with_name(p.name+'.tmp');tmp.write_text(json.dumps(v,indent=2),encoding='utf-8');os.replace(tmp,p)
def status(index,**changes):
 with LOCK:
  STATE['cases'][str(index)].update(changes);STATE['updated_epoch']=time.time();write(P/'state.json',STATE)
def load_module(name,p):
 spec=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m

def prepare(index,f):
 tag=f'sweep_i{index:03d}';name=f'{tag}_tds_{int(round(f))}'
 if f==1e10:
  # Reuse exactly the previously audited hardest mesh; only iteration limit changes.
  j=json.loads((REC/'field/tds_10GHz_box035_input.json').read_text())
  original=(REC/'field/tds_10GHz_box035.pre').read_text()
  cfm=REC/'field/pilot_tds_10000000000_ground.cfm'
  shutil.copy2(cfm,P/'field'/cfm.name);assert sha(P/'field'/cfm.name)==j['cfm_sha256']
  j.update(name=name,geometry_reused_from=str(cfm),source_pre_sha256=sha(REC/'field/tds_10GHz_box035.pre'))
  path=P/'field'/(name+'.pre');assert not path.exists()
 else:
  j=BASE.prepare_case('tds',float(f),tag);path=P/'field'/(j['name']+'.pre');original=path.read_text()
 s=re.sub(r'^PS:.*$','PS: 0 : 0 : 3 : 1 : : 1',original,flags=re.M)
 s=re.sub(r'^EG:.*$','EG: 1 : 0 : 0 : : : 1e-6 : : : : : : : 0',s,flags=re.M)
 s=re.sub(r'^CG:.*$','CG: -1 : 5000 : -1 : : : 1e-6 : : : 0',s,flags=re.M)
 if j['solution_method']=='MLFMM':s=re.sub(r'^FM:.*$','FM: 0 : 0 :  : 0 :  : 0.35',s,flags=re.M)
 def physical(t):return '\n'.join(l for l in t.splitlines() if not l.startswith(('CG:','EG:','PS:','FM:')))
 assert physical(s)==physical(original)
 eg=next(l for l in s.splitlines() if l.startswith('EG:'));eo=next(l for l in original.splitlines() if l.startswith('EG:'))
 assert eg.rsplit(':',1)[0]==eo.rsplit(':',1)[0]
 path.write_text(s,encoding='ascii')
 j.update(index=index,timeout_s=None,residual_requested=1e-6,maximum_iterations=5000,
          precision='double',rss_limit_GiB=150,pre_sha256=sha(path),physical_cards_unchanged=True,
          geometry_tolerance_m=1e-6,box_size_wavelengths=.35 if j['solution_method']=='MLFMM' else None)
 write(P/'field'/(j['name']+'_input.json'),j);return j

def owned_rss(proc):
 total=0
 try:pp=[psutil.Process(proc.pid)];pp+=pp[0].children(recursive=True)
 except psutil.NoSuchProcess:return 0
 for p in pp:
  try:total+=p.memory_info().rss
  except psutil.NoSuchProcess:pass
 return total/2**30

def run_one(index,f):
 status(index,state='preparing')
 j=prepare(index,f);name=j['name'];folder=P/'field'
 # Resource admission is not a runtime limit. Do not touch unrelated jobs.
 while psutil.virtual_memory().available<220*2**30 or shutil.disk_usage(P).free<30*2**30:
  status(index,state='waiting_for_resources');time.sleep(10)
 assert sha(folder/(name+'.pre'))==j['pre_sha256']
 assert not (folder/(name+'_launch.json')).exists()
 start=time.time();peak=0.;stop=None
 with (folder/(name+'.launch.log')).open('w') as h:
  proc=subprocess.Popen([FEKO,name,'--execute-prefeko','-np','1','--use-gpu','0'],cwd=folder,
     stdout=h,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW)
  write(folder/(name+'_launch.json'),{'pid':proc.pid,'start':start,'timeout_s':None,'job':j})
  status(index,state='running',name=name,pid=proc.pid,start_epoch=start,triangles=j['triangles'],method=j['solution_method'])
  while proc.poll() is None:
   time.sleep(2);peak=max(peak,owned_rss(proc))
   # No elapsed-time test. Resource failure still has an explicit owned-process audit.
   if peak>j['rss_limit_GiB']:stop='memory_budget'
   elif psutil.virtual_memory().available<32*2**30:stop='system_memory_emergency'
   elif shutil.disk_usage(P).free<5*2**30:stop='disk_space_emergency'
   if stop:
    write(folder/(name+'_resource_stop.json'),{'reason':stop,'epoch':time.time(),'pid':proc.pid})
    BASE.terminate_owned(proc,start,name);break
  code=proc.wait()
 out=folder/(name+'.out');txt=out.read_text(errors='replace') if out.exists() else ''
 log=(folder/(name+'.launch.log')).read_text(errors='replace')
 hist=[{'iteration':int(a),'residual':float(c)} for a,b,c in re.findall(r'^\s*(\d+) of (\d+)\s+([\d.E+\-]+)',log,re.M)]
 finished='Finished:' in txt
 accepted=bool(code==0 and finished and (j['solution_method']=='MoM' or (hist and hist[-1]['residual']<=1e-6)))
 r=dict(**j,returncode=code,finished=finished,accepted=accepted,stop_reason=stop,
        seconds=time.time()-start,observed_peak_GiB=peak,last_residual=hist[-1]['residual'] if hist else None,
        residual_history=hist,warnings=[l.strip() for l in txt.splitlines() if 'WARNING' in l or 'ERROR' in l],
        native_peak_memory=re.findall(r'peak memory usage of ([\d.]+) (\w+) so far',txt))
 write(folder/(name+'_result.json'),r)
 status(index,state='field_completed' if accepted else 'failed',result=r)
 print('FIELD',index,format(f,'.10g'),accepted,'seconds',round(r['seconds'],2),'residual',r['last_residual'],flush=True)
 return r

LUA_HEADER="""local app=pf.GetApplication()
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
def export(rows,number):
 name=f'export_{number:04d}';script=P/(name+'.lua')
 script.write_text(LUA_HEADER+''.join(f"export_one('field/{r['name']}')\n" for r in rows),encoding='ascii')
 for r in rows:status(r['index'],state='exporting')
 with (P/(name+'.log')).open('w') as h:
  q=subprocess.Popen([POST,'--non-interactive','--run-script',str(script)],cwd=P,stdout=h,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW)
  write(P/(name+'_launch.json'),{'pid':q.pid,'start':time.time(),'names':[r['name'] for r in rows],'timeout_s':None})
  code=q.wait()  # No export wall-clock cutoff either.
 assert code==0,(name,code)
 for r in rows:
  p=P/'field'/(r['name']+'_loads.csv')
  raw=sorted(csv.DictReader(p.open()),key=lambda v:int(re.search(r'(\d+)$',v['label']).group(1)))
  assert len(raw)==4 and all(abs(float(v['frequency_Hz'])/r['f_Hz']-1)<1e-13 for v in raw)
  vv=[complex(float(v['voltage_real_V']),float(v['voltage_imag_V'])) for v in raw]
  ii=[complex(float(v['current_real_A']),float(v['current_imag_A'])) for v in raw]
  assert all(abs(v-100*i)<1e-12 for v,i in zip(vv,ii))
  drive=1-vv[0]
  row={k:r[k] for k in ['index','name','f_Hz','seconds','solution_method','last_residual','triangles','wire_segments_per_conductor']}
  for k,z in [('NEXT',-vv[2]/drive),('FEXT',-vv[3]/drive),('drive_V',drive),('Zin_ohm',drive/ii[0])]+[(f'I{i+1}_A',v) for i,v in enumerate(ii)]:row[k+'_real']=z.real;row[k+'_imag']=z.imag
  RESPONSES.append(row);status(r['index'],state='exported',loads_sha256=sha(p))
 RESPONSES.sort(key=lambda v:v['index'])
 tmp=P/'responses.csv.tmp'
 with tmp.open('w',newline='') as h:
  w=csv.DictWriter(h,fieldnames=list(RESPONSES[0]));w.writeheader();w.writerows(RESPONSES)
 os.replace(tmp,P/'responses.csv')
 print('EXPORTED',len(RESPONSES),'of200',flush=True)

def main():
 global BASE,STATE
 assert platform.node().upper()=='DESKTOP-730NDTB','Numerical work only on the authorized server'
 assert not (P/'state.json').exists(),'Existing campaign: inspect its state; never blindly resubmit'
 (P/'field').mkdir(exist_ok=True);(P/'dependencies').mkdir(exist_ok=True)
 shutil.copy2(OLD/'campaign.py',P/'dependencies/geometry_base.py')
 BASE=load_module('geometry_base',P/'dependencies/geometry_base.py');BASE.P=P
 resources={'host':platform.node(),'epoch':time.time(),'physical_cores':psutil.cpu_count(logical=False),
            'available_GiB':psutil.virtual_memory().available/2**30,'disk_free_GiB':shutil.disk_usage(P).free/2**30,
            'processes':[p.info for p in psutil.process_iter(['pid','name']) if any(x in (p.info['name'] or '').lower() for x in ('feko','hfss','ansys','python'))]}
 write(P/'resources_before.json',resources);assert resources['available_GiB']>300 and resources['disk_free_GiB']>40
 f=np.geomspace(1e5,1e10,200);shutil.copytree(OLD/'mtl',P/'mtl',dirs_exist_ok=False)
 for name in ['gi','dg50','free']:
  d=np.load(P/'mtl'/(name+'.npz'));indices=[int(np.argmin(abs(d['f_Hz']-ff))) for ff in f]
  assert np.allclose(d['f_Hz'][indices],f,rtol=1e-13,atol=0)
  write(P/('mtl_'+name+'_indices.json'),indices)
 write(P/'config.json',{'frequencies_Hz':f.tolist(),'count':200,'frequency_spacing':'logarithmic',
   'wall_clock_limit_s':None,'residual_target':1e-6,'maximum_iterations':5000,
   'low_workers':2,'high_workers':6,'split_frequency_Hz':1.5e9,'memory_limit_per_job_GiB':150,
   'physical_model':'frozen Rotgerink reconstruction; PEC four wires, finite1.8mx1m CFRP thin sheet',
   'geometry_source_sha256':sha(P/'dependencies/geometry_base.py'),
   'free_200_reference':str(OLD),'new_finite_sheet_solutions':200,'mtl_new_solutions':0,
   'acceptance':'Native completion and return0; MLFMM residual<=1e-6; no spatial-convergence claim'})
 STATE={'status':'running','start_epoch':time.time(),'controller_pid':os.getpid(),'cases':{str(i):{'index':i,'f_Hz':float(ff),'state':'queued'} for i,ff in enumerate(f)}}
 write(P/'state.json',STATE)
 exports=[];number=0;last_export=time.time();errors=[]
 with ThreadPoolExecutor(max_workers=2) as low,ThreadPoolExecutor(max_workers=6) as high:
  pending={}
  # Highest frequencies start first in their own pool; low band also progresses immediately.
  for i in range(199,-1,-1):
   pool=high if f[i]>1.5e9 else low;pending[pool.submit(run_one,i,float(f[i]))]=i
  while pending:
   done,_=wait(pending,timeout=5,return_when=FIRST_COMPLETED)
   for future in done:
    i=pending.pop(future)
    try:
     r=future.result()
     if r['accepted']:exports.append(r)
    except Exception:
     error=traceback.format_exc();errors.append({'index':i,'error':error});status(i,state='exception',error=error);print(error,flush=True)
   if exports and (len(exports)>=8 or time.time()-last_export>30 or not pending):
    number+=1
    try:export(exports,number)
    except Exception:
     error=traceback.format_exc();errors.append({'export':number,'error':error})
     for r in exports:status(r['index'],state='export_failed',export_error=error)
     print(error,flush=True)
    exports=[];last_export=time.time()
 with LOCK:
  STATE.update(status='complete' if len(RESPONSES)==200 else 'incomplete',end_epoch=time.time(),exported=len(RESPONSES),errors=errors)
  write(P/'state.json',STATE);write(P/'done.json',{'status':STATE['status'],'count':len(RESPONSES),'seconds':time.time()-STATE['start_epoch'],'errors':errors})
 print('DONE',STATE['status'],len(RESPONSES),flush=True)
 return 0 if len(RESPONSES)==200 else 2

if __name__=='__main__':sys.exit(main())
