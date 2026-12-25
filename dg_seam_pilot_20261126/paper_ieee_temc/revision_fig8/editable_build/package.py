"""Validate the editable figures and assemble a standalone archive."""
from pathlib import Path
import re,json,hashlib,zipfile,shutil,sys
import numpy as np
import fitz
P=Path.cwd()
R=P/'Figure_sources'
D=Path(__file__).resolve().parent
assert R.is_dir() and D.is_relative_to(P)
def get(fn):return json.loads(fn.read_text(encoding='utf-8-sig'))
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
src=P/'TC_DG_MTL_IEEE_TEMC_10page.pdf'
assert sha(src)==sha(P/'main_10page.pdf')
graphics=[P/a for a in re.findall(r'\\includegraphics.*?\{(figures/[^}]+)\}',(P/'main_10page.tex').read_text(encoding='utf8'))]
assert len(graphics)==9
B=R/'Fig08/photos'
B.mkdir(exist_ok=True)
for f in ['exp_bench_c3.jpg','exp_coupon_c4.jpg','exp_ferrites.jpg']:
 shutil.copyfile(P/'figures/photos'/f,B/f)
 assert sha(B/f)==sha(P/'figures/photos'/f)
replot=get(D/'replot.json')
assert len(replot)==7 and all(replot.values())
record={'manuscript_sha256':sha(src),'format':'Origin OPJU with graph and worksheet or matrix data, Visio VSDX with editable drawing objects','figures':{}}
count=nst=nm=nz=0
for i,file in enumerate(graphics,1):
 tag=f'Fig{i:02}'
 folder=R/tag
 f=folder/(tag+'.vsdx')
 pdf=folder/(tag+'.pdf')
 assert sha(pdf)==sha(file),tag
 v=get(D/'Visio_previews'/(tag+'.json'))
 assert v['pages']==1 and v['Visio_opened'] and v['texts']>0
 assert v['pictures']=={4:5,8:4}.get(i,0)
 with zipfile.ZipFile(f) as z:
  assert not z.testzip()
  obj=z.read('visio/pages/page1.xml')
  assert obj.count(b'<Shape ')==v['shapes']
  assert obj.count(b'<Text>')==v['texts']
  if i==8:assert b'3656D' in obj and b'2436-1330' in obj
 with fitz.open(pdf) as p,fitz.open(D/'Visio_previews'/(tag+'.pdf')) as q:
  assert len(p)==len(q)==1 and abs(p[0].rect.width-q[0].rect.width)<2 and abs(p[0].rect.height-q[0].rect.height)<2
  assert len(q[0].get_text())>30
  if i>=3:
   with fitz.open(D/'rerender'/file.name) as a:
    assert a[0].get_pixmap(dpi=108).digest==p[0].get_pixmap(dpi=108).digest
 row={'included_pdf':file.name,'visio':v,'sha256':{pdf.name:sha(pdf),f.name:sha(f)}}
 nst+=v['shapes']
 if i>=3:
  n=folder/(tag+'.opju')
  ck=D/'Origin_previews'/f'check_{i}.json'
  assert n.stat().st_size>10000 and ck.stat().st_mtime+.5>=n.stat().st_mtime
  op=get(ck)
  assert op['readback']
  panels=get(folder/'Data/panels.json')
  assert set(op['graphs'])=={p['tag'] for p in panels}
  for p in panels:
   g=p['tag']
   assert (D/'Origin_previews'/(g+'.png')).is_file()
   k=op['graphs'][g]
   if i==4:
    assert 'log10_level_limits' in k and 'Mat'+g in op['cells']
   elif p['kind']=='curves':
    assert len(p['series'])==k['plots']
    if i in [8,9]:
     assert 'Raw'+g in op['cells']
     for j,s in enumerate(p['series']):
      a=np.loadtxt(folder/'Data'/(s['name']+'.csv'),delimiter=',',skiprows=1)
      assert a.shape==(401,3) and np.all(np.isfinite(a)) and np.all(np.diff(a[:,0])>0)
      np.testing.assert_allclose(a[[0,-1],0],[.3,300])
      if s['kind']=='scatter':
       show=np.r_[np.arange(j//2*16,390,50),400] if i==8 else np.arange(0,401,25)
       assert len(show)==(9 if i==8 else 17)
       np.testing.assert_array_equal(np.where(a[:,2]==1)[0],show)
       nm+=1
      else:assert np.all(a[:,2]==1)
   count+=1
  nz+=sum(op['cells'].values())
  row.update({'origin':op,'source_rerender_equal_108dpi':True})
  row['sha256'][n.name]=sha(n)
 record['figures'][tag]=row
 print(tag,v['shapes'],'objects',len(row.get('origin',{}).get('graphs',{})),'graphs')
assert count==25 and nm==15,(count,nm)
record['summary']=dict(Visio_files=9,Visio_shapes=nst,Origin_projects=7,Origin_graph_pages=count,numeric_cells_checked=nz,measurement_series_with_401_points=nm)
desc=R/'validation.json'
desc.write_text(json.dumps(record,indent=2),encoding='utf-8')
print(record['summary'])
files=[R/'README.md',desc]+sorted(f for f in R.glob('Fig0[1-9]/**/*') if f.is_file())
assert all(f.suffix in {'.md','.json','.pdf','.png','.csv','.npy','.jpg','.opju','.vsdx'} for f in files)
assert all(sum(a.suffix==s for a in files)==k for s,k in [('.opju',7),('.vsdx',9),('.jpg',3),('.pdf',9)])
dest=P/'TC_DG_MTL_Origin_Visio.zip'
with zipfile.ZipFile(dest,'w',zipfile.ZIP_DEFLATED) as f:
 for x in files:f.write(x,x.relative_to(P))
with zipfile.ZipFile(dest) as z:
 assert z.testzip()==None and len(z.namelist())==len(files)
 for x in files:assert z.read(x.relative_to(P).as_posix())==x.read_bytes()
print('OK',dest.name,len(files),dest.stat().st_size,sha(dest))
