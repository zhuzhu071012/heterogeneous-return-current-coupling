"""Re-evaluate the six Table VI points, one solve per variant, two voltage definitions."""
import sys
from test_discretization import np, HERE, csv, z, ref, db
from run_peec_topdown_and_harmonics import TopDownReductionBench
bench=TopDownReductionBench()
capture={}
def record_return(frame,event,value):
    if event=='return' and frame.f_code is TopDownReductionBench.solve_variant.__code__:
        loc=frame.f_locals
        # vp right before returning is V_wire-V_N in the archived PEEC comparison.
        e, v=loc['e'], loc['vp']
        vp=e-loc['R_load']*(e-v)*loc['Y_arm']
        capture['ports']=np.array([sum(vp[4:6]),sum(vp[6:8])])/sum(vp[:2])
variants=['R0','R1','R2','R3','R4a','R4b','R4c']
rows=[]
for mhz in [1,10,30,100,200,300]:
    f=mhz*1e6
    fk=np.array([z(ref['AC_edge2',f],k+'_c') for k in ['NEXT','FEXT']])
    solved={}
    for k in variants:
        capture.clear()
        sys.setprofile(record_return)
        try:
            raw=np.array(bench.solve_variant(f,variant=k))
        finally:
            sys.setprofile(None)
        solved[k]={'table_VI':raw,'table_IV_port':capture['ports']}
    for i,k in enumerate(variants):
        for convention,q in solved[k].items():
            row=dict(f_MHz=mhz,model=k,voltage=convention)
            for idx,p in enumerate(['NEXT','FEXT']):
                row[p+'_dB']=db(q[idx])
                row[p+'_deg']=np.angle(q[idx],deg=True)
                for tag,x in [('FEKO',fk),('R0',solved['R0'][convention]),('previous' if i<=3 else 'parent',solved[variants[max(0,i-1)] if i<=3 else 'R0'][convention])]:
                    ratio=q[idx]/x[idx]
                    row[p+'_vs_'+tag+'_dB']=db(ratio)
                    row[p+'_vs_'+tag+'_deg']=np.angle(ratio,deg=True)
            rows.append(row)
    print(mhz,'MHz done',flush=True)
with (HERE/'peec_ports.csv').open('w',newline='') as out:
    w=csv.DictWriter(out,fieldnames=list(dict.fromkeys(key for r in rows for key in r)))
    w.writeheader()
    w.writerows(rows)
for voltage in ['table_VI','table_IV_port']:
    print(voltage,'Mean abs NEXT vs FEKO dB and degrees, vs R0 dB, and vs previous step dB (R4 vs R0)')
    for k in variants:
        s=[r for r in rows if r['voltage']==voltage and r['model']==k]
        print(k,*[round(np.mean([abs(i['NEXT_vs_'+key]) for i in s]),4) for key in ['FEKO_dB','FEKO_deg','R0_dB','parent_dB' if k.startswith('R4') else 'previous_dB']])
