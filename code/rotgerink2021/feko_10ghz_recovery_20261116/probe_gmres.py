"""Verify documented CG selector12 against installed native output before large run."""
import os
for k in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS'):os.environ[k]='1'
import sys,json,re,shutil
from pathlib import Path
OLD=Path('F:/CodexResearch/rotgerink_paper_10ghz_20261115')
sys.path.insert(0,str(OLD));import campaign as c
P=Path(__file__).resolve().parent;c.P=P
j=json.loads((OLD/'field/tight_tds_1000000000_input.json').read_text())
s=(OLD/'field/tight_tds_1000000000.pre').read_text()
mesh=OLD/'field/tight_tds_1000000000_ground.cfm';shutil.copy2(mesh,P/'field'/mesh.name)
s=re.sub(r'^CG:.*$','CG: 12 : 500 : -1 : : : 1e-6 : : : 0',s,flags=re.M)
j.update(name='probe_gmres_1GHz',timeout_s=180,rss_limit_GiB=10,solver_requested='RGMRES')
p=P/'field'/(j['name']+'.pre');assert not p.exists();p.write_text(s,encoding='ascii');j['pre_sha256']=c.sha(p)
c.write(P/'field'/(j['name']+'_input.json'),j);r=c.run_one(j)
if r['finished'] and r['returncode']==0:c.export([r],'probe_gmres')
c.write(P/'probe_gmres_done.json',r)
