"""Compute errors from the complex responses on the measured frequency grid."""
from pathlib import Path
import numpy as np
import csv
D=Path(__file__).resolve().parent
ref=np.load(D/'observations.npz')
th=np.load(D/'through.npz')
F=ref['F']
f=F/1e6
assert np.array_equal(F,th['F'])
models=['Seg','sheet','diag','intra','TC']
def model(n):
    dat=np.load(D/(n+'.npz'))
    assert np.array_equal(dat['F'],F) and np.array_equal(dat['Rc'],th['Rc'])
    return dat['Y'][:,:,:,1:,0].transpose(0,1,3,2)
def d(z):return 20*np.log10(abs(z))
def p(z):return np.angle(z,deg=True)
A=ref['al'][:,:,1,0]
X=ref['seam'][:,:,:,1,0]
Y=th['C1'][:,1:,0].T
def error(y,x,mask):
    v=y[mask]/x[mask]
    a,b=abs(d(v)),abs(p(v))
    return [a.mean(),b.mean(),a.max(),b.max(),d(v).mean(),p(v)[-1]]
def position(t):return t[0]/t[1]
def cross(t):
    a=d(t)
    k=np.where(np.diff(np.sign(a)))[0]
    return [np.exp(np.interp(0,a[j:j+2],np.log(f[j:j+2]))) for j in k]
def stats():
    lo=f<=2
    print('Estimate n, residual, effective R',lo.sum(),th['E'],th['Rc'])
    print('cal difference median',np.median(d(ref['cal'][1,lo,1,0]/ref['cal'][0,lo,1,0])))
    for name,M in [('Cal',ref['cal']),('C1',ref['al']),('C3/C4',ref['seam'].reshape(-1,401,2,2))]:
        print(name,'S21 range',d(M[:,:,1,0]).min(),d(M[:,:,1,0]).max(),'reciprocity 10+',abs(d(M[:,f>=10,1,0]/M[:,f>=10,0,1])).max(),'peak singular value',np.linalg.svd(M,compute_uv=False).max())
    print('repeat MAE dB, deg full')
    print(abs(d(X[:,1:3]/X[:,3:])).mean(2),abs(p(X[:,1:3]/X[:,3:])).mean(2))
    print('C1 1-300 S11',error(th['C1'][:,0,0],ref['al'][0,:,0,0],f>=1))
    with (D/'metrics.csv').open('w',newline='') as out,(D/'contrast.csv').open('w',newline='') as fout:
        w=csv.writer(out)
        g=csv.writer(fout)
        w.writerow('band_MHz,N,model,Rc,case,channel,MAE_dB,MAE_deg,peak_dB,peak_deg,bias_dB,phase_error_last_deg'.split(','))
        g.writerow('band_MHz,N,series,channel,mean_dB,min_dB,max_dB'.split(','))
        for l,h in [(.3,300),(1,300),(30,300),(30,200)]:
            mask=(f>=l)&(f<=h)
            tag=[f'{l}-{h}',mask.sum()]
            for j,t in enumerate(['Thru','NEXT','FEXT']):
                w.writerow([*tag,'TC','none','C1',t,*error(Y[j],A[j],mask)])
            for n in models:
                for lab,y in zip(['zero','forward','reverse'],model(n)):
                    for c,u,v in [('C3',y[0],X[0]),('C4',y[1],X[1]),('C3-C4',position(y),position(X))]:
                        for j,t in enumerate(['Thru','NEXT','FEXT']):
                            w.writerow([*tag,n,lab,c,t,*error(u[j],v[j],mask)])
            for n,y in [('run1',X[:,:3]),('run2',X[:,[0,3,4]])]+[(m,model(m)[1]) for m in models]:
                for j,t in enumerate(['NEXT','FEXT'],1):
                    q=position(y)[j]
                    a=d(q[mask])
                    g.writerow([*tag,n,t,a.mean(),a.min(),a.max()])
                    if l==.3: print(n,t,'crossings MHz',cross(q),'phase at 300',p(y[:,j,-1]))
if __name__=='__main__':stats()
