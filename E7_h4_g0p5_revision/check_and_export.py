"""Check Table VII against complex traces and export values at every measured frequency."""
from statistics_e7 import D,ref,f,X,A,Y,model,th,models
from pathlib import Path
import numpy as np
import csv,hashlib,json

root=D.parent
paper=root/'dg_seam_pilot_20261126'/'paper_ieee_temc'
tex=(paper/'main_10page.tex').read_text(encoding='utf8')
raw=json.loads((D/'inputs.json').read_text(encoding='utf8'))
for name,(_,digest) in raw.items():
    assert hashlib.sha256((root/(name+'.s2p')).read_bytes()).hexdigest()==digest
print(len(raw),'S2P hashes match')
mag=lambda t: 20*np.log10(np.abs(t))
deg=lambda t: np.angle(t,deg=True)
hi=f>=30
assert hi.sum()==134 and len(f)==401
low=f<=2
assert low.sum()==110
for j,(o,i) in enumerate([(1,0),(0,1)]):
    pred=mag(th['ideal'][:,:,o,i])-mag(th['C1'][:,o,i])
    meas=mag(ref['seam'][:,0,:,o,i])-mag(ref['al'][0,:,o,i])
    rc=200*(10**(np.median((pred-meas)[:,low],axis=-1)/20)-1)
    assert np.max(abs(rc-th['Rc'][j+1]))<1e-10
    print('Through direction',o+1,i+1,'ohm',rc)
for n,label in zip(models,['Seg-DG','Sheet impedance only','Self-inductance only','Intra-station coupling','Full TC-DG-MTL']):
    z=model(n)[1][:,1:,hi]
    x=X[:,1:3,hi]
    err=mag(z)-mag(x)
    arg=(deg(z)-deg(x)+180)%360-180
    shift=err[0]-err[1]
    vals=np.r_[np.stack([abs(err).mean(-1),abs(arg).mean(-1)],axis=-1).ravel(),abs(shift).mean(-1)]
    line=label+' & '+' & '.join(f'{a:.2f}' for a in vals)
    assert line in tex,line
    print('Table VII OK',line)
    if n=='TC':
        print('Min/mean/max signed position error (dB, NEXT FEXT)',shift.min(-1),shift.mean(-1),shift.max(-1))
        assert (shift>0).all()
vdir=root/'tmp'/'h4g05_verify'
for name in ['low','spot']:
    if (vdir/(name+'.npz')).is_file():
        s=np.load(vdir/(name+'.npz'))
        y=np.concatenate([th['C1'][None],th['ideal']])[:,:,:,0].transpose(1,0,2)[s['idx'],:,1:]
        print('Uncondensed check',name,len(y),'max complex difference',abs(y-s['S']).max())
        assert abs(y-s['S']).max()<1e-9
out={'frequency_Hz':ref['F']}
def channels(src,case,z):
    for name,y in zip(['S21','S31','S41'],z):
        pref=f'{src}_{case}_{name}'
        out[pref+'_dB']=mag(y)
        out[pref+'_deg']=deg(y)
channels('meas','C1',A)
channels('TC','C1',Y)
for n,t in [('meas',X[:,:3])]+[(m,model(m)[1]) for m in models]:
    for case,z in zip(['C3','C4'],t):channels(n,case,z)
    for ch,j in [('NEXT',1),('FEXT',2)]:out[n+'_C3_minus_C4_'+ch+'_dB']=mag(t[0,j])-mag(t[1,j])
with (D/'fig8_fig9_401.csv').open('w',newline='') as stream:
    rows=csv.writer(stream)
    rows.writerow(out.keys())
    rows.writerows(zip(*out.values()))
print('Exported 401-point magnitude, principal phase and C3 minus C4 columns')
