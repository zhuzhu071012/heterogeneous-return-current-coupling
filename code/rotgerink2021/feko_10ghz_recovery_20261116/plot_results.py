"""Postprocess saved solver evidence only; never perform a numerical field/MTL solve locally."""
from pathlib import Path
import csv,json,hashlib,re
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
P=Path(__file__).resolve().parent;E=P/'evidence';O=P/'figures';O.mkdir(exist_ok=True)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
m=json.loads((E/'evidence_manifest.json').read_text())
for n,h in m.items():assert sha(E/n)==h,n
s=json.loads((E/'summary.json').read_text())
plt.rcParams.update({'font.family':'Microsoft YaHei','mathtext.fontset':'stix','axes.unicode_minus':False,'font.size':11,'pdf.fonttype':42,'savefig.dpi':200})
def save(fig,name):
 for ext in ('png','pdf','svg'):fig.savefig(O/(name+'.'+ext),bbox_inches='tight')
 plt.close(fig)
oldlog=(P.parent/'paper_10ghz_20261115/evidence/field/pilot_tds_10000000000.launch.log').read_text(errors='replace')
old=[(int(i),float(r)) for i,n,r in re.findall(r'^\s*(\d+) of (\d+)\s+([\d.E+\-]+)',oldlog,re.M)]
fig,ax=plt.subplots(figsize=(9,5))
ax.semilogy(*np.array(old).T,'o-',color='.5',ms=4,label='旧档：单精度 BiCGSTAB / 盒尺寸0.23λ')
labels={'double':'双精度 BiCGSTAB / 0.23λ（提前停止）','box035':'双精度 BiCGSTAB / 0.35λ','gmres':'双精度 RGMRES / 0.23λ（提前停止）','gmres_box035':'双精度 RGMRES / 0.35λ'}
labels['gmres_box035']+='（提前停止）'
if not s['strict_1e6_completed']:labels['box035']+='（3小时上限停止）'
labels['box035_original_tol']='双精度 BiCGSTAB / 0.35λ（原始默认容差输出档）'
for c in s['cases']:
 name=c['name'].replace('tds_10GHz_','');rr=c['residual_history']
 if rr:ax.semilogy([a['iteration'] for a in rr],[a['residual'] for a in rr],'.-',lw=1.3,label=labels[name])
ax.axhline(1e-6,color='black',ls=':',label='本轮残差目标 1e−6')
ax.axhline(.003,color='.5',ls='--',lw=1,label='原计算默认容差 0.003；不等于严格验收')
ax.set_xlabel('求解器报告的迭代编号（不同算法单步工作量不同）');ax.set_ylabel('归一化方程残差')
ax.set_title('10 GHz：相同几何及网格，改变数值求解设置')
ax.grid(alpha=.2);ax.legend(fontsize=9);save(fig,'solver_residuals')

comp=[]
if (E/'responses.csv').exists():
 rows=list(csv.DictReader((E/'responses.csv').open()))
 for r in rows:
  for ch in ('NEXT','FEXT'):
   z=complex(float(r[ch+'_real']),float(r[ch+'_imag']))
   comp.append({'method':'FEKO_'+r['case'],'response':ch,'real':z.real,'imag':z.imag,'dB':float(20*np.log10(abs(z)))})
 for name in ('gi','dg50'):
  d=np.load(E/'mtl'/(name+'.npz'));i=np.flatnonzero(d['f_Hz']==1e10).item()
  for ch in ('NEXT','FEXT'):
   z=d[ch][i];comp.append({'method':name,'response':ch,'real':float(z.real),'imag':float(z.imag),'dB':float(20*np.log10(abs(z)))})
 with (P/'comparison_10GHz.csv').open('w',newline='',encoding='utf-8-sig') as h:
  w=csv.DictWriter(h,fieldnames=list(comp[0]));w.writeheader();w.writerows(comp)
 fig,axs=plt.subplots(1,2,figsize=(11,4.6))
 for ax,ch in zip(axs,('NEXT','FEXT')):
  rr=[r for r in comp if r['response']==ch];xx=np.arange(len(rr))
  ax.bar(xx,[r['dB'] for r in rr],color=['#0072B2' if 'FEKO' in r['method'] else '#D55E00' for r in rr])
  ax.set_xticks(xx,[r['method'].replace('FEKO_box035_original_tol','FEKO\n默认容差初步结果').replace('FEKO_box035','FEKO\n严格残差档').replace('gi','GI–MTL').replace('dg50','DG50–MTL') for r in rr])
  ax.set_ylabel('幅值 (dB)');ax.set_title(ch);ax.grid(axis='y',alpha=.2)
  ax.set_ylim(min(r['dB'] for r in rr)-8,max(0,max(r['dB'] for r in rr)+3))
  for x,r in zip(xx,rr):ax.text(x,r['dB']-2,f"{r['dB']:.2f}",ha='center',va='top',fontsize=10)
 fig.suptitle('有限 CFRP 板，10 GHz：端口串扰电压比');fig.tight_layout();save(fig,'next_fext_10GHz')

 # Preserve actual isolated high-frequency samples; never interpolate missing field results.
 old_comparison=P.parent/'paper_10ghz_20261115/comparison_points.csv'
 oldrows=list(csv.DictReader(old_comparison.open(encoding='utf-8-sig')))
 fig,axs=plt.subplots(1,2,figsize=(13.4,5.6))
 colors={'gi':'#D55E00','dg50':'#009E73'}
 for ax,ch in zip(axs,('NEXT','FEXT')):
  rr=sorted([r for r in oldrows if r['case']=='tds' and r['model']=='gi' and r['response']==ch],key=lambda r:float(r['f_Hz']))
  low=[r for r in rr if float(r['f_Hz'])<=2.5e8];high=[r for r in rr if float(r['f_Hz'])>2.5e8]
  ax.semilogx([float(r['f_Hz'])/1e9 for r in low],[float(r['FEKO_dB']) for r in low],'o-',ms=2.6,lw=1.2,color='#0072B2',label='FEKO：已存47点（至250 MHz）')
  ax.plot([float(r['f_Hz'])/1e9 for r in high],[float(r['FEKO_dB']) for r in high],'D',ls='',ms=6,color='#0072B2',label='FEKO：1、3 GHz严格残差档')
  for name in ('gi','dg50'):
   d=np.load(E/'mtl'/(name+'.npz'))
   ax.plot(d['f_Hz']/1e9,20*np.log10(np.maximum(abs(d[ch]),1e-300)),ls='--' if name=='gi' else '-.',color=colors[name],lw=1.4,label='GI–MTL' if name=='gi' else 'DG50–MTL')
  for r in rows:
   z=complex(float(r[ch+'_real']),float(r[ch+'_imag']));strict=r['strict_1e6_target_met']=='True'
   ax.plot([10],[20*np.log10(abs(z))],marker='*' if strict else 'o',ms=11 if strict else 9,mfc='#CC79A7' if strict else 'none',mec='#CC79A7',mew=1.6,ls='',label='FEKO：10 GHz严格残差档' if strict else 'FEKO：10 GHz默认容差初步结果')
   ax.annotate(f'{20*np.log10(abs(z)):.2f} dB',(10,20*np.log10(abs(z))),xytext=(-10,9 if not strict else -17),textcoords='offset points',ha='right',fontsize=9,color='#962D6B')
  ax.axvspan(.25,10,color='#FFF1D6',alpha=.35,zorder=-5)
  ax.set_xlim(.0001,12);ax.set_xticks([.0001,.001,.01,.1,1,10],['0.0001','0.001','0.01','0.1','1','10'])
  ax.set_title('近端串扰 NEXT' if ch=='NEXT' else '远端串扰 FEXT');ax.set_xlabel('频率 (GHz，对数坐标)');ax.set_ylabel('端口串扰电压比幅值 (dB)');ax.grid(alpha=.2);ax.legend(fontsize=8.5,loc='lower left')
 fig.suptitle('有限 CFRP 板：加入本轮10 GHz实际端口输出')
 fig.subplots_adjust(top=.83,bottom=.22,wspace=.23)
 strict_note='本轮10 GHz严格残差档达标；空间网格仍未验收。' if s['strict_1e6_completed'] else '本轮10 GHz严格1e−6档未通过；默认容差0.003输出仅为初步结果。'
 fig.text(.5,.02,'高频FEKO仅显示实际完成的孤立频点，不代表完整频扫。'+strict_note+'\nGI / DG50保持原模型，无参数拟合；所有新场结果均未完成空间网格验收。',ha='center',fontsize=9.5,color='.35')
 save(fig,'cfrp_next_fext_with_10GHz')
 (P/'reused_comparison_manifest.json').write_text(json.dumps({str(old_comparison.relative_to(P.parent)):sha(old_comparison)},indent=2),encoding='utf-8')
(P/'postprocess_checks.json').write_text(json.dumps({'verified_files':len(m),'compared_values':comp},indent=2),encoding='utf-8')
print(json.dumps({'verified_files':len(m),'compared_values':comp},indent=2))
