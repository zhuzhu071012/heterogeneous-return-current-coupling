"""Check manuscript versions, Fig. 7 definitions, selected effects and stated bands."""
from pathlib import Path
import hashlib,csv,zipfile,fitz,json,re
import numpy as np
D=Path(__file__).resolve().parent
P=D.parent/'dg_seam_pilot_20261126/paper_ieee_temc'
B=P.parent/'campaign_1p5mm_al6061'
E=D.parent/'E7_h4_g0p5_revision'
def sha(b):return hashlib.sha256(b).hexdigest()
def visual(b):
    doc=fitz.open(stream=b,filetype='pdf')
    x=doc[0].get_pixmap()
    return '%dx%d-%s'%(x.width,x.height,sha(x.samples)[:12])
def db(z):return 20*np.log10(abs(z))
def run():
    name='TC_DG_MTL_IEEE_TEMC_10page.pdf'
    doc=fitz.open(P/name)
    print('PDF pages',len(doc),'Refs',(P/'main_10page.bbl').read_text(encoding='utf8').count('\\bibitem'))
    for p in [P/name,P/'main_10page.pdf',P/'main_10page.tex',P/'main_10page.bbl',P/'TC_DG_MTL_TEMC_h4_g0p5_LaTeX.zip']:
        print(p.name,sha(p.read_bytes()))
    for j,page in enumerate(doc):
        s=' '.join(page.get_text().split())
        for m in re.finditer(r'Fig\. [1-9]\..{0,150}|.{0,65}within 5%.{0,5}|.{0,55}(?:within 0.193|nearly independent|each of these approximations|0\.24λ|0\.08 dB|7\.05 and).{0,75}',s):
            print('page',j+1,m.group())
    with zipfile.ZipFile(P/'TC_DG_MTL_TEMC_h4_g0p5_LaTeX.zip') as z,(D/'version.csv').open('w',newline='',encoding='utf8') as h:
        w=csv.writer(h)
        w.writerow(['file','archive_sha256','live_sha256','archive_render','live_render'])
        for n in z.namelist():
            if not (P/n).is_file():continue
            x=z.read(n);y=(P/n).read_bytes()
            a=visual(x) if n.endswith('.pdf') else ''
            b=visual(y) if n.endswith('.pdf') else ''
            w.writerow([n,sha(x),sha(y),a,b])
            if x!=y:print(n,'differs',a,b)
    files=sorted((P/'Figure_sources/Fig07/Data').glob('F7c_*.csv'))
    peaks=[np.loadtxt(p,delimiter=',',skiprows=1)[:,1].max() for p in files]
    i,j,k,l=peaks
    with (D/'peak.csv').open('w',newline='') as h:
        w=csv.writer(h);w.writerow(['quantity','FEKO','TC','abs_relative_error_percent'])
        for label,a,b in [('intact_V',i,j),('open_V',k,l),('increase_V',k-i,l-j),('increase_percent',100*(k/i-1),100*(l/j-1))]:
            row=[label,a,b,100*abs(b/a-1)]
            print(row);w.writerow(row)
    print('Table V(b) length, MHz, speedup, N/F dB, N/F deg')
    for r in json.loads((B/'peec_same_length_benchmark.json').read_text(encoding='utf8'))['same_length_ng24']:
        print([r[t] for t in ['L_tot_m','f_eval_MHz','speedup_vs_peec','agree_10MHz_NEXT_dB','agree_10MHz_FEXT_dB','agree_10MHz_NEXT_deg','agree_10MHz_FEXT_deg']])
    x=np.load(E/'observations.npz');f=x['F']/1e6;hi=f>=30
    print('C1 < 1MHz, range per coupling port')
    print([(db(a).min(),db(a).max()) for a in x['al'][1:,:,1,0][:,f<1]])
    print('Absolute magnitude errors >=30 MHz, peak, number > 1 dB')
    for nam in ['TC','diag']:
        v=np.load(E/(nam+'.npz'))['Y'][1,:,:,2:,0].transpose(0,2,1)
        m=x['seam'][:,1:3,:,1,0];d=abs(db(v[:,:,hi]/m[:,:,hi]))
        print(nam, d.max(2),(d>1).sum(2))
    print('CFRP (frequencies per label and crossover on log f)')
    traces={}
    for r in csv.DictReader((B/'dg_1p5mm_anisotropy_zc_sweep.csv').open()):
        if r['mode']=='CM':
            traces.setdefault(r['label'],[]).append([float(r['f_Hz'])/1e6,db(complex(float(r['NEXT_c_real']),float(r['NEXT_c_imag'])))])
    f,d1=np.array(traces['UD_0deg']).T;g,d2=np.array(traces['UD_90deg']).T
    assert np.allclose(f,g)
    delta=d1-d2
    k=np.where(delta[:-1]*delta[1:]<0)[0]
    print(len(f), np.exp(np.log(f[k])-delta[k]*np.log(f[k+1]/f[k])/(delta[k+1]-delta[k])))
    m=(f>=30)&(f<=300)
    for a,b in [('Rc_500mOhm','Rc_0mOhm'),('Zc_500m_2nH','Zc_500m_0nH'),('Zc_500m_0nH','Rc_500mOhm')]:
        d=np.array(traces[a])[:,1]-np.array(traces[b])[:,1]
        print(a,b,d[m].min(),d[m].max())
if __name__=='__main__':run()

