"""Stop only the two known campaign jobs waiting for interactive MPI credentials."""
from pathlib import Path
import json,psutil,time
p=Path(__file__).parent/'attempt2'/'field';records=[]
for name in ('pilot_tds_M0_1000000','pilot_tds_M0_31080000'):
    info=json.loads((p/(name+'_launch.json')).read_text());pid=info['pid']
    try:parent=psutil.Process(pid)
    except psutil.NoSuchProcess:continue
    assert abs(parent.create_time()-info['start'])<30 and name in ' '.join(parent.cmdline())
    children=parent.children(recursive=True)
    records.append({'name':name,'pid':pid,'children':[x.pid for x in children],'reason':'MPI requested interactive account credentials; retry as single process'})
    for q in reversed(children):
        try:q.terminate()
        except psutil.NoSuchProcess:pass
    parent.terminate();psutil.wait_procs(children+[parent],timeout=10)
(p.parent/'mpi_wait_stopped.json').write_text(json.dumps(records,indent=2))
print(json.dumps(records))
