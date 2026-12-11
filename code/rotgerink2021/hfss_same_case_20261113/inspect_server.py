"""Read-only live diagnostics, or final lightweight evidence packaging."""
import os,sys,json,hashlib,zipfile,re
from pathlib import Path
import psutil
ROOT=Path(__file__).parent
assert os.environ.get('COMPUTERNAME')=='DESKTOP-730NDTB'
if sys.argv[1]=='live':
    case=sys.argv[2]; folder=ROOT/case
    for name in ['status.json','validation.log','messages.json','initial_mesh.txt','convergence.txt']:
        p=folder/name
        if p.exists():print(name,p.read_text(errors='replace')[-5500:])
    p=folder/(case+'.aedt')
    if p.exists():
        t=p.read_text(errors='replace')
        for block in ['ConductiveGround','P1','MainCurvature','BridgeCurvature','GlobalCurvilinear']:
            hits=list(re.finditer(r"\$begin '"+block+r"'",t))
            if hits:
                start=hits[0].start();end=t.find("$end '"+block+"'",start)
                print('SAVED',block,t[start:end+len(block)+7][:3500])
    for p in folder.rglob('*'):
        if p.is_file() and (p.suffix in ['.log','.prof'] or p.name.endswith('segs.dat')):
            if p.stat().st_size<1000000:print('LOG',p.relative_to(ROOT),p.read_text(errors='replace')[-1500:])
elif sys.argv[1]=='closure':
    results=[]; live=[]
    for launch_path in ROOT.glob('*_launch.json'):
        case=launch_path.name[:-12];launch=json.loads(launch_path.read_text())
        driver_path=ROOT/(case+'_driver.json')
        driver=json.loads(driver_path.read_text()) if driver_path.exists() else None
        snapshots=[json.loads(line) for line in (ROOT/(case+'_resources.jsonl')).read_text().splitlines()]
        end=launch['started_epoch']+(driver['seconds'] if driver else 1e10)
        observed={launch['pid']:'ansysedt.exe'}
        for snap in snapshots:
            observed.update({c['pid']:c['name'] for c in snap['children']})
        for pid,name in observed.items():
            try:
                p=psutil.Process(pid)
                if p.name().lower()==name.lower() and launch['started_epoch']-30<=p.create_time()<=end:
                    live.append(dict(case=case,pid=pid,name=name,cmdline=p.cmdline()))
            except (psutil.NoSuchProcess,psutil.AccessDenied):pass
        results.append(dict(case=case,driver=driver,peak_sampled_tree_RSS_GiB=max(s['tree_rss_GiB'] for s in snapshots),
            resource_samples=len(snapshots),last_status=json.loads((ROOT/case/'status.json').read_text())[-1]))
    out=dict(cases=results,observed_campaign_processes_still_live=live,all_drivers_finished=all(r['driver'] is not None for r in results))
    (ROOT/'closure.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
elif sys.argv[1]=='package':
    cases=[p for p in ROOT.iterdir() if p.is_dir() and (p/'status.json').exists()]
    paths=list(ROOT.glob('*.py'))+list(ROOT.glob('*.md'))+list(ROOT.glob('*.json'))+list(ROOT.glob('*.jsonl'))+list(ROOT.glob('*.log'))
    for case in cases:
        paths += [p for p in case.iterdir() if p.is_file() and p.suffix in ['.json','.txt','.csv','.s4p','.prof','.aedt','.log']]
        for p in case.rglob('*.log'):
            if p.stat().st_size<1000000 and p not in paths:paths.append(p)
    paths=[p for p in paths if p.name!='evidence_manifest.json']
    manifest={p.relative_to(ROOT).as_posix():dict(bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in paths}
    (ROOT/'evidence_manifest.json').write_text(json.dumps(manifest,indent=2))
    archive=ROOT/'evidence.zip'
    with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED,compresslevel=3) as z:
        for p in paths+[ROOT/'evidence_manifest.json']:z.write(p,p.relative_to(ROOT))
    print(json.dumps(dict(files=len(paths),bytes=archive.stat().st_size,sha256=hashlib.sha256(archive.read_bytes()).hexdigest())))
else:raise ValueError(sys.argv[1])
