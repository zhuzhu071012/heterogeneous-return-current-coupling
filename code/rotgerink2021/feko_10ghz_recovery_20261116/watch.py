from pathlib import Path
import time,json,re
p=Path(__file__).resolve().parent
while True:
 all_done=True;out=[]
 for mode in ['box035','gmres']:
  stem=p/'field'/('tds_10GHz_'+mode);j=json.loads(Path(str(stem)+'_launch.json').read_text())
  r=Path(str(stem)+'_result.json');done=r.exists();all_done &= done
  text=Path(str(stem)+'.launch.log').read_text(errors='replace')
  it=re.findall(r'^\s*(\d+) of (\d+)\s+([\d.E+\-]+)',text,re.M)
  out.append({'mode':mode,'elapsed_s':round(time.time()-j['start']),'last':it[-1] if it else None,'done':done})
 print(json.dumps(out),flush=True)
 if all_done:break
 time.sleep(50)
