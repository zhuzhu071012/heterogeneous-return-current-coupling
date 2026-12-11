from pathlib import Path
import json,time,psutil
P=Path(__file__).resolve().parent
root=psutil.Process(31164);assert 'stage2_serial_r3.py' in ' '.join(root.cmdline())
items=[]
for job in sorted((P/'field').glob('*_B3_*_launch.json')):
    j=json.loads(job.read_text());out=Path(str(job).replace('_launch.json','.out'));finished=out.exists() and 'Finished:' in out.read_text(errors='replace')
    try:
        p=psutil.Process(j['pid']);cs=p.children(recursive=True);cpu=sum(c.cpu_times().user+c.cpu_times().system for c in cs);mem=sum(c.memory_info().rss for c in cs)/2**30
        items.append(dict(job=j['job']['name'],elapsed_s=round(time.time()-j['epoch']),child_cpu_s=round(cpu),children=len(cs),rss_GiB=round(mem,2),finished=finished))
    except psutil.NoSuchProcess:items.append(dict(job=j['job']['name'],finished=finished,process_ended=True))
print(json.dumps(dict(root_status=root.status(),B3_jobs=len(items),jobs=items),indent=2))
