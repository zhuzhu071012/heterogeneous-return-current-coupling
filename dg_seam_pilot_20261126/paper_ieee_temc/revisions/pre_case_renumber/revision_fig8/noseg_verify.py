from pathlib import Path
import json,hashlib,shutil,zipfile,fitz,re,sys,numpy as np
B=Path("revisions/pre_fig9_noSeg")
W=Path("revision_fig8")
D=W/"editable_build"
V=W/"verify_noseg"
src=Path("main_10page.pdf")
alias=Path("TC_DG_MTL_IEEE_TEMC_10page.pdf")
name=Path("TC_DG_MTL_TEMC_h4_g0p5_LaTeX.zip")
R=Path("Figure_sources")
def get(f):return Path(f).read_text(encoding="utf-8-sig")
def sha(f):return hashlib.sha256(Path(f).read_bytes()).hexdigest()
tex=get("main_10page.tex")
graphics=re.findall(r'\\includegraphics\[.*?\]\{(figures/[^}]+)\}',tex)
assert len(graphics)==9
parts=['main_10page.tex','main_10page.bbl','references_10page.bib',*graphics]
with zipfile.ZipFile(B/name) as z:
 for k in parts:
  assert (z.read(k)!=Path(k).read_bytes())==(k in ['main_10page.tex',*graphics[-2:]]),k
with fitz.open(graphics[-2]) as z:
 txt=' '.join(z[0].get_text().split())
 print(txt[:530])
 for token in ['3656D VNA','EPS foam','5052 Al','3K T300 CFRP','SMA plugs','4 cores per cable','13-mm bore','2436-1330','Ag paste','P1','P2','P3','P4','±40 mm','+10 mm']:assert token in txt,token
with fitz.open(graphics[-1]) as z:
 txt=z[0].get_text()
 assert 'Seg' not in txt and 'Self only' in txt and 'TC-DG-MTL' in txt and 'C3 (edge) minus C4 (center)' in ' '.join(txt.split())
data=R/'Fig09/Data'
before=B/data
panels=json.loads(get(data/'panels.json'))
assert len(panels)==6
assert sorted(q.name for q in data.glob('*.csv'))==sorted(s['name']+'.csv' for p in panels for s in p['series'])
def read(n):return np.loadtxt(data/(n+'.csv'),delimiter=',',skiprows=1).T
for p in panels:
 tag=p['tag']
 for j,s in enumerate(p['series'],1):
  j0=j+1 if tag[-1] in 'cf' else j
  assert (data/(s['name']+'.csv')).read_bytes()==(before/(tag+f'_{j0:02}.csv')).read_bytes()
  assert 'Seg' not in s['label']
 if tag[-1] in 'cf':
  ref='F9a' if tag=='F9c' else 'F9d'
  for k,left,right in [('02','03','05'),('03','04','06')]:
   f,y,_=read(tag+'_'+k)
   np.testing.assert_allclose(y,read(ref+'_'+left)[1]-read(ref+'_'+right)[1],atol=1e-12)
   ix=np.where(np.diff(np.sign(y))!=0)[0]
   assert len(ix)==1
   j=ix[0]; crossing=10**(np.log10(f[j])-y[j]*np.log10(f[j+1]/f[j])/(y[j+1]-y[j]))
   print(tag,k,round(crossing,4),round(y[f>=30].mean(),4))
   assert f'{crossing:.2f}' in tex and f'{y[f>=30].mean():.2f}' in tex
  assert np.all(read(tag+'_02')[1][f>=30]>read(tag+'_03')[1][f>=30])
print('Every retained curve matches prior data. Signs, crossover frequencies and reported means verified.')
with fitz.open(src) as doc,fitz.open(B/src) as old:
 assert len(doc)==12
 print('changed pages', [i+1 for i,(p,q) in enumerate(zip(doc,old)) if p.get_pixmap(dpi=108).digest!=q.get_pixmap(dpi=108).digest])
 assert len(re.findall(r'(?m)^\[\d+\]',doc[-1].get_text()))==35
 assert not any('??' in p.get_text() for p in doc)
 assert {doc.xref_stream_raw(im[0]) for im in doc[9].get_images()}=={n.read_bytes() for n in Path('figures/photos').glob('*.jpg')}
 for i in (9,10):doc[i].get_pixmap(dpi=112).save(W/f'p{i+1}.png')
for j in [8,9]:
 with fitz.open(graphics[j-1]) as z:z[0].get_pixmap(dpi=180).save(W/f'Fig{j}.png')
if 'publish' not in sys.argv:
 V.mkdir(exist_ok=True)
 with zipfile.ZipFile(W/name,'w',zipfile.ZIP_DEFLATED) as z:
  for k in parts:z.write(k)
 with zipfile.ZipFile(W/name) as z:
  assert z.testzip() is None;z.extractall(V)
 print('LaTeX staged')
else:
 for folder in (V,Path('.')):
  log=get(folder/'main_10page.log')
  assert not re.search(r'(?m)^!|Overfull|LaTeX Warning|undefined references|multiply defined',log)
  assert not re.search(r'(?m)^Warning--|error message',get(folder/'main_10page.blg'))
 with fitz.open(src) as a,fitz.open(V/src) as b:
  assert len(a)==len(b)==12
  assert all(p.get_text()==q.get_text() and p.get_pixmap(dpi=108).digest==q.get_pixmap(dpi=108).digest for p,q in zip(a,b))
 with zipfile.ZipFile(W/name) as z:
  assert z.testzip()==None and z.namelist()==parts
  for k in parts:assert z.read(k)==Path(k).read_bytes()==(V/k).read_bytes()
 op=json.loads(get(D/'Origin_previews/check_9.json'))
 assert op['readback'] and [op['graphs']['F9'+x]['plots'] for x in 'abcdef']==[6,4,3,6,4,3]
 for n in ('Fig08','Fig09'):
  with zipfile.ZipFile(R/n/(n+'.vsdx')) as z:
   xml=z.read('visio/pages/page1.xml').decode()
   if n=='Fig09':assert 'Seg-DG' not in xml
   if n=='Fig08':assert all(k in xml for k in ['SMA plugs','Ag paste','EPS foam','13-mm bore','4 cores per cable','Ceyear 3656D VNA'])
 for s,target in [(src,alias),(W/name,name)]:
  assert sha(target) in (sha(B/target),sha(s)),target
  shutil.copyfile(s,target);assert sha(s)==sha(target)
 l=Path('revision_h4_g05_work/package_checks.txt')
 records=['Rebuilt the LaTeX archive and compared 12 pages at 108 dpi. 35 references, 3 original JPEGs.','Fig. 8 has editable labels. Seg-DG omitted in Fig. 9 only. C3 minus C4 crossovers verified by interpolation on log frequency.']
 for n in [*parts,src,alias,name,Path('export_exp_figures.py'),*Path('figures/photos').glob('*.jpg')]:
  records.append(f'{sha(n)}  {n}')
 l.write_text('\n'.join(records)+'\n',encoding='utf8')
 print('PDF and LaTeX package verified and published.')

