"""Server-only frozen hybrid, four boards; reuse all FEKO and CC results."""
import os
for key in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS'):os.environ[key]='1'
from pathlib import Path
import platform,json,csv,time,hashlib,zipfile,warnings
import numpy as np
from scipy import linalg
assert platform.node().upper()=='DESKTOP-730NDTB'
import mtl as m
import wire_reaction as w
P=Path(__file__).resolve().parent;I=P/'inputs';F=np.linspace(1e6,2.5e9,100)
def save(n,v):(P/n).write_text(json.dumps(v,indent=2),encoding='utf8')
def read(n):return json.loads((I/n).read_text(encoding='utf-8-sig'))
def rows(n):return list(csv.DictReader((I/n).open(encoding='utf-8-sig')))
def csvsave(n,r):
    with (P/n).open('w',newline='',encoding='utf8') as h:
        a=csv.DictWriter(h,fieldnames=list(r[0]));a.writeheader();a.writerows(r)
def scaled(A,b):
    rr=np.maximum(abs(A).max(axis=1),1e-300);aa=A/rr[:,None];cc=np.maximum(abs(aa).max(axis=0),1e-300)
    rhs=b/rr[:,None] if b.ndim==2 else b/rr
    y=linalg.solve(aa/cc[None,:],rhs);x=y/cc[:,None] if b.ndim==2 else y/cc
    return x,float(linalg.norm(A@x-b)/max(linalg.norm(b),1e-300))
def port_model(K,D,f,L):
    E=np.diag(np.r_[np.full(8,50.),np.zeros(4)])+1j*2*np.pi*f*L
    A=np.block([[K,D],[D.T,-E]]);b=np.zeros((len(A),8));b[-12:-4]=-np.eye(8)
    x,res=scaled(A,b);Y=x[-12:-4];Zm=linalg.solve(Y,np.eye(8))-50*np.eye(8)
    return Zm,Y,res
def ports(r):return np.array([complex(float(r[f'port{k}_real']),float(r[f'port{k}_imag'])) for k in range(1,9)])
def main():
    assert not (P/'started.json').exists(),'Do not relaunch'
    tic=time.perf_counter();save('started.json',dict(epoch=time.time(),host=platform.node(),fitted=False,new_FEKO_solves=0))
    allinputs=[f for f in P.rglob('*') if f.is_file() and (f.suffix in ('.py','.md') or I in f.parents) and '__pycache__' not in f.parts]
    save('input_manifest.json',{f.relative_to(P).as_posix():hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted(allinputs)})
    ff=[r for r in rows('feko_responses.csv') if r['variant']=='M2'];native=[r for r in read('field_results.json') if r['level']=='M2']
    assert len(ff)==800 and len(native)==400
    assert all(r['finished'] and r['returncode']==0 and not r['warnings'] for r in native)
    for kind in m.KINDS:
        for mode in ('DM','CM'):
            q=sorted([r for r in ff if r['kind']==kind and r['mode']==mode],key=lambda r:int(r['index']))
            assert len(q)==100 and [int(r['index']) for r in q]==list(range(100))
            assert np.allclose([float(r['f_Hz']) for r in q],F,rtol=1e-14,atol=0)
    csvsave('feko_reused.csv',ff)
    zz=read('dynamic_PEC_Z.json');refs=read('material_references.json');L=np.array(read('endpoint_network.json')['L_H']);old=rows('CC_predictions.csv')
    lookup={(r['method'],int(r['index']),r['mode']):r for r in old};out=[];bare=[];checks=[];equiv=[];cross=[];aug=[];warning_log=[];Zout={}
    assert len(old)==400 and len(lookup)==400
    for r in old:
        vals={k:float(v) for k,v in r.items() if k.endswith(('_real','_imag'))}
        out.append(dict(method=r['method'],kind='CC',mode=r['mode'],index=int(r['index']),f_Hz=float(r['f_Hz']),variant='frozen_dynamic_PEC18_plus_material',reused=True,**vals))
    for i,f in enumerate(F):
        start=time.perf_counter();Zg=np.array(zz[str(i)]['real'])+1j*np.array(zz[str(i)]['imag'])
        for method in ('DG-MTL','GI-MTL'):
            ref=refs[f'{method}_{i}'];Z0=np.array(ref['reference_real'])+1j*np.array(ref['reference_imag'])
            for kind in ('AA','AC','CA')+ (('CC',) if i in (0,49,99) else ()):
                netstart=time.perf_counter()
                with warnings.catch_warnings(record=True) as seen:
                    warnings.simplefilter('always');K,D=m.network(float(f),method,kind);Zm,Y,res=port_model(K,D,f,L);Z=Zg+Zm-Z0
                warning_log.extend(dict(method=method,kind=kind,index=i,message=str(v.message),category=v.category.__name__) for v in seen)
                check=dict(method=method,kind=kind,index=i,f_Hz=float(f),seconds=time.perf_counter()-netstart,network_residual=res,loaded_Y_condition=float(np.linalg.cond(Y)),reciprocity_relative=float(linalg.norm(Z-Z.T)/linalg.norm(Z)),S_max_singular=float(linalg.svdvals(np.eye(8)-100*linalg.solve(Z+50*np.eye(8),np.eye(8)))[0]))
                checks.append(check);Zout[f'{method}_{kind}_{i}']=dict(real=Z.real.tolist(),imag=Z.imag.tolist())
                for mode in ('DM','CM'):
                    pred=w.observable(Z,mode);raw=w.observable(Zm,mode)
                    if kind!='CC':
                        out.append(dict(method=method,kind=kind,mode=mode,index=i,f_Hz=float(f),variant='frozen_dynamic_PEC18_plus_material',reused=False,**pred))
                        bare.append(dict(method=method,kind=kind,mode=mode,index=i,f_Hz=float(f),variant='original_MTL_geometry_L',**raw))
                    if i in (0,49,99):
                        direct,_=m.solve(K,D,f,L,mode)
                        equiv.append(dict(method=method,kind=kind,mode=mode,index=i,port_relative=float(linalg.norm(ports(raw)-ports(direct))/linalg.norm(ports(direct)))))
                        if kind=='CC':
                            target=lookup[(method,i,mode)];cross.append(dict(method=method,mode=mode,index=i,port_relative=float(linalg.norm(ports(pred)-ports(target))/linalg.norm(ports(target)))))
                        else:
                            KK,DD=m.network(float(f),method,kind,'expm');dd,_=m.solve(KK,DD,f,L,mode)
                            cross.append(dict(method=method,kind=kind,mode=mode,index=i,expm_port_relative=float(linalg.norm(ports(direct)-ports(dd))/linalg.norm(ports(dd)))))
                        e=np.r_[[.5,.5] if mode=='CM' else [-.5,.5],np.zeros(6)];R=50*np.eye(8);J=np.eye(8);O=np.zeros((8,8));Y0=linalg.solve(Z0+R,J)
                        B=np.block([[Zg+R,J,-J],[-J,Y,O],[-J,O,Y0]]);b=np.r_[e,np.zeros(16)];x,ar=scaled(B,b);v=e-50*x[:8]
                        aug.append(dict(method=method,kind=kind,mode=mode,index=i,port_relative=float(linalg.norm(v-ports(pred))/linalg.norm(ports(pred))),residual=ar))
        save('progress.json',dict(frequency_done=i+1,total=100,rows=len(out),last_frequency_seconds=time.perf_counter()-start,elapsed_seconds=time.perf_counter()-tic))
        if i%5==0:print('PROGRESS',i+1,len(out),round(time.perf_counter()-tic,2),flush=True)
    out.sort(key=lambda r:(r['kind'],r['method'],r['mode'],r['index']));assert len(out)==1600
    assert all(np.isfinite(v) for r in out for v in r.values() if isinstance(v,(float,np.floating)))
    csvsave('unified_predictions.csv',out);csvsave('MTL_ablation_new.csv',bare);save('hybrid_Z_new.json',Zout)
    summary=dict(new_material_networks=600,CC_check_networks=6,reused_CC_rows=400,reused_FEKO_field_solves=400,reused_FEKO_rows=800,new_FEKO_solves=0,rows=1600,seconds=time.perf_counter()-tic,max_residual=max(r['network_residual'] for r in checks),max_port_roundtrip=max(r['port_relative'] for r in equiv),max_CC_replay=max(r['port_relative'] for r in cross if 'kind' not in r),max_expm_cross=max(r['expm_port_relative'] for r in cross if 'kind' in r),max_augmented_port_difference=max(r['port_relative'] for r in aug),max_augmented_residual=max(r['residual'] for r in aug),max_S_singular=max(r['S_max_singular'] for r in checks),max_reciprocity=max(r['reciprocity_relative'] for r in checks),warnings=warning_log)
    summary['implementation_checks_passed']=summary['max_CC_replay']<1e-8 and summary['max_expm_cross']<1e-6 and summary['max_port_roundtrip']<1e-8 and summary['max_augmented_port_difference']<1e-8
    save('checks.json',dict(summary=summary,networks=checks,roundtrip=equiv,cross=cross,augmented=aug));save('complete.json',summary)
    files=[f for f in P.rglob('*') if f.is_file() and f.suffix in ('.py','.md','.json','.csv','.ps1') and '__pycache__' not in f.parts and f.name!='manifest.json']
    save('manifest.json',{f.relative_to(P).as_posix():hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted(files)})
    with zipfile.ZipFile(P/'results.zip','w',zipfile.ZIP_DEFLATED) as z:
        for f in files+[P/'manifest.json']:z.write(f,f.relative_to(P))
    print('COMPLETE',json.dumps(summary),flush=True)
    assert summary['implementation_checks_passed'],'Preserved failed numerical check; review before claiming prediction validity'
if __name__=='__main__':
    assert not (P/'progress.json').exists() and not (P/'complete.json').exists(), 'Do not restart numerical work'
    if (P/'started.json').exists():
        (P/'started.json').rename(P/'r1_failed_started.json')
        (P/'input_manifest.json').rename(P/'r1_failed_input_manifest.json')
    testA=np.diag(np.linspace(1.,3.,24))+.01*np.ones((24,24))
    for testb in (np.arange(24.),np.arange(48.).reshape(24,2)):
        testx,testr=scaled(testA,testb);assert testx.shape==testb.shape and testr<1e-12
        assert linalg.norm(testx-linalg.solve(testA,testb))/linalg.norm(testx)<1e-12
    main()


