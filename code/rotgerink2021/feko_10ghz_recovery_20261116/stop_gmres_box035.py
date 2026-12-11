"""Stop only this campaign's unproductive RGMRES control, preserving its evidence."""
import sys,json,psutil,time,re
from pathlib import Path
from types import SimpleNamespace
P=Path(__file__).resolve().parent
sys.path.insert(0,'F:/CodexResearch/rotgerink_paper_10ghz_20261115');import campaign as c
mode='gmres_box035';name='tds_10GHz_'+mode
j=json.loads((P/'field'/(name+'_launch.json')).read_text());q=psutil.Process(j['pid'])
assert abs(q.create_time()-j['start'])<30
assert name in ' '.join(q.cmdline())
it=re.findall(r'^\s*(\d+) of (\d+)\s+([\d.E+\-]+)',(P/'field'/(name+'.launch.log')).read_text(errors='replace'),re.M)
assert len(it)>=5 and float(it[-1][2])>0.1
c.write(P/(mode+'_stop_request.json'),{'pid':q.pid,'epoch':time.time(),'residual_history':it,'reason':'Five or more RGMRES restart cycles have not reduced residual below0.1; stop this control. Separate original-default-tolerance output run will not count as strict1e-6 acceptance.'})
c.terminate_owned(SimpleNamespace(pid=q.pid),j['start'],name)
