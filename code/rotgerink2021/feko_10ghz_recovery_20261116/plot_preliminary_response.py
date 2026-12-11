"""Show completed default-tolerance output while strict run remains pending."""
from pathlib import Path
import csv,json,re,hashlib
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
P=Path(__file__).resolve().parent;S=P/'progress_snapshot';O=P/'figures';O.mkdir(exist_ok=True)
j=json.loads((S/'box035_original_tol_done.json').read_text());assert j['finished'] and j['returncode']==0 and j['residual_requested']==.003
raw=sorted(csv.DictReader((S/'tds_10GHz_box035_original_tol_loads.csv').open()),key=lambda r:int(re.search(r'(\d+)$',r['label']).group(1)))
assert len(raw)==4 and all(float(r['frequency_Hz'])==1e10 for r in raw)
vv=[complex(float(r['voltage_real_V']),float(r['voltage_imag_V'])) for r in raw]
ii=[complex(float(r['current_real_A']),float(r['current_imag_A'])) for r in raw]
assert all(abs(v-100*i)<1e-12 for v,i in zip(vv,ii));drive=1-vv[0]
field={'NEXT':-vv[2]/drive,'FEXT':-vv[3]/drive}
old=P.parent/'paper_10ghz_20261115';rrows=list(csv.DictReader((old/'comparison_points.csv').open(encoding='utf-8-sig')))
plt.rcParams.update({'font.family':'Microsoft YaHei','mathtext.fontset':'stix','axes.unicode_minus':False,'font.size':11,'pdf.fonttype':42})
fig,axs=plt.subplots(1,2,figsize=(13.8,5.5));table=[];files=[S/'box035_original_tol_done.json',S/'tds_10GHz_box035_original_tol_loads.csv',old/'comparison_points.csv']
for ax,ch in zip(axs,['NEXT','FEXT']):
 rr=sorted([r for r in rrows if r['case']=='tds' and r['model']=='gi' and r['response']==ch],key=lambda r:float(r['f_Hz']))
 lo=[r for r in rr if float(r['f_Hz'])<=2.5e8];hi=[r for r in rr if float(r['f_Hz'])>2.5e8]
 ax.semilogx([float(r['f_Hz'])/1e9 for r in lo],[float(r['FEKO_dB']) for r in lo],'o-',ms=2.5,lw=1.2,color='#0072B2',label='FEKO：旧47点（至250 MHz）')
 ax.plot([float(r['f_Hz'])/1e9 for r in hi],[float(r['FEKO_dB']) for r in hi],'D',ms=6,ls='',color='#0072B2',label='FEKO：旧1、3 GHz严格残差档')
 for name,color,ls,label in [('gi','#D55E00','--','GI–MTL'),('dg50','#009E73','-.','DG50–MTL')]:
  path=old/'evidence/mtl'/(name+'.npz');d=np.load(path);files.append(path)
  ax.plot(d['f_Hz']/1e9,20*np.log10(np.maximum(abs(d[ch]),1e-300)),ls,color=color,lw=1.35,label=label)
  idx=np.flatnonzero(d['f_Hz']==1e10).item();z=d[ch][idx]
  table.append({'response':ch,'method':name,'real':float(z.real),'imag':float(z.imag),'dB':float(20*np.log10(abs(z)))})
 value=float(20*np.log10(abs(field[ch])));table.append({'response':ch,'method':'FEKO_default_tolerance_preliminary','real':field[ch].real,'imag':field[ch].imag,'dB':value})
 ax.plot(10,value,'*',ms=13,color='#CC79A7',label='FEKO：本轮10 GHz初步结果')
 ax.annotate(f'{value:.2f} dB',(10,value),xytext=(-12,9),textcoords='offset points',ha='right',fontsize=10,color='#962D6B')
 ax.axvspan(.25,10,color='#FFF1D6',alpha=.4,zorder=-5)
 ax.set_xlim(.0001,13);ax.set_xticks([.0001,.001,.01,.1,1,10],['0.0001','0.001','0.01','0.1','1','10'])
 ax.set_title('近端串扰 NEXT' if ch=='NEXT' else '远端串扰 FEXT');ax.set_xlabel('频率 (GHz，对数坐标)');ax.set_ylabel('端口串扰电压比幅值 (dB)');ax.grid(alpha=.2);ax.legend(fontsize=8.5,loc='lower left')
fig.suptitle('有限 CFRP 板：10 GHz 已取得初步 FEKO 端口结果',fontsize=16)
fig.subplots_adjust(top=.82,bottom=.23,wspace=.23)
fig.text(.5,.03,'10 GHz：原始默认残差容差0.003，末残差0.002962；严格1e−6档仍在运行，空间网格尚未验收。\n高频只显示实际完成的孤立频点，未插值补造完整扫描；GI / DG50参数未拟合。',ha='center',fontsize=10,color='.35')
for ext in ['png','pdf','svg']:fig.savefig(O/('cfrp_10GHz_preliminary.'+ext),dpi=180,bbox_inches='tight')
with (P/'preliminary_10GHz.csv').open('w',newline='',encoding='utf-8-sig') as h:
 w=csv.DictWriter(h,fieldnames=list(table[0]));w.writeheader();w.writerows(table)
(S/'port_snapshot_manifest.json').write_text(json.dumps({str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in set(files)},indent=2),encoding='utf-8')
print(json.dumps(table,indent=2))
