"""Recompute the two-wire data at all raw frequencies. No interpolation or crosstalk fitting."""
from bench import Bench,al,cf,D
import numpy as np
from concurrent.futures import ThreadPoolExecutor
import hashlib,json,time

def db(x):return 20*np.log10(np.abs(x))
def load(name):
    fp=D.parent/(name+'.s2p')
    header=fp.read_text(encoding='utf8').splitlines()[:5]
    assert 'S11 S21 S12 S22' in header[2] and 'dB' in header[4] and '50.000' in header[4]
    a=np.loadtxt(fp,skiprows=5)
    assert a.shape==(401,9) and np.array_equal(a[:,0],F)
    hashes[name]=[header[3],hashlib.sha256(fp.read_bytes()).hexdigest()]
    return (10**(a[:,1::2]/20)*np.exp(1j*np.deg2rad(a[:,2::2]))).reshape(-1,2,2).transpose(0,2,1)
def sweep(fn):
    result=[]
    with ThreadPoolExecutor(max_workers=4) as pool:
        for i,v in enumerate(pool.map(fn,F)):
            result.append(v)
            if i%100==0: print('index',i,'elapsed seconds',round(time.perf_counter()-start,1),flush=True)
    return result

if __name__=='__main__':
    start=time.perf_counter()
    hashes={}
    F=np.loadtxt(D.parent/'1221/01Thru1.s2p',skiprows=5,usecols=0)
    assert F[0]==3e5 and F[-1]==3e8 and np.all(np.diff(F)>0)
    T1=load('1221/01Thru1')
    T34=np.array([load('ZY1/0%d_Thru'%i) for i in (3,4)])
    cal=np.array([load(n) for n in ['1221/00_cal_thru','ZY1/00_Thru']])
    b=Bench()
    assert np.allclose(b.x[[1,9,10,18]]*1e3,[20,119.75,120.25,220])
    assert b.M==20 and b.ng==48
    print('x_mm',b.x*1e3,'sum_dx',b.dx[True].sum(),'pin',b.pin,flush=True)
    print('Reference Al and zero-resistance split panels',flush=True)
    def original(f):
        c1=b.solve(b.base(f,al),f,0)
        K=b.base(f,cf)
        return c1,K,np.stack([b.solve(K,f,c) for c in [2,3]])
    res=sweep(original)
    c1=np.array([v[0] for v in res])
    bases=dict(zip(F,[v[1] for v in res]))
    split=np.stack([v[2] for v in res]).swapaxes(0,1)
    lo=F<=2e6
    RC=[np.zeros(2)]
    E=[]
    for i,j in [(1,0),(0,1)]:
        v=(db(split[:,:,i,j])-db(c1[:,i,j]))-(db(T34[:,:,i,j])-db(T1[:,i,j]))
        e=np.median(v[:,lo],axis=1)
        E.append(e)
        RC.append(200*np.expm1(e*np.log(10)/20))
    RC=np.array(RC)
    print('E, Rc', E,RC,'check diff',np.median(np.diff(db(cal[:,lo,1,0]),axis=0)),flush=True)
    np.savez(D/'through.npz',F=F,C1=c1,ideal=split,Rc=RC,E=E)
    group=np.arange(len(b.L[True]))//(b.ng-1)
    full=b.L[True]
    for label,kind,L in [('TC',0,full),('Seg',1,full),('diag',0,np.diag(full.diagonal())),('intra',0,full*(group[:,None]==group[None,:])),('sheet',2,full)]:
        b.L[True]=L
        print(label,flush=True)
        def predict(f):
            K=bases[f] if label=='TC' else b.base(f,cf,kind)
            return [[b.solve(K,f,i+2,rc=r) for i,r in enumerate(pair)] for pair in RC]
        Y=np.array(sweep(predict)).transpose(1,2,0,3,4)
        assert np.isfinite(Y).all()
        if label=='TC': assert np.max(abs(Y[0]-split))<1e-9
        print('peak reciprocity error, peak singular value',np.max(abs(Y-Y.swapaxes(-1,-2))),np.linalg.svd(Y,compute_uv=False).max(),flush=True)
        np.savez(D/(label+'.npz'),F=F,Y=Y,Rc=RC)
    # The crosstalk sweeps enter only after the model inputs and responses have been computed.
    X=np.array([[load('ZY1/0%d_'%c+n) for n in ['Next1','Fext1','Next2','Fext2']] for c in [3,4]])
    Ma=np.stack([T1,load('1221/01next'),load('1221/01Cext')])
    np.savez(D/'observations.npz',F=F,al=Ma,seam=np.concatenate([T34[:,None],X],axis=1),cal=cal)
    (D/'inputs.json').write_text(json.dumps(hashes,indent=2),encoding='utf8')
    print('Done',time.perf_counter()-start)
