"""End only the unproductive double-precision control to replace it with RGMRES."""
import sys,json,psutil,time
from pathlib import Path
from types import SimpleNamespace
P=Path(__file__).resolve().parent
sys.path.insert(0,'F:/CodexResearch/rotgerink_paper_10ghz_20261115');import campaign as c
j=json.loads((P/'field/tds_10GHz_double_launch.json').read_text())
q=psutil.Process(j['pid'])
assert abs(q.create_time()-j['start'])<30
assert 'tds_10GHz_double' in ' '.join(q.cmdline())
c.write(P/'double_stop_request.json',{'pid':q.pid,'epoch':time.time(),'reason':'Replace unproductive early BiCGSTAB double control with independently verified RGMRES; preserve all data'})
c.terminate_owned(SimpleNamespace(pid=q.pid),j['start'],'tds_10GHz_double')
