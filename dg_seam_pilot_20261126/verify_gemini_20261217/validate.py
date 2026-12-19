from pathlib import Path
import hashlib,re,fitz,numpy as np,pandas as pd
D=Path(__file__).resolve().parent
C=D.parent/'campaign_1p5mm_al6061'
P=D.parent/'paper_ieee_temc'
def check(name):return pd.read_csv(D/(name+'.csv'))
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
for n in ['recompute_all_unified_sk3','run_peec_topdown_and_harmonics','run_rigorous_revision_audits','run_same_length_benchmark']:
 s=(C/(n+'.py')).read_text(encoding='utf-8-sig')
 compile(s,n,'exec')
a=check('operator_check')
assert len(a)==192 and a[a.stage=='R3'].main_rel.max()<2e-9
g=check('local_gap')
assert len(g)==96
q=g[g.depth==10].merge(a[a.stage=='R1_gap'],on=['case','port','f_MHz'])
assert len(q)==24 and abs(q.dB-q.R0_dB).max()<1e-6 and abs(q.deg-q.R0_deg).max()<1e-5
print('R3 max rel',a[a.stage=='R3'].main_rel.max())
e=check('fixed_ends')
assert len(e)==264
o=check('outer')
assert len(o)==8 and np.allclose(o[o.M>20].coverage_mm,1438)
m=check('modal')
assert len(m)==24 and m.relative_Frobenius.max()<1e-13
print('max relative Frobenius',m.relative_Frobenius.max())
for file in ['dg_1p5mm_fig2_responses.csv','dg_1p5mm_diag_ly_responses.csv']:
 a=pd.read_csv(C/file);b=pd.read_csv(D/'backup'/file)
 assert a[a.seam!='continuous'].equals(b[b.seam!='continuous'])
 print('unaffected rows unchanged',file,(a.seam!='continuous').sum())
s=(P/'main_10page.tex').read_text(encoding='utf8')
for k in ['0.047/0.078','0.0062/0.0063','9.76','0--120','0.41 and 1.21','0.230','0.093' if False else '0.094','1.62','358','1438']:assert k in s,k
for k in ['LOCALGAP','GRIDSHIFTS','0.34 / 16.4','required for mesh-independent','decomposes cleanly','5.60$','0.27$~dB across']:assert k not in s,k
log=(P/'main_10page.log').read_text(errors='replace')
assert not re.search('Overfull|LaTeX Warning|undefined references|^! ',log,re.M)
blg=(P/'main_10page.blg').read_text(errors='replace')
assert 'Warning--' not in blg
pdf=P/'main_10page.pdf'
doc=fitz.open(pdf)
t='\n'.join(p.get_text() for p in doc)
assert '??' not in t and len(doc)==10
print('pages',len(doc),'underfulls',log.count('Underfull'))
print('figures',re.findall('Fig. [1-7]\\.',t),'tables',re.findall('TABLE [IV]+\\n',t))
for p in doc:
 assert len(p.get_text())>2000
 print(p.number+1,round(max(w[3] for w in p.get_text('words')),1))
print('baseline PDF SHA256',sha(D/'backup/main_10page.pdf'))
print('final PDF SHA256',sha(pdf))
