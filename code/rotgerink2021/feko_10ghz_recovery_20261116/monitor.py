from pathlib import Path
import json,re,time
p=Path(__file__).resolve().parent
for mode in ['box035','box035_original_tol']:
 stem=p/'field'/('tds_10GHz_'+mode)
 launch=json.loads(Path(str(stem)+'_launch.json').read_text())
 log=Path(str(stem)+'.launch.log').read_text(errors='replace')
 residuals=re.findall(r'^\s*(\d+) of (\d+)\s+([\d.E+\-]+)',log,re.M)
 stages=[s.strip() for s in log.splitlines() if s.strip() and '\x08' not in s]
 result=Path(str(stem)+'_result.json')
 print(json.dumps({'mode':mode,'elapsed_s':round(time.time()-launch['start']),
   'iteration':residuals[-1] if residuals else None,'last_stage':stages[-1] if stages else '',
   'done':json.loads(result.read_text()).get('finished') if result.exists() else None}),flush=True)
