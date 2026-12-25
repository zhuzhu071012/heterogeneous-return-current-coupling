"""Independent report audit. Run with python -B verify_review.py. Inputs are read-only."""
from pathlib import Path
import hashlib,csv,json,re
import numpy as np
from paired_control import data,db,ph,D,P,save
E=D.parent/'E7_h4_g0p5_revision'
paper=P.parent/'paper_ieee_temc'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
pdf=paper/'TC_DG_MTL_IEEE_TEMC_10page.pdf'
print('Manuscript',sha(pdf))
if not sha(pdf).startswith('fa478082'):print('WARNING this is a different manuscript revision')
source=(paper/'main_10page.tex').read_text(encoding='utf8')
def stats(y,x):
    q=y/x
    return [abs(db(q)).mean(),abs(ph(q)).mean(),db(q).mean(),ph(q[-1]),np.linalg.norm(y-x)/np.linalg.norm(x)]
def cross(z,f):
    a=db(z)
    l=np.where(a[:-1]*a[1:]<0)[0]
    return '|'.join('%.6f'%np.exp(np.log(f[k])-a[k]*np.log(f[k+1]/f[k])/(a[k+1]-a[k])) for k in l)
def measurements():
    obs=np.load(E/'observations.npz');th=np.load(E/'through.npz')
    F=obs['F'];f=F/1e6;lo=(f<=2);hi=f>=30
    assert len(F)==401 and lo.sum()==110 and hi.sum()==134 and np.array_equal(F,th['F'])
    manifest=json.loads((E/'inputs.json').read_text(encoding='utf8'))
    raw={}
    for s,(time,code) in manifest.items():
        path=D.parent/(s+'.s2p')
        assert sha(path)==code
        header=path.read_text(encoding='utf8').splitlines()[:5]
        assert 'S11 S21 S12 S22' in header[2] and 'dB' in header[4] and '50.000' in header[4]
        a=np.loadtxt(path,skiprows=5)
        assert np.array_equal(a[:,0],F)
        z=10**(a[:,1::2]/20)*np.exp(1j*np.pi*a[:,2::2]/180)
        raw[s]=z[:,[0,2,1,3]].reshape(-1,2,2)
    m=np.array([[raw['ZY1/0%d_'%j+s] for s in ['Thru','Next1','Fext1','Next2','Fext2']]for j in [3,4]])
    al=np.array([raw['1221/'+s] for s in ['01Thru1','01next','01Cext']])
    cal=np.array([raw[s] for s in ['1221/00_cal_thru','ZY1/00_Thru']])
    print('Raw S2Ps',len(raw),'max complex cache difference',max(abs(y-obs[k]).max() for k,y in [('seam',m),('al',al),('cal',cal)]))
    for k,y in [('seam',m),('al',al),('cal',cal)]:assert np.max(abs(y-obs[k]))<1e-13
    d0=th['ideal']/th['C1'][None,:,:,:]
    dr=m[:,0]/al[0][None,:,:,:]
    for u,(i,j) in enumerate([(1,0),(0,1)]):
        exc=np.median(db(d0[:,lo,i,j]/dr[:,lo,i,j]),axis=1)
        R=200*(10**(exc/20)-1)
        assert np.allclose(R,th['Rc'][u+1],atol=1e-10,rtol=1e-10)
        print('excess dB',exc,'R ohm',R)
    drift=np.median(db(cal[1,lo,1,0]/cal[0,lo,1,0]))
    print('check change dB',drift,'scale if entirely treated as series loss',200*(10**(drift/20)-1),'cal phases',ph(cal[:,-1,1,0]))
    seq=[]
    for a,c in enumerate(['C2','C3']):
        for i,j in [(0,1),(1,3),(0,2),(2,4)]:
            z=m[a,i,hi,0,0]-m[a,j,hi,0,0]
            seq.append([c,['Thru','Next1','Fext1','Next2','Fext2'][i],['Thru','Next1','Fext1','Next2','Fext2'][j],abs(z).mean(),abs(z).max()])
    save('switching.csv','case trace1 trace2 S11_complex_abs_mean S11_complex_abs_max',seq)
    X=m[:,:3,:,1,0];X2=m[:,:,:,1,0][:,[0,3,4]]
    A=al[:,:,1,0];AY=th['C1'][:,1:,0].T
    rows=[];contrast=[];t7=[];ch=['Thru','NEXT','FEXT']
    def add(tag,r,c,y,x):
        for label,idx in [('0.3-300',f>=.3),('1-300',f>=1),('30-300',hi)]:
            for k,h in enumerate(ch):
                q=stats(y[k,idx],x[k,idx])
                norm=stats(y[k,idx]/y[0,idx],x[k,idx]/x[0,idx])
                rows.append([tag,r,c,h,label,idx.sum(),*q,norm[1],norm[3]])
    def diff(tag,r,y):
        v=[]
        for k,h in [(1,'NEXT'),(2,'FEXT')]:
            q=y[0,k]/y[1,k];t=X[0,k]/X[1,k]
            er=db(q[hi]/t[hi])
            contrast.append([tag,r,h,cross(q,f),db(q[hi]).mean(),abs(er).mean(),er.min(),er.max(),abs(ph(q[hi]/t[hi])).mean()])
            v.append(abs(er).mean())
        return v
    add('TC','NA','C1',AY,A)
    diff('first','NA',X);diff('repeat','NA',X2)
    for name,title in [('Seg','Seg-DG'),('sheet','Sheet impedance only'),('diag','Self-inductance only'),('intra','Intra-station coupling'),('TC','Full TC-DG-MTL')]:
        Y=np.load(E/(name+'.npz'))
        assert np.array_equal(F,Y['F']) and np.array_equal(Y['Rc'],th['Rc'])
        for u,r in enumerate(['zero','forward','reverse']):
            y=Y['Y'][u,:,:,1:,0].transpose(0,2,1)
            for ci,c in enumerate(['C2','C3']):add(name,r,c,y[ci],X[ci])
            v=diff(name,r,y)
            if r=='forward':
                pred=np.array([num for ci in [0,1] for k in [1,2] for num in stats(y[ci,k,hi],X[ci,k,hi])[:2]]+v)
                line=next(l for l in source.splitlines() if l.startswith(title+' &') and l.count('&')==10)
                listed=np.array([float(t.strip().rstrip('\\').strip()) for t in line.split('&')[1:]])
                assert np.max(abs(pred-listed))<.005001
                t7.append([name,*pred])
                print(name,'Table VII max rounding diff',abs(pred-listed).max())
    save('tableVII.csv','model C2_NEXT_dB C2_NEXT_deg C2_FEXT_dB C2_FEXT_deg C3_NEXT_dB C3_NEXT_deg C3_FEXT_dB C3_FEXT_deg deltaN_dB deltaF_dB',t7)
    save('measurement.csv','model Rc case port band_MHz N MAE_dB MAE_deg bias_dB final_bias_deg relative_complex_l2 phase_MAE_normalized_to_thru_deg final_normalized_phase_bias_deg',rows)
    save('contrast.csv','model Rc port crossings_MHz mean_diff_dB MAE_dB min_bias_dB max_bias_dB phase_MAE_deg',contrast)
    for row in contrast:
        if row[0] in ['first','repeat','TC'] or row[0]=='diag' and row[1]=='forward':print(row[:4],np.round(row[4:],4))
    for row in rows:
        if row[0] in ['TC','diag'] and row[1] in ['NA','forward'] and row[4]=='30-300':print(row[0],row[2],row[3],np.round(row[6:],4))
    print(seq)
def simulation():
    names=['AC_edge2','AC_center1','AC_shift70_edge2','ACA_double_edge2','ACA_double_stagger']
    rows=[]
    for mode in ['CM','DM']:
        z=data('feko_1p5mm_responses_dense',mode)
        for file,group in [('fig2',names[:2]),('e6',names[2:]),('holdout',None)]:
            for k,y in data('dg_1p5mm_'+file+'_responses',mode).items():
                if (k[0] in group if group else k[0] not in names):z[k]=y
        alt=['AC_asym3']+sorted({a for a,b,c in z if a.startswith('AC_edge2_') and b=='FEKO_SK'})
        for name,group in [('main',names),('variations',alt)]+[(v,[v]) for v in names]:
            for model in ['Legacy_DG','TC_DG_MTL']:
                key=sorted((a,f) for a,t,f in z if t=='FEKO_SK' and a in group and f<=3e8 and (a,model,f) in z)
                if not key:continue
                if name=='main':assert all(sum(a==c for a,h in key)==22 for c in names)
                for lo in [0,1e8] if name=='main' else [0]:
                    ix=[k for k in key if k[1]>lo]
                    for j,port in enumerate(['NEXT','FEXT']):
                        y=np.array([z[a,model,h][j] for a,h in ix]);x=np.array([z[a,'FEKO_SK',h][j] for a,h in ix])
                        S=stats(y,x);w=np.argmax(abs(db(y/x)))
                        rows.append([mode,name,model,lo/1e6,port,len(ix),S[0],S[1],S[4],abs(db(y/x)).max(),abs(ph(y/x)).max(),ix[w][0],ix[w][1]/1e6])
                        if name in ['main','variations']:print(rows[-1][:6],np.round(rows[-1][6:11],5))
    save('simulation.csv','mode cases model lower_MHz_excl port N MAE_dB MAE_deg relative_complex_l2 peak_dB peak_deg worst_dB_case worst_dB_MHz',rows)
if __name__=='__main__':
    measurements()
    simulation()

