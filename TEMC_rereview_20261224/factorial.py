"""Within-model sensitivity only. No new fitting, no processing of measured traces."""
from pathlib import Path
import sys,os,csv
from concurrent.futures import ThreadPoolExecutor
D=Path(__file__).resolve().parent
E=D.parent/'E7_h4_g0p5_revision'
sys.path.insert(0,str(E))
from bench import Bench,cf
import numpy as np
def db(z):return 20*np.log10(abs(z))
def main():
    a=np.load(E/'TC.npz')
    F=a['F'];rc=a['Rc'][1];Y=a['Y'][1,:,:,1:,0]
    b=Bench()
    assert b.gap==.0005 and b.h==.004 and b.M==20
    def sweep(f):
        base=b.base(f,cf)
        return np.array([[b.solve(base,f,c,rc=r)[1:,0] for r in rc] for c in [2,3]])
    Z=[]
    with ThreadPoolExecutor(max_workers=3) as pool:
        for i,v in enumerate(pool.map(sweep,F)):
            Z.append(v)
            if i%100==0:print('index',i,flush=True)
    z=np.stack(Z,axis=2)
    err=np.max(abs(z[[0,1],[0,1]]/Y-1))
    print('max relative error versus archive',err)
    assert err<1e-5
    f=F/1e6
    m=f>=30
    with (D/'factorial.csv').open('w',newline='') as h,(D/'factorial_points.csv').open('w',newline='') as g:
        w=csv.writer(h);w.writerow('edge_ohm center_ohm port crossings_MHz mean_dB_30_300 mean_dB_0p3_2 min_dB max_dB N_positive N_neg'.split())
        u=csv.writer(g);u.writerow('edge_ohm center_ohm port MHz edge_minus_center_dB edge_minus_center_deg'.split())
        for p,q in [(0,1),(0,0),(1,1),(1,0)]:
            for j,port in [(1,'NEXT'),(2,'FEXT')]:
                v=z[0,p,:,j]/z[1,q,:,j]
                d=db(v)
                k=np.where(d[:-1]*d[1:]<0)[0]
                cross=np.exp(np.log(f[k])-d[k]*np.log(f[k+1]/f[k])/(d[k+1]-d[k]))
                row=[rc[p],rc[q],port,'|'.join('%.6f'%v for v in cross),d[m].mean(),d[f<=2].mean(),d.min(),d.max(),int((d>0).sum()),int((d<0).sum())]
                print(row)
                w.writerow(row)
                for n in range(len(F)):u.writerow([rc[p],rc[q],port,f[n],d[n],np.angle(v[n],deg=True)])
if __name__=='__main__':main()

