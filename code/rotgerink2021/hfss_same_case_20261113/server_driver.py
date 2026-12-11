"""Isolated, bounded, monitored HFSS runs. No touching unrelated processes."""
import os,sys,json,time,subprocess,hashlib,zipfile
from pathlib import Path
import psutil
ROOT=Path(__file__).parent
EXE='C:/Program Files/ANSYS Inc/v251/AnsysEM/ansysedt.exe'
CASES={'M0':(3018059416.240315,.25,'0.04mm','45deg',.10),
       'M1':(3018059416.240315,.25,'0.02mm','30deg',.10),
       'D1':(3018059416.240315,.50,'0.04mm','45deg',.10),
       'H0':(9964258157.022757,.25,'0.04mm','45deg',.10)}


def status(case):
    f=ROOT/case/'status.json'
    if not f.exists():return []
    try:return json.loads(f.read_text())
    except json.JSONDecodeError:return []


def run(case):
    f,pad,dev,ang,gap=CASES[case]
    script=ROOT/(case+'.py');launch=ROOT/(case+'_launch.json')
    if script.exists() or launch.exists() or (ROOT/case).exists():raise RuntimeError('Existing case; no overwrite/relaunch')
    before=dict(available_GiB=psutil.virtual_memory().available/2**30,
                processes=[p.info for p in psutil.process_iter(['pid','name','cmdline']) if any(s in (p.info['name'] or '').lower() for s in ['ansys','hfss','feko','python'])])
    assert before['available_GiB']>200
    (ROOT/(case+'_resources_before.json')).write_text(json.dumps(before,indent=2))
    text=(ROOT/'hfss_template.py').read_text()
    for old,new in [("CASE='M0'",'CASE='+repr(case)),('FREQ=3018059416.240315','FREQ='+repr(f)),
        ('PAD_FRACTION=.25','PAD_FRACTION='+repr(pad)),("SURF_DEV='0.04mm'",'SURF_DEV='+repr(dev)),
        ("NORMAL_DEV='45deg'",'NORMAL_DEV='+repr(ang)),('GAP=.10','GAP='+repr(gap))]:
        assert old in text;text=text.replace(old,new)
    if case=='M1':text=text.replace('VOLUME_MAX=None','VOLUME_MAX=3.0')
    script.write_text(text,encoding='utf-8');start=time.time();stopped=None
    with (ROOT/(case+'.launch.log')).open('w') as log:
        proc=subprocess.Popen([EXE,'-features=SF6694_Non_Graphical_Command_execution','-ng','-machinelist','num=8',
            '-RunScriptAndExit',str(script)],cwd=ROOT,stdout=log,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW)
        launch.write_text(json.dumps(dict(pid=proc.pid,started_epoch=start,cores=8,script_sha256=hashlib.sha256(script.read_bytes()).hexdigest()),indent=2))
        print('LAUNCHED',case,proc.pid,flush=True)
        previous=None
        while proc.poll() is None:
            states=status(case);state=states[-1] if states else {};app=psutil.Process(proc.pid)
            assert abs(app.create_time()-start)<30
            assert str(script).replace('\\','/') in ' '.join(app.cmdline()).replace('\\','/')
            children=app.children(recursive=True);records=[]
            for child in children:
                try:records.append(dict(pid=child.pid,name=child.name(),rss=child.memory_info().rss,cpu=sum(child.cpu_times()[:2])))
                except psutil.NoSuchProcess:pass
            rss=app.memory_info().rss+sum(r['rss'] for r in records)
            snapshot=dict(epoch=time.time(),elapsed=time.time()-start,state=state,tree_rss_GiB=rss/2**30,children=records)
            with (ROOT/(case+'_resources.jsonl')).open('a') as h:h.write(json.dumps(snapshot)+'\n')
            if state.get('state')!=previous:
                print(json.dumps(snapshot),flush=True);previous=state.get('state')
            initial_elapsed=time.time()-state.get('epoch',time.time()) if state.get('state')=='initial_meshing' else 0
            reason='initial mesh budget 1200 s' if initial_elapsed>1200 else 'total budget 3600 s' if time.time()-start>3600 else 'tree RSS budget 160 GiB' if rss>160*2**30 else None
            if reason:
                stopped=dict(reason=reason,epoch=time.time(),state=state,pid=proc.pid)
                (ROOT/(case+'_stop.json')).write_text(json.dumps(stopped,indent=2))
                for child in reversed(children):
                    try:child.terminate()
                    except psutil.NoSuchProcess:pass
                # Let the parent write its failure log before closing this owned process.
                try:proc.wait(timeout=25)
                except subprocess.TimeoutExpired:proc.terminate();proc.wait(timeout=15)
                break
            time.sleep(10)
    states=status(case)
    result=dict(case=case,returncode=proc.returncode,seconds=time.time()-start,stopped=stopped,last_state=states[-1] if states else None)
    (ROOT/(case+'_driver.json')).write_text(json.dumps(result,indent=2));print(json.dumps(result),flush=True)


if __name__=='__main__':
    assert os.environ.get('COMPUTERNAME')=='DESKTOP-730NDTB'
    action=sys.argv[1]
    if action=='run':run(sys.argv[2])
    elif action=='status':
        for p in ROOT.glob('*_launch.json'):
            name=p.name[:-12];s=status(name);print(name,s[-1] if s else None)
            q=ROOT/(name+'_resources.jsonl')
            if q.exists(): print('LATEST',q.read_text().splitlines()[-1])
        print('PROCESS',[(p.pid,p.info['name']) for p in psutil.process_iter(['name']) if any(k in (p.info['name'] or '').lower() for k in ['g3dmesher','hfss'])])
    else:raise ValueError(action)
