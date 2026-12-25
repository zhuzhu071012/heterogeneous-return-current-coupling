"""Keep manuscript IDs separate from raw measurement IDs. Run from the paper directory."""
import re, shutil, fitz, json
from pathlib import Path
B=Path("revisions/pre_case_renumber")
D=Path("revision_fig8/editable_build")
A=Path("revision_h4_g05_work")
R=Path("Figure_sources")
def old(n):return (B/n).read_text(encoding='utf-8-sig')
def new(n,s):
 f=Path(n)
 assert (B/n).is_file() and f.is_file()
 pre=f.read_text(encoding='utf-8-sig')
 if f.suffix=='.py':compile(s,str(f),'exec')
 if pre!=s:
  assert pre==old(n),n
  f.write_text(s,encoding='utf8')
def ren(s):return re.sub(r'C[34](?!\d)',lambda m:{'C3':'C2','C4':'C3'}[m[0]],s)
assert not re.search(r'\bC[_ -]?2\b',old('main_10page.tex'))
with fitz.open(B/'main_10page.pdf') as doc:
 assert not any(re.search(r'\bC\s*[-_]?\s*2\b',p.get_text()) for p in doc)
for n in ['main_10page.tex',A/'end.tex']:
 t=ren(old(n))
 assert 'C3 and C4' not in t and 'C4' not in t and 'C2 minus C3' in t
 new(n,t)
for n in ['export_exp_figures.py','revision_fig8/layout.py',D/'capture.py',D/'make_visio.py']:
 s=ren(old(n)).replace('place_c3(', 'place_edge_coupon(')
 if str(n)=='export_exp_figures.py':
  s=s.replace('tc=model("TC")[1]', '# Case labels in this paper follow [reference, edge, center].\n# Source IDs and photo basenames remain unchanged (see Figure_sources/README.md).\ntc=model("TC")[1]')
 new(n,s)
o=old(D/'make_origin.py').replace('if num==9:', 'if num in (8,9):').replace("warm=prev/'round9.opju'","warm=prev/f'round{num}.opju'")
new(D/'make_origin.py',o)
mapping="""
## 论文编号与实验记录的对应关系

| 论文 | 原始实验记录 | 试件 | 每条跨接条的等效电阻估计 |
| --- | --- | --- | --- |
| C1 | C1 | 连续 5052 铝板 | 不适用 |
| C2 | C3 | 边缘跨接，y = −40、+40 mm | 0.434 Ω |
| C3 | C4 | 中心附近跨接，y = 0、+10 mm | 0.827 Ω |

原始 C2 为无跨接条试件，未用于本文。测量文件、求解器输入、计算结果以及照片的原始文件名保留实验编号。图 8(a)、(b) 使用 exp_bench_c3.jpg，图 8(c) 使用 exp_coupon_c4.jpg。论文图 9(c)、(f) 的 C2 减 C3 对应原始数据中的 C3 减 C4，均为同一频率下边缘装配与中心装配的幅值之差（dB）。
"""
for f in [R/'README.md',Path("修订说明_h4_g05.md")]:
 s=ren(old(f))
 if f==R/'README.md':
  s=s.replace('## Origin 的数据和图页',mapping+'\n## Origin 的数据和图页')
 else:s+='\n'+mapping+'\n[重编号前的论文与图源包](revisions/pre_case_renumber/) 已保留。\n'
 new(f,s)
print('Manuscript and figure labels changed, measurement identifiers retained.')

g=old(A/'assemble.py')
prefix,rest=g.split('data={',1)
g=ren(prefix)+"# The metric keys below retain the original edge and center recording IDs.\n"+'data={'+rest
assert "for c in ['C3','C4','C3-C4']" in g
new(A/'assemble.py',g)
import subprocess,sys
path=Path('main_10page.tex')
expected=path.read_bytes()
try:
 subprocess.run([sys.executable,'-B',str(A/'assemble.py')],check=True)
 assert expected==path.read_bytes(),'Assembly changed more than case labels'
finally:
 if path.read_bytes()!=expected:path.write_bytes(expected)
print('Assembly verified against the original metric keys. Only case identifiers changed.')

