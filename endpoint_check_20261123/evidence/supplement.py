"""Legal-radius control added after B3r220 triggered native thin-wire warnings."""
from pathlib import Path
import time,platform,json
import numpy as np
import campaign as c

ROOT=Path(__file__).resolve().parent
def main():
    assert platform.node().upper()=='DESKTOP-730NDTB'
    while not (ROOT/'complete.json').exists():
        time.sleep(5)
    c.P=ROOT/'supplement_r165'
    assert not c.P.exists(),'Do not relaunch supplement'
    c.P.mkdir();c.fb.ROOT=c.P;c.fb.FIELD=c.P/'field';c.fb.FIELD.mkdir()
    c.VARIANTS={'B3r165':(3,165e-6)};c.ROWS.clear()
    freqs=list(np.arange(700.,851.,10.))+[250.,500.,1000.,1500.,2000.,2500.]
    c.group([c.job('B3r165',f) for f in freqs],'coarse')
    a=[r for r in c.ROWS if 700e6<=r['f_Hz']<=850e6]
    best=min(a,key=lambda r:abs(complex(r['NEXT_real'],r['NEXT_imag'])))
    center=best['f_Hz']/1e6
    c.group([c.job('B3r165',f) for f in np.arange(center-8,center+8.1,1.) if f not in freqs],'refined')
    best=min([r for r in c.ROWS if 690e6<=r['f_Hz']<=860e6],key=lambda r:abs(complex(r['NEXT_real'],r['NEXT_imag'])))
    c.group([c.job('B3r165',f,96) for f in (best['f_Hz']/1e6,2500.)],'mainline96')
    rows=[];L=c.bridge_matrix(radius=165e-6,line_length=.2,height=.004,plane=True)
    for f in sorted({float(r['f_Hz']) for r in c.ROWS}|set(np.arange(700,851)*1e6)):
        for method in ('DG-MTL','GI-MTL'):
            system,B,cfg=c.mtl_network(f,method)
            rows.append(dict(method=method,variant='B3r165',f_Hz=f,**c.solve_bridge(system,B,f,L)))
    c.csvsave('mtl_responses.csv',rows);c.save('complete.json',dict(feko_count=len(c.ROWS),reason='r220 warnings; independent legal r165 control'))
    c.pack();print('SUPPLEMENT COMPLETE',len(c.ROWS),flush=True)

if __name__=='__main__':main()
