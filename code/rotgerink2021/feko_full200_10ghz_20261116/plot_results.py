"""Local plotting of saved server outputs; no new geometry/MTL/field solutions."""
from pathlib import Path
import csv,json,hashlib,re
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
P=Path(__file__).resolve().parent;E=P/'evidence';O=P/'figures';O.mkdir(exist_ok=True)
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(4*1024*1024),b''):h.update(b)
 return h.hexdigest()
manifest=json.loads((E/'evidence_manifest.json').read_text())
for n,h in manifest.items():assert sha(E/n)==h,n
summary=json.loads((E/'execution_summary.json').read_text());assert summary['complete']
rows=sorted(csv.DictReader((E/'responses.csv').open()),key=lambda r:int(r['index']))
f=np.array([float(r['f_Hz']) for r in rows]);assert len(f)==200
assert [int(r['index']) for r in rows]==list(range(200))
assert np.allclose(f,np.geomspace(1e5,1e10,200),rtol=1e-13,atol=0)
def z(row,k):return complex(float(row[k+'_real']),float(row[k+'_imag']))
def db(v):return 20*np.log10(np.maximum(np.abs(v),1e-300))
def wc(path,rr):
 with path.open('w',newline='',encoding='utf-8-sig') as h:
  w=csv.DictWriter(h,fieldnames=list(rr[0]));w.writeheader();w.writerows(rr)
field={ch:np.array([z(r,ch) for r in rows]) for ch in ['NEXT','FEXT','drive_V','I1_A','I2_A','I3_A','I4_A']}
assert np.allclose(field['drive_V'],1-100*field['I1_A'],rtol=1e-12,atol=1e-14)
for ch,ik in [('NEXT','I3_A'),('FEXT','I4_A')]:assert np.allclose(field[ch],-100*field[ik]/field['drive_V'],rtol=1e-11,atol=1e-14)
models={}
for name in ['gi','dg50']:
 d=np.load(E/'mtl'/(name+'.npz'));idx=np.array(json.loads((E/('mtl_'+name+'_indices.json')).read_text()))
 assert np.allclose(d['f_Hz'][idx],f,rtol=1e-13,atol=0)
 models[name]={k:d[k][idx] for k in ['NEXT','FEXT','V0','VL','I0','IL'] if k in d}
 vd=models[name]['V0'][:,1]-models[name]['V0'][:,0]
 assert np.max(abs(vd+100*.5*(models[name]['I0'][:,1]-models[name]['I0'][:,0])-1))<1e-10
 for ch,k in [('NEXT','V0'),('FEXT','VL')]:
  vv=models[name][k][:,3]-models[name][k][:,2]
  assert np.allclose(vv/vd,models[name][ch],rtol=1e-11,atol=1e-14)
comp=[];stats=[]
for name,d in models.items():
 for ch in ['NEXT','FEXT']:
  a=field[ch];b=d[ch]
  for i,ff in enumerate(f):
   comp.append({'model':name,'response':ch,'f_Hz':float(ff),'FEKO_real':a[i].real,'FEKO_imag':a[i].imag,
    'MTL_real':b[i].real,'MTL_imag':b[i].imag,'FEKO_dB':float(db(a[i])),'MTL_dB':float(db(b[i])),
    'FEKO_minus_MTL_dB':float(db(a[i])-db(b[i])),'complex_abs_difference':float(abs(a[i]-b[i])),
    'wrapped_phase_difference_deg':float(np.angle(a[i]/b[i],deg=True)) if b[i]!=0 else None})
  for lo,hi,label in [(1e5,2.5e8,'0.1–250 MHz'),(2.5e8,1e9,'250 MHz–1 GHz'),(1e9,3e9,'1–3 GHz'),(3e9,1e10,'3–10 GHz')]:
   mask=(f>=lo)&(f<=hi);err=abs(db(a[mask])-db(b[mask]))
   stats.append({'model':name,'response':ch,'band':label,'count':int(mask.sum()),'median_abs_dB':float(np.median(err)),'max_abs_dB':float(err.max()),'median_complex_abs_difference':float(np.median(abs(a[mask]-b[mask])))})
wc(P/'comparison_next_fext.csv',comp);wc(P/'band_statistics.csv',stats)

# Four floating differential ports, common100-ohm differential reference, source1 only.
# This is the first column of S, not a complete mixed-mode or common-mode matrix.
sc={'FEKO':{'S11':2*field['drive_V']-1,'S21':-200*field['I2_A'],'S31':-200*field['I3_A'],'S41':-200*field['I4_A']}}
for name,d in models.items():
 sc[name]={'S11':2*(d['V0'][:,1]-d['V0'][:,0])-1,'S21':2*(d['VL'][:,1]-d['VL'][:,0]),
  'S31':2*(d['V0'][:,3]-d['V0'][:,2]),'S41':2*(d['VL'][:,3]-d['VL'][:,2])}
assert np.allclose(sc['FEKO']['S31']/(1+sc['FEKO']['S11']),field['NEXT'],rtol=1e-11,atol=1e-14)
assert np.allclose(sc['FEKO']['S41']/(1+sc['FEKO']['S11']),field['FEXT'],rtol=1e-11,atol=1e-14)
sr=[]
for name,cols in sc.items():
 for i,ff in enumerate(f):
  r={'method':name,'f_Hz':float(ff)}
  for key,values in cols.items():r[key+'_real']=values[i].real;r[key+'_imag']=values[i].imag;r[key+'_dB']=float(db(values[i]))
  sr.append(r)
wc(P/'differential_s_column1.csv',sr)
plt.rcParams.update({'font.family':'Microsoft YaHei','mathtext.fontset':'stix','axes.unicode_minus':False,
 'font.size':12,'axes.titlesize':15,'pdf.fonttype':42,'savefig.dpi':210})
colors={'FEKO':'#0072B2','gi':'#D55E00','dg50':'#009E73'};labels={'FEKO':'FEKO：200个直接场解','gi':'GI–MTL','dg50':'DG50–MTL'}
def base(ax):
 ax.set_xscale('log');ax.set_xlim(1e-4,10);ax.set_xticks([1e-4,.001,.01,.1,1,10],['0.0001','0.001','0.01','0.1','1','10'])
 ax.set_xlabel('频率 (GHz，对数坐标)');ax.grid(alpha=.2)
def save(fig,name):
 for ext in ['png','pdf','svg']:fig.savefig(O/(name+'.'+ext),bbox_inches='tight')
 plt.close(fig)
fig,axs=plt.subplots(1,2,figsize=(14,5.6))
for ax,ch,title in zip(axs,['NEXT','FEXT'],['近端串扰 NEXT','远端串扰 FEXT']):
 base(ax);ax.plot(f/1e9,db(field[ch]),'o-',ms=3,lw=1.2,color=colors['FEKO'],label=labels['FEKO'])
 for name,d in models.items():ax.plot(f/1e9,db(d[ch]),'--' if name=='gi' else '-.',lw=1.5,color=colors[name],label=labels[name])
 ax.set_title(title);ax.set_ylabel('端口串扰电压比幅值 (dB)');ax.legend(fontsize=10)
fig.suptitle('有限 CFRP 板：FEKO与MTL完整200点对比，0.1 MHz–10 GHz',fontsize=17)
fig.subplots_adjust(top=.82,bottom=.23,wspace=.24)
fig.text(.5,.025,'NEXT/FEXT：受扰端差模电压 / 驱动近端实际差模电压。所有FEKO点均为直接求解输出。\nMLFMM双精度、方程残差≤1e−6；未完成空间网格验收，连线不保证解析全部窄谐振；MTL参数未拟合。',ha='center',fontsize=10,color='.35')
save(fig,'cfrp_next_fext_200_10ghz')
fig,axs=plt.subplots(1,2,figsize=(14,5.2))
for ax,ch in zip(axs,['NEXT','FEXT']):
 base(ax)
 for name,d in models.items():ax.plot(f/1e9,db(field[ch])-db(d[ch]),lw=1.3,color=colors[name],label='FEKO − '+labels[name])
 ax.axhline(0,color='.5',ls=':',lw=1);ax.set_title(ch);ax.set_ylabel('有符号幅值差 (dB)');ax.legend(fontsize=10)
fig.suptitle('相同200频点的幅值差：当前模型之间的差异，非物理误差界',fontsize=16)
fig.tight_layout(rect=(0,0,1,.92));save(fig,'next_fext_magnitude_difference')
fig,axs=plt.subplots(2,2,figsize=(14,10))
for ax,key,title in zip(axs.flat,['S21','S11','S31','S41'],['主线传输 $S_{21}$','输入反射 $S_{11}$','近端串扰 $S_{31}$','远端串扰 $S_{41}$']):
 base(ax)
 for name,d in sc.items():ax.plot(f/1e9,db(d[key]),'o-' if name=='FEKO' else '--' if name=='gi' else '-.',ms=2.7,lw=1.3,color=colors[name],label=labels[name])
 ax.set_title(title);ax.set_ylabel('幅值 (dB)');ax.legend(fontsize=9)
fig.suptitle('有限 CFRP 板：浮置差分端口S参数第一列，200点至10 GHz',fontsize=17)
fig.tight_layout(rect=(0,.07,1,.94));fig.text(.5,.015,'端口1/2：驱动近/远端；3/4：受扰近/远端；各差分端口参考阻抗100 Ω。\n只激励端口1，非完整4×4或混合模S矩阵；无共模端口定义；未完成空间网格验收。',ha='center',fontsize=10,color='.35')
save(fig,'differential_s_column1_200_10ghz')
# Reuse already-completed same-grid free-space direct solutions, no new solve.
old=P.parent/'paper_10ghz_20261115/evidence';om=json.loads((old/'evidence_manifest.json').read_text())
used=['responses.csv','free_status.json']
for n in used:assert sha(old/n)==om[n],n
names={r['name'] for r in json.loads((old/'free_status.json').read_text())}
fr=sorted([r for r in csv.DictReader((old/'responses.csv').open()) if r['name'] in names],key=lambda r:float(r['f_Hz']))
assert len(fr)==200 and np.allclose([float(r['f_Hz']) for r in fr],f,rtol=1e-13,atol=0)
fd={ch:np.array([z(r,ch) for r in fr]) for ch in ['NEXT','FEXT']}
fm=np.load(E/'mtl/free.npz');fi=json.loads((E/'mtl_free_indices.json').read_text())
fig,axs=plt.subplots(2,2,figsize=(14,10.6))
for ax,ch in zip(axs[0],['NEXT','FEXT']):
 base(ax);ax.plot(f/1e9,db(fd[ch]),'o-',ms=2.7,lw=1.2,color=colors['FEKO'],label='FEKO：既有200个直接解')
 ax.plot(f/1e9,db(fm[ch][fi]),'--',lw=1.5,color=colors['gi'],label='无地板MTL')
 ax.set_title('无地板：'+ch);ax.set_ylabel('端口串扰电压比幅值 (dB)');ax.legend(fontsize=10)
for ax,ch in zip(axs[1],['NEXT','FEXT']):
 base(ax);ax.plot(f/1e9,db(field[ch]),'o-',ms=2.7,lw=1.2,color=colors['FEKO'],label=labels['FEKO'])
 for name,model in models.items():ax.plot(f/1e9,db(model[ch]),'--' if name=='gi' else '-.',lw=1.4,color=colors[name],label=labels[name])
 ax.set_title('有限CFRP板：'+ch);ax.set_ylabel('端口串扰电压比幅值 (dB)');ax.legend(fontsize=10)
fig.suptitle('两个论文重建算例：相同200个对数频点，0.1 MHz–10 GHz',fontsize=17)
fig.tight_layout(rect=(0,.07,1,.94));fig.text(.5,.015,'两例均为四根PEC线、均匀背景εr=2.5、100 Ω差分端接、三段桥线。无地板结果为既有数据，有限板为本轮新扫描。\n所有曲线连接实际200个采样值；未完成全频空间网格验收，不能保证解析全部窄谐振。',ha='center',fontsize=10,color='.35')
save(fig,'both_cases_next_fext_200_10ghz')
(P/'reused_free_evidence_manifest.json').write_text(json.dumps({str((old/n).relative_to(P.parent)):om[n] for n in used},indent=2),encoding='utf-8')
rec=P.parent/'feko_10ghz_recovery_20261116/evidence';rm=json.loads((rec/'evidence_manifest.json').read_text())
reuse=['responses.csv','field/tds_10GHz_box035_original_tol.pre','box035_original_tol_done.json']
for n in reuse:assert sha(rec/n)==rm[n],n
loose=next(r for r in csv.DictReader((rec/'responses.csv').open()) if r['case']=='box035_original_tol')
ten=next(r for r in summary['cases'] if r['f_Hz']==1e10)
lj=json.loads((rec/'box035_original_tol_done.json').read_text());assert lj['cfm_sha256']==ten['cfm_sha256']
newpre=(E/'field'/(ten['name']+'.pre')).read_text();oldpre=(rec/'field/tds_10GHz_box035_original_tol.pre').read_text()
assert re.sub(r'^CG:.*$','CG: removed for solver-control comparison',newpre,flags=re.M)==re.sub(r'^CG:.*$','CG: removed for solver-control comparison',oldpre,flags=re.M)
sensitivity={'same_pre_except_CG':True,'same_cfm_sha256':ten['cfm_sha256'],'strict_residual':ten['last_residual'],'loose_residual':float(loose['last_residual']),'responses':{}}
for ch in ['NEXT','FEXT']:
 a=field[ch][-1];b=z(loose,ch)
 sensitivity['responses'][ch]={'strict_dB':float(db(a)),'default_dB':float(db(b)),
  'strict_minus_default_dB':float(db(a)-db(b)),'complex_abs_change':float(abs(a-b)),
  'complex_relative_change_to_strict':float(abs(a-b)/abs(a)),
  'wrapped_phase_change_deg':float(np.angle(a/b,deg=True))}
(P/'strict_vs_default_10GHz.json').write_text(json.dumps(sensitivity,indent=2),encoding='utf-8')
(P/'reused_default_evidence_manifest.json').write_text(json.dumps({str((rec/n).relative_to(P.parent)):rm[n] for n in reuse},indent=2),encoding='utf-8')
out={'verified_files':len(manifest),'completed_frequencies':200,'s_column1_max_sum_abs_squared':{name:float(np.max(sum(abs(v)**2 for v in cols.values()))) for name,cols in sc.items()},'endpoint_10GHz':{name:{key:float(db(value[-1])) for key,value in d.items()} for name,d in sc.items()},
 'NEXT_FEXT_10GHz':{'FEKO':{ch:float(db(field[ch][-1])) for ch in ['NEXT','FEXT']},**{name:{ch:float(db(d[ch][-1])) for ch in ['NEXT','FEXT']} for name,d in models.items()}},'band_statistics':stats,'strict_vs_default_10GHz':sensitivity}
(P/'postprocess_checks.json').write_text(json.dumps(out,indent=2),encoding='utf-8');print(json.dumps(out,indent=2))
