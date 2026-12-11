"""Server-only AA single-factor GI controls, no fit to FEKO."""
import os
for key in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'):os.environ[key]='1'
from pathlib import Path
import sys,json,csv,platform,hashlib,zipfile,time
import numpy as np
from scipy import linalg
from scipy.constants import mu_0,epsilon_0
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P/'dependencies'))
import baseline as old
import run_validation as rv
import dg_cascade as dg
import electrostatics as es
from bridge_reference import bridge_matrix
from end_network import extract
CFG=dict(dg.CONFIG,ground_conductivity_S_m=3.5e7)
FREQ=np.linspace(1e6,2.5e9,100)
def save(name,x):(P/name).write_text(json.dumps(x,indent=2),encoding='utf8')
def csvsave(name,rows):
    with (P/name).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def observe(v,i,f):
    drive=1-100*i[0];values=dict(NEXT=-100*i[2]/drive,FEXT=-100*i[3]/drive,through=-100*i[1]/drive,
        drive_V=drive,S11=2*drive-1,S21=-200*i[1],Zin=drive/i[0])
    row={}
    for k,z in values.items():row[k+'_real']=float(z.real);row[k+'_imag']=float(z.imag)
    return row
def bridge_solve(f,L,C):
    zold,yold=rv.matrices(CFG,'gi',0,f);lo,co=old.pec_lc(CFG)
    Z=zold+1j*2*np.pi*f*(L-lo);Y=1j*2*np.pi*f*C
    K=dg.section_admittance(Z,Y,.2,'modal');B=np.zeros((8,4))
    for col,st,pair in [(0,0,0),(1,4,0),(2,0,2),(3,4,2)]:B[st+pair:st+pair+2,col]=[-1,1]
    Lb=bridge_matrix(radius=.000055,line_length=.2,height=.004,plane=True)
    a=np.block([[K,B],[B.T,-100*np.eye(4)-1j*2*np.pi*f*Lb]]);rhs=np.r_[np.zeros(8),1.,0.,0.,0.]
    x,diag=rv.scaled_solve(a,rhs);j=x[-4:]
    return observe(x,-j,f),x,diag['residual_relative']
def endpoint_solve(f,e,capacitance=True):
    omega=2*np.pi*f;Z,Y=rv.matrices(CFG,'gi',0,f)
    K=dg.section_admittance(Z,Y,.2-2*e['stub'],'modal')
    nn=len(e['nodes']);ne=len(e['edges']);A=1j*omega*e['C'] if capacitance else np.zeros((nn,nn),complex)
    ids=np.array(e['ports']);A[np.ix_(ids,ids)]+=K
    Ze=1j*omega*e['L'];source=np.zeros(ne,complex);loadids=[None]*4
    for pair,side,idx in e['loads']:
        lab=2*pair+side;Ze[idx,idx]+=100.;loadids[lab]=idx
        if lab==0:source[idx]=-1.
    lo,co=old.pec_lc(CFG);Zg=Z-1j*omega*lo
    for side in (0,1):
        for k in range(e['nlead']):
            ix=[t[3] for t in e['stub_edges'] if t[0]==side and t[1]==k]
            Ze[np.ix_(ix,ix)]+=Zg*e['stub']/e['nlead']
    mat=np.block([[A,e['D']],[e['D'].T,-Ze]])
    x,diag=rv.scaled_solve(mat,np.r_[np.zeros(nn),source]);curr=x[nn:][loadids]
    return observe(x,curr,f),x,diag['residual_relative']
def ascomplex(row,k):return complex(row[k+'_real'],row[k+'_imag'])
def main():
    assert platform.node().upper()=='DESKTOP-730NDTB'
    assert not (P/'started.json').exists(),'Do not relaunch'
    save('started.json',dict(epoch=time.time(),host=platform.node()));(P/'states').mkdir()
    xy,r=old.geometry(CFG,0);sec={}
    for n in (4,8,12):sec[n]=es.extract_section(xy[:,::-1],r,n,1.,'pec_lossless')
    lc_checks={str(n):s['diagnostics'] for n,s in sec.items()}
    lc_checks['C_8_vs12']=float(linalg.norm(sec[8]['C']-sec[12]['C'])/linalg.norm(sec[12]['C']))
    lp,cp=old.pec_lc(CFG);lf,cf=sec[12]['L'],sec[12]['C']
    np.savez(P/'sections.npz',old_L=lp,old_C=cp,finite_L=lf,finite_C=cf)
    save('section_checks.json',lc_checks)
    assert lc_checks['C_8_vs12']<1e-6 and sec[12]['diagnostics']['boundary_holdout_max_V']<1e-6
    e=extract();eq=extract(quad=24)
    checks=dict(base=e['checks'],quadrature_L_relative=float(linalg.norm(e['L']-eq['L'])/linalg.norm(e['L'])),
                quadrature_C_relative=float(linalg.norm(e['C']-eq['C'])/linalg.norm(e['C'])))
    save('endpoint_checks.json',checks);np.savez(P/'endpoint_matrices.npz',L=e['L'],C=e['C'],D=e['D'],nodes=e['nodes'])
    rows=[];refs=list(csv.DictReader((P/'frozen_bridge.csv').open()));ref={int(r['index']):r for r in refs if r['method']=='GI-MTL + bridge L' and r['kind']=='AA'}
    rep=[]
    for index,f in enumerate(FREQ):
        for name in ('G1_current','G2_finite_LC','G3_endpoint_LC'):
            a,x,res=(bridge_solve(f,lp,cp) if name=='G1_current' else bridge_solve(f,lf,cf) if name=='G2_finite_LC' else endpoint_solve(f,e))
            rows.append(dict(group=name,index=index,f_Hz=f,residual=res,**a));np.savez_compressed(P/'states'/f'{name}_{index:03d}.npz',state=x)
            if name=='G1_current':rep.extend(abs(ascomplex(a,k)-complex(float(ref[index][k+'_real']),float(ref[index][k+'_imag']))) for k in ('NEXT','FEXT','drive_V'))
        if index%10==0:print('FREQUENCY',index+1,'of100',flush=True)
    csvsave('responses.csv',rows);save('baseline_reproduction.json',dict(max_absolute=max(rep)))
    assert max(rep)<1e-8
    variants={'quad24':eq,'lead1':extract(nlead=1),'lead4':extract(nlead=4),'arm2':extract(narm=2),
              'cut1p5625':extract(stub=.0015625,nlead=1),'cut6p25':extract(stub=.00625,nlead=4)}
    controls=[]
    for name,ee in variants.items():
        for f in (FREQ[0],FREQ[49],FREQ[99],786e6):
            base,_,_=endpoint_solve(f,e);test,_,res=endpoint_solve(f,ee)
            for k in ('NEXT','FEXT','through','S21'):
                a,b=ascomplex(base,k),ascomplex(test,k)
                controls.append(dict(control=name,f_Hz=f,channel=k,delta_dB=float(20*np.log10(abs(b/a))),phase_delta_deg=float(np.angle(b/a,deg=True)),
                                     absolute_delta=abs(b-a),base_real=a.real,base_imag=a.imag,residual=res))
    csvsave('endpoint_controls.csv',controls)
    summary={}
    for name in variants:
        a=[r for r in controls if r['control']==name]
        summary[name]=dict(max_dB=max(abs(r['delta_dB']) for r in a),max_phase_deg=max(abs(r['phase_delta_deg']) for r in a),
            complex_relative_L2=float(np.linalg.norm([r['absolute_delta'] for r in a])/np.linalg.norm([complex(r['base_real'],r['base_imag']) for r in a])))
        s=summary[name];s['pass']=s['max_dB']<=.2 and s['max_phase_deg']<=2 and s['complex_relative_L2']<=.02
    save('control_summary.json',summary)
    save('complete.json',dict(rows=len(rows),max_residual=max(r['residual'] for r in rows),all_finite=bool(all(np.isfinite(v) for r in rows for v in r.values() if isinstance(v,(float,np.floating)))),endpoint_all_controls_pass=all(r['pass'] for r in summary.values()),epoch=time.time()))
    files=[p for p in P.rglob('*') if p.is_file() and p.suffix in ('.py','.md','.json','.csv','.npz') and '__pycache__' not in str(p)]
    save('manifest.json',{str(p.relative_to(P)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files})
    with zipfile.ZipFile(P/'evidence.zip','w',zipfile.ZIP_DEFLATED) as z:
        for p in files+[P/'manifest.json']:z.write(p,p.relative_to(P))
    print('COMPLETE',json.dumps(summary),flush=True)
if __name__=='__main__':main()
