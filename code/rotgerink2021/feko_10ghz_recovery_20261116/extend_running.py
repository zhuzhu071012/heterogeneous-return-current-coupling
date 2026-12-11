"""Transfer timeout monitoring without restarting or interrupting the owned field solver.

Suspend only this campaign's Python timeout controller, keep its SSH parent alive,
monitor the existing runfeko tree with an extended cap, then resume the controller
to collect its normal result/export. All process identities are checked.
"""
import sys,time,json,re,psutil
from pathlib import Path
from types import SimpleNamespace
P=Path(__file__).resolve().parent
sys.path.insert(0,'F:/CodexResearch/rotgerink_paper_10ghz_20261115');import campaign as c
mode=sys.argv[1];assert mode in ('box035','gmres_box035')
j=json.loads((P/'field'/('tds_10GHz_'+mode+'_launch.json')).read_text())
log=P/'field'/('tds_10GHz_'+mode+'.launch.log')
it=re.findall(r'^\s*(\d+) of (\d+)\s+([\d.E+\-]+)',log.read_text(errors='replace'),re.M)
assert it and float(it[-1][2])<0.005, 'Extend only a demonstrably improving run'
assert time.time()-j['start']<3500, 'Must transfer at least100s before initial timeout'
q=psutil.Process(j['pid']);assert abs(q.create_time()-j['start'])<30
assert 'tds_10GHz_'+mode in ' '.join(q.cmdline())
controller=q.parent();argv=controller.cmdline()
assert controller.name().lower()=='python.exe' and 'run_case.py' in ' '.join(argv) and argv[-1]==mode
ct=controller.create_time();audit={'mode':mode,'field_pid':q.pid,'controller_pid':controller.pid,
 'controller_created':ct,'extension_epoch':time.time(),'initial_cap_s':3600,'extended_cap_s':10800,
 'residual_at_extension':float(it[-1][2]),'no_field_restart':True,'no_input_change':True}
c.write(P/(mode+'_extension.json'),audit)
try:
 controller.suspend()
 while True:
  try:
   code=q.wait(timeout=2);audit['exitcode']=code;break
  except psutil.TimeoutExpired:pass
  try:rss=sum(p.memory_info().rss for p in [q]+q.children(recursive=True) if p.is_running())/2**30
  except psutil.Error:rss=0
  elapsed=time.time()-j['start']
  if elapsed>10800 or rss>150:
   audit['extended_stop_reason']='time_budget' if elapsed>10800 else 'memory_budget'
   c.terminate_owned(SimpleNamespace(pid=q.pid),j['start'],'tds_10GHz_'+mode);break
finally:
 if controller.is_running() and abs(controller.create_time()-ct)<1:
  controller.resume()
 audit['monitor_finished_epoch']=time.time();c.write(P/(mode+'_extension.json'),audit)
print(json.dumps(audit),flush=True)
