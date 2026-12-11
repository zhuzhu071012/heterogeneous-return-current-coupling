from pathlib import Path
import shutil,json,os,time
import campaign_single as c
assert os.environ.get('COMPUTERNAME')=='DESKTOP-730NDTB'
root=c.P;prior=root/'attempt2';c.P=root/'attempt3';c.P.mkdir(exist_ok=False);(c.P/'field').mkdir()
for p in (prior/'field').iterdir():
    if p.suffix in ('.pre','.cfm'):shutil.copyfile(p,c.P/'field'/p.name)
for name in ('pilot_jobs.json','mesh_M0.npz','mesh_M1.npz','resource_before.json'):shutil.copyfile(prior/name,c.P/name)
for name in ('campaign_single.py','run_attempt3.py','PROTOCOL.md'):shutil.copyfile(root/name,c.P/name)
c.write(c.P/'execution_change.json',{'reason':'MPI interactive credentials unavailable; single-process FEKO','cores_per_job':1,'max_concurrency':2,'physics_changed':False,'mesh_changed':False,'epoch':time.time()})
c.pilot()
