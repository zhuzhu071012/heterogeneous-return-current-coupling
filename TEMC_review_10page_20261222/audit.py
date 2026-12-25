"""Review only. Recompute E7 metrics using raw S2P and the local model. No manuscript files changed."""
import os,sys,csv
from pathlib import Path
R=Path(__file__).resolve().parent
P=R.parent
sys.path.insert(0,str(P/'e7_2wire_50ohm_cal_20261218'))
import model as m
import numpy as np
def read(s,col=3):
    f,db,phase=np.loadtxt(P/(s+'.s2p'),skiprows=5,usecols=(0,col,col+1)).T
    assert np.array_equal(f,F)
    return 10**(db/20)*np.exp(1j*np.deg2rad(phase))
def d(z): return 20*np.log10(abs(z))
F=np.loadtxt(P/'1221/01Thru1.s2p',skiprows=5,usecols=0)
f=F/1e6
pm=read('1221/01Thru1')
pm0=read('1221/00_cal_thru')
ev0=read('ZY1/00_Thru')
X=np.array([[read('ZY1/0%d_'%c+n) for n in ['Thru','Next1','Fext1','Next2','Fext2']] for c in [3,4]])
S=np.load(P/'e7_analysis_20261221/sim_tasks245.npz')
A=np.load(P/'e7_analysis_20261221_zy1/frozen_preds_diffthru.npz')
sel=f<=2
for col in [3,5]:
    for i in range(2):
        b=S['S39_tc']
        ex=np.interp(F,S['f_sub'],d(b[i+2,:,1,0])-d(b[0,:,1,0]))-(d(read('ZY1/0%d_Thru'%(i+3),col))-d(read('1221/01Thru1',col)))
        E=np.median(ex[sel])
        print('col',col,'C',i+3,'dB',E,'ohm',200*(10**(E/20)-1))
        if col==3: assert abs(200*(10**(E/20)-1)-A['rc%d'%(i+3)])<1e-8
print('cal difference median (dB)',np.median((d(ev0)-d(pm0))[sel]))
for n in [1,2]:
    for j in [1,2]:
        q=d(X[0,j+2*(n-1)])-d(X[1,j+2*(n-1)])
        for step in [1,5,10]:
            v=q[(f>=30)&(f<=200)&(np.arange(401)%step==0)]
            print('run,channel,stride,count,min,avg,max',n,j,step,len(v),v.min(),v.mean(),v.max())
rc=[float(A['rc3']),float(A['rc4'])]
file=R/'review_sweep.npz'
if not file.exists():
    bench=m.Bench(ng=48,n=8)
    bench.h=.0039
    bench.pin=m.MU0*bench.h/(2*np.pi)*(np.log(2*bench.h/.000635)-1)
    for i,ix in enumerate(bench.bids):
        bench.geom[i]=m.build_section_lc(bench.wire,bench.h,bench.r,bench.y[ix],bench.w,True)
    baseL=bench.L[True]
    blocks=np.arange(len(baseL))//(bench.ng-1)
    intra=baseL*(blocks[:,None]==blocks)
    diag=np.diag(np.diag(baseL))
    z={}
    for label,kind,L in [('TC',0,baseL),('Seg',1,baseL),('sheet',2,baseL),('intra',0,intra),('diag',0,diag)]:
        bench.L[True]=L
        runs=[]
        for j,hz in enumerate(F):
            if j%100==0:print(label,j,flush=True)
            K=bench.base(hz,m.cf,kind)
            runs.append([[bench.solve(K,hz,2+i,rc=val)[1:,0] for i,val in enumerate(pair)] for pair in [[0.,0.],rc]])
        z[label]=np.array(runs).transpose(1,2,3,0)
    np.savez(file,**z)
z=np.load(file)
for i in range(2):
    print('cache check', i,abs(z['TC'][1,i,:,::10].T-A['S_c%d_rc'%(i+3)][:,1:,0]).max())
with (R/'metrics.csv').open('w',newline='') as out:
    w=csv.writer(out)
    w.writerow('step,band,N,model,Rc,case,channel,MAE_dB,peak_dB,MAE_deg,peak_deg'.split(','))
    for step in [1,5,10]:
        for lo,hi in [(.3,300),(30,300),(30,200)]:
            mask=(np.arange(len(f))%step==0)&(f>=lo)&(f<=hi)
            for name in z.files:
                for k,y in enumerate(z[name]):
                    ratio=y/X[:,:3]
                    for case,u in zip(['C3','C4','C3-C4'],[ratio[0],ratio[1],ratio[0]/ratio[1]]):
                        for chan,v in zip(['Thru','NEXT','FEXT'],u):
                            a=abs(d(v[mask]))
                            ph=abs(np.angle(v[mask],deg=True))
                            w.writerow([step,f'{lo}-{hi}',mask.sum(),name,['0','Thru'][k],case,chan,*np.round([a.mean(),a.max(),ph.mean(),ph.max()],5)])
