"""Postprocess saved server outputs and compare against digitized paper data."""
from pathlib import Path
import json,csv,hashlib
import numpy as np
from PIL import Image
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from digitize import CAL

P=Path(__file__).parent;OUT=P/'figures';OUT.mkdir(exist_ok=True)
plt.rcParams.update({'font.family':'Microsoft YaHei','mathtext.fontset':'stix','axes.unicode_minus':False,
                     'font.size':10,'axes.titlesize':12,'figure.dpi':150,'savefig.dpi':180})
db=lambda x:20*np.log10(np.maximum(abs(x),1e-300))
DATA={k:np.load(P/'evidence/results'/f'{k}.npz') for k in ['free','pec','gi','dg20','dg50','dg150','dg5000','dg40000']}
COL={'free':'#55a868','gi':'#4c4c4c','dg20':'#55a868','dg50':'#c44e52','dg150':'#4c4c4c','dg5000':'#55a868','dg40000':'#4c4c4c','pec':'#777777'}
LAB={'free':'自由空间','gi':'GI（来源重建）','dg20':'DG，20 根','dg50':'DG，50 根 / 16500 S/m','dg150':'DG，150 根','dg5000':'DG，5000 S/m','dg40000':'DG，40000 S/m','pec':'PEC 极限控制'}
ROWS=list(csv.DictReader((P/'digitized_points.csv').open()))
for r in ROWS:
    for k in ['x_px','y_px','f_Hz','NEXT_dB','half_linewidth_dB']:r[k]=float(r[k])
    d=DATA[r['model']];i=int(np.searchsorted(d['f_Hz'],r['f_Hz']));assert d['f_Hz'][i]==r['f_Hz']
    r['reconstructed_dB']=float(db(d['NEXT'][i]));r['difference_dB']=r['reconstructed_dB']-r['NEXT_dB']
with (P/'comparison_points.csv').open('w',newline='',encoding='utf-8') as f:
    w=csv.DictWriter(f,fieldnames=list(ROWS[0]));w.writeheader();w.writerows(ROWS)
stats=[]
for fig,model in dict.fromkeys((r['figure'],r['model']) for r in ROWS):
    rr=[r for r in ROWS if (r['figure'],r['model'])==(fig,model)];a=np.array([r['difference_dB'] for r in rr]);b=abs(a)
    stats.append(dict(figure=fig,model=model,count=len(a),min_MHz=min(r['f_Hz'] for r in rr)/1e6,max_MHz=max(r['f_Hz'] for r in rr)/1e6,
        signed_median_dB=float(np.median(a)),absolute_median_dB=float(np.median(b)),p95_absolute_dB=float(np.quantile(b,.95)),max_absolute_dB=float(max(b)),
        max_half_linewidth_dB=max(r['half_linewidth_dB'] for r in rr),
        image_segment_gate_pass=bool(np.median(b)<=.5 and np.quantile(b,.95)<=1.)))
(P/'comparison_summary.json').write_text(json.dumps(stats,indent=2))

fig,axs=plt.subplots(2,2,figsize=(13,9))
for ax,source,models,title in [(axs[0,0],'fig8',['free','gi'],'原文 Fig.8：自由空间与单板 GI'),
    (axs[0,1],'fig7',['dg20','dg50','dg150'],'原文 Fig.7：地导线数量'),
    (axs[1,0],'fig9',['dg5000','dg50','dg40000'],'原文 Fig.9：地板电导率')]:
    for model in models:
        d=DATA[model];ax.semilogx(d['f_Hz']/1e6,db(d['NEXT']),color=COL[model],lw=1.6,label=LAB[model])
        rr=[r for r in ROWS if r['figure']==source and r['model']==model]
        ax.semilogx([r['f_Hz']/1e6 for r in rr],[r['NEXT_dB'] for r in rr],'o',mfc='none',mec=COL[model],ms=4,mew=.8)
    ax.set(xlim=(.1,250),ylim=(-110,-40),xlabel='频率 (MHz)',ylabel='NEXT 幅值 (dB)',title=title)
    ax.grid(alpha=.2);ax.legend(fontsize=8,loc='lower left')
ax=axs[1,1]
for s in stats:
    rr=[r for r in ROWS if r['figure']==s['figure'] and r['model']==s['model']]
    ax.semilogx([r['f_Hz']/1e6 for r in rr],[r['difference_dB'] for r in rr],'.-',ms=3,lw=1,
                label=f"{s['figure'].replace('fig','Fig.')} / {LAB[s['model']]}")
ax.axhline(0,c='k',lw=.7);ax.axhspan(-1,1,color='#cccccc',alpha=.2)
ax.set(xlim=(.1,35),xlabel='频率 (MHz)',ylabel='本次计算 − 原图 (dB)',title='可辨识原图曲线段的幅差')
ax.set_ylim(-1.9,1.3)
ax.grid(alpha=.2);ax.legend(fontsize=7.5,loc='upper right',ncol=2)
for i,ax in enumerate(axs.ravel()):ax.text(.5,-.22,f'({chr(97+i)})',transform=ax.transAxes,ha='center',fontsize=11)
fig.suptitle('Rotgerink 2021 原参数重建：MTL 与论文 NEXT 曲线对照',fontsize=17,y=.99)
fig.text(.5,.025,'实线：服务器计算；空心圆：原论文仿真曲线数字化点。仅比较幅值，未拟合材料、端接或频率轴。\n200 个对数点 + 原图对应频点/数值检查点，共 378 点；高频窄陷波深度受采样影响。',ha='center',fontsize=10)
fig.subplots_adjust(left=.075,right=.98,top=.91,bottom=.14,hspace=.50,wspace=.26)
fig.savefig(OUT/'paper_reproduction_comparison.png');fig.savefig(OUT/'paper_reproduction_comparison.pdf');plt.close(fig)

# Full raster overlays show original traces even where they were not digitized.
for source,models in [('fig6',['free','gi','dg50']),('fig7',['dg20','dg50','dg150']),('fig8',['free','gi']),('fig9',['dg5000','dg50','dg40000'])]:
    a=np.asarray(Image.open(P/'paper_images'/f'{source}.jpeg'));cal=CAL[source]
    fig,ax=plt.subplots(figsize=(10,9));ax.imshow(a)
    for model,color in zip(models,['#0066cc','#dc00a2','#ff9700']):
        d=DATA[model];x=cal['x1']+(np.log10(d['f_Hz'])-5)*(cal['x2']-cal['x1'])/3
        y=cal['y1']+(-40-db(d['NEXT']))*(cal['y2']-cal['y1'])/70
        y=np.where((y>=cal['y1'])&(y<=cal['y2']),y,np.nan)
        ax.plot(x,y,'--',color=color,lw=1.3,label='本次 '+LAB[model])
    ax.set_axis_off();ax.set_title(source.replace('fig','原文 Fig.')+'：原始图像背景 + 本次 MTL 虚线',pad=12)
    ax.legend(loc='upper center',bbox_to_anchor=(.5,-.02),ncol=2,fontsize=9,frameon=False)
    fig.tight_layout();fig.savefig(OUT/f'{source}_overlay.png',bbox_inches='tight',pad_inches=.25);plt.close(fig)

# Data integrity, including untouched source dependencies copied to server.
m=json.loads((P/'evidence/results/manifest.json').read_text());verify=[]
for name,sha in m['outputs_sha256'].items():
    got=hashlib.sha256((P/'evidence/results'/name).read_bytes()).hexdigest();assert got==sha
    verify.append({'file':name,'sha256':got})
for name,sha in m['source_sha256'].items():
    assert hashlib.sha256((P/'evidence'/name).read_bytes()).hexdigest()==sha
(P/'verification.json').write_text(json.dumps({'archive_sha256':hashlib.sha256((P/'evidence.zip').read_bytes()).hexdigest(),
    'outputs_verified':verify,'source_files_verified':len(m['source_sha256']),'all_original_voltage_checks_pass':all(c['original_1e6_voltage_gate_pass'] for c in m['cases'])},indent=2))
print(json.dumps(stats,indent=2))
