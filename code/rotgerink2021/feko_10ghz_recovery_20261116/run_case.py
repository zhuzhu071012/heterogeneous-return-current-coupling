"""Server-only solver recovery, byte-identical geometry and material input."""
import os
for key in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS'):os.environ[key]='1'
import sys,json,re,shutil,platform,psutil
from pathlib import Path
assert platform.node().upper()=='DESKTOP-730NDTB'
OLD=Path('F:/CodexResearch/rotgerink_paper_10ghz_20261115')
sys.path.insert(0,str(OLD));import campaign as c
P=Path(__file__).resolve().parent;c.P=P
mode=sys.argv[1]; assert mode in ('double','box035','gmres','gmres_box035','box035_default','box035_original_tol')
(P/'field').mkdir(exist_ok=True)
c.write(P/(mode+'_resources_before.json'),{'available_GiB':psutil.virtual_memory().available/2**30,
 'processes':[{'pid':p.pid,'name':p.info['name']} for p in psutil.process_iter(['name']) if any(k in (p.info['name'] or '').lower() for k in ('feko','hfss','ansys'))]})
assert psutil.virtual_memory().available>200*2**30
j=json.loads((OLD/'field/pilot_tds_10000000000_input.json').read_text())
original=(OLD/'field/pilot_tds_10000000000.pre').read_text()
mesh=OLD/'field/pilot_tds_10000000000_ground.cfm'
dest=P/'field'/mesh.name
if not dest.exists():shutil.copy2(mesh,dest)
assert c.sha(dest)==j['cfm_sha256']
s=re.sub(r'^PS:.*$','PS: 0 : 0 : 3 : 1 : : 1',original,flags=re.M)
s=re.sub(r'^CG:.*$','CG: -1 : 500 : -1 : : : 1e-6 : : : 0',s,flags=re.M)
s=re.sub(r'^EG:.*$','EG: 1 : 0 : 0 : : : 1e-6 : : : : : : : 0',s,flags=re.M)
if mode in ('box035','gmres_box035','box035_default','box035_original_tol'):
    fm=next(l for l in (P/'box035_syntax.pre').read_text().splitlines() if l.startswith('FM:'))
    s=re.sub(r'^FM:.*$',lambda m:fm,s,flags=re.M)
if mode.startswith('gmres'):
    assert 'WITH RGMRES' in (P/'field/probe_gmres_1GHz.out').read_text(errors='replace')
    s=re.sub(r'^CG:.*$','CG: 12 : 500 : -1 : : : 1e-6 : : : 0',s,flags=re.M)
target=0.003 if mode in ('box035_default','box035_original_tol') else 1e-6
if mode in ('box035_default','box035_original_tol'):
    s=re.sub(r'^CG:.*$','CG: -1 : 500 : -1 : : : 0.003 : : : 0',s,flags=re.M)
eg=next(l for l in s.splitlines() if l.startswith('EG:'))
old_eg=next(l for l in original.splitlines() if l.startswith('EG:'))
assert eg.rsplit(':',1)[0]==old_eg.rsplit(':',1)[0], 'Only final EG precision flag may change; model tolerance frozen'
def physics(v):return '\n'.join(l for l in v.splitlines() if not l.startswith(('PS:','CG:','EG:','FM:')))
assert physics(s)==physics(original)
j.update(name='tds_10GHz_'+mode,timeout_s=5400 if mode in ('box035_default','box035_original_tol') else 3600,rss_limit_GiB=150,precision='double',residual_requested=target,
 original_pre_sha256=c.sha(OLD/'field/pilot_tds_10000000000.pre'),physics_text_identical=True)
p=P/'field'/(j['name']+'.pre');assert not p.exists();p.write_text(s,encoding='ascii')
j['pre_sha256']=c.sha(p);c.write(P/'field'/(j['name']+'_input.json'),j)
r=c.run_one(j)
if r['finished'] and r['returncode']==0:c.export([r],mode)
c.write(P/(mode+'_done.json'),r)
