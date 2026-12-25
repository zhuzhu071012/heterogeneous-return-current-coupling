"""Run from paper_ieee_temc after rendering, building editable files, and compiling."""
from pathlib import Path
from hashlib import sha256
import json,shutil,zipfile
import pymupdf as pdf
D=Path('revision_fig4_arrows')
B=Path('revisions/pre_fig4_arrows_20261225')
src=Path('Figure_sources')
fig=src/'Fig04'
tools=D/'build/tools'
def digest(p):return sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf8'))
paper=Path('main_10page.pdf')
with pdf.open(B/paper) as old,pdf.open(paper) as new:
 assert len(old)==len(new)==14
 assert [i+1 for i,(x,y) in enumerate(zip(old,new)) if x.get_pixmap(dpi=100).digest!=y.get_pixmap(dpi=100).digest]==[10]
 for r in [(0,0,612,50),(0,280,612,792)]:
  assert old[9].get_pixmap(clip=r,dpi=110).digest==new[9].get_pixmap(clip=r,dpi=110).digest
assert digest(Path('main_10page.tex'))==digest(B/'main_10page.tex')
assert digest(D/fig/'Fig04.pdf')==digest(Path('figures/fig10p_currents_2x2.pdf'))
v=read(B/src/'validation.json')
m=v['figures']['Fig04']
a=read(tools/'Origin_previews/check_4.json')
w=read(tools/'Visio_previews/Fig04.json')
checks=read(D/'checks.json')
assert a['readback'] and len(a['graphs'])==4 and w['Visio_opened'] and w['pictures']==5
for k,t in checks.items():
 assert a['cells']['UV'+k]==4*t['arrow_count'] and t['overlaps']==0
 t['prior_editable_table_rows']=t.pop('previous_count')
for k,c in a['cells'].items():
 if not k.startswith('UV'):assert c==m['origin']['cells'][k]
v['summary']['Visio_shapes']+=w['shapes']-m['visio']['shapes']
v['summary']['numeric_cells_checked']+=sum(a['cells'].values())-sum(m['origin']['cells'].values())
m.update(visio=w,origin=a,arrow_checks=checks,manuscript_sha256=digest(paper),raster_digests_equal_to_previous_figure=True)
m['sha256']={k:digest(D/fig/k) for k in m['sha256']}
v['revision_scope']='Only Fig04 was updated. Top-level manuscript_sha256 identifies the original source archive. See Fig04 for the revised manuscript hash.'
shutil.copytree(D/fig,fig,dirs_exist_ok=True)
(src/'validation.json').write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
text=(B/src/'README.md').read_text(encoding='utf8')
text=text.replace('UVF4a 保存论文箭头的位置与经相位对齐、缩放后的显示分量。','UVF4a 保存箭头中心坐标和相位对齐后的显示分量 U_display、V_display，单位均为 mm。箭头取自中心所在的计算单元，采用每幅图全场 |Js| 峰值的 1.5% 作为显示下限。显示长度经过缩放，不能直接当作电流密度读取。')
text+='\n本次仅更新图 4，四个子图分别有 43、41、28、30 支箭头。可在 Visio 中编辑箭头，Origin 工程保存热图、原始数据及箭头表。其余图件保留原归档版本。validation.json 中本次论文的哈希值见 figures.Fig04.manuscript_sha256。\n'
(src/'README.md').write_text(text,encoding='utf8')
shutil.copy2(paper,'TC_DG_MTL_IEEE_TEMC_10page.pdf')
for arc in B.glob('*.zip'):
 target=Path(arc.name)
 stage=D/target
 with zipfile.ZipFile(arc) as z,zipfile.ZipFile(stage,'w',zipfile.ZIP_DEFLATED) as out:
  for k in z.namelist():
   data=Path(k).read_bytes()
   if data!=z.read(k):
    assert k.startswith('Figure_sources/Fig04/') or k in ['figures/fig10p_currents_2x2.pdf','Figure_sources/validation.json','Figure_sources/README.md'],k
   out.writestr(k,data)
 with zipfile.ZipFile(stage) as z:
  assert z.testzip() is None and all(z.read(k)==Path(k).read_bytes() for k in z.namelist())
  print(target,len(z.namelist()),'OK')
 shutil.copy2(stage,target)
 assert digest(stage)==digest(target)
print('Fig04 OK',digest(paper),v['summary'])
