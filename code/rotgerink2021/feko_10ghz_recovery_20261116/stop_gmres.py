"""Replace default-box RGMRES after three growing restart residuals with larger-box control."""
import sys,json,psutil,time
from pathlib import Path
from types import SimpleNamespace
P=Path(__file__).resolve().parent
sys.path.insert(0,'F:/CodexResearch/rotgerink_paper_10ghz_20261115');import campaign as c
j=json.loads((P/'field/tds_10GHz_gmres_launch.json').read_text());q=psutil.Process(j['pid'])
assert abs(q.create_time()-j['start'])<30
assert 'tds_10GHz_gmres' in ' '.join(q.cmdline())
c.write(P/'gmres_stop_request.json',{'pid':q.pid,'epoch':time.time(),'reason':'Three increasing restart residuals 2.88,25.88,58.98; replace by same RGMRES with0.35 box; preserve failure'})
c.terminate_owned(SimpleNamespace(pid=q.pid),j['start'],'tds_10GHz_gmres')
