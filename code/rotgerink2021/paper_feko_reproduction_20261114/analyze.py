"""Local postprocessing of completed server FEKO data; no numerical field/MTL solves."""
from pathlib import Path
import csv,json,re,hashlib
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from PIL import Image
P=Path(__file__).parent;E=P/'evidence';O=P/'figures';O.mkdir(exist_ok=True)
db=lambda z:20*np.log10(np.maximum(np.abs(z),1e-300))
plt.rcParams.update({'font.family':'Microsoft YaHei','mathtext.fontset':'stix','axes.unicode_minus':False,'font.size':10,'savefig.dpi':180})

def read_job(folder,j):
    stem=folder/'field'/j['name'];raw=list(csv.DictReader(Path(str(stem)+'_loads.csv').open()))
    assert len(raw)==4,raw
    # FEKO load labels are retained in the output CSV for audit.
    vs=np.array([complex(float(r['voltage_real_V']),float(r['voltage_imag_V'])) for r in raw])
    ii=np.array([complex(float(r['current_real_A']),float(r['current_imag_A'])) for r in raw])
    assert np.allclose(vs,100*ii,rtol=1e-12,atol=1e-15)
    vd=1-vs[0];near=-vs[2];far=-vs[3];z=vd/ii[0]
    out=Path(str(stem)+'.out').read_text(errors='replace')
    # Rounded text load results cross-check CSV ordering and voltage convention.
    r=re.findall(r'\|\s*(1282|1285|1288|1291)\s*\|\s*([\d.E+\-]+)\s+([\d.E+\-]+)',out)
    vv=np.array([complex(float(a),float(b)) for _,a,b in r])
    assert len(vv)==4 and np.allclose(vv,vs,rtol=8e-5,atol=5e-12),(stem,vs,vv)
    row={k:j[k] for k in ('name','kind','level','f_Hz')}
    row['load_labels']=';'.join(r['label'] for r in raw)
    for name,value in [('NEXT',near/vd),('FEXT',far/vd),('Zin_ohm',z),('drive_V',vd)]+[(f'I{k+1}_A',v) for k,v in enumerate(ii)]:
        row[name+'_real']=float(value.real);row[name+'_imag']=float(value.imag)
    row['NEXT_dB']=float(db(near/vd))
    for name,pattern in [('plate_loss_W',r'Total loss in triangles:\s*([\d.E+\-]+)'),('active_power_W',r'total active power:\s*([\d.E+\-]+)')]:
        m=re.search(pattern,out);row[name]=float(m.group(1)) if m else 0.
    memory=re.search(r'Peak memory usage during the whole solution:\s*([\d.]+)\s+(MByte|GByte)',out)
    assert memory,stem
    row['peak_MiB']=float(memory.group(1))*(1024 if memory.group(2)=='GByte' else 1)
    rr=json.loads(Path(str(stem)+'_result.json').read_text());row['seconds']=rr['seconds'];row['warnings']=';'.join(rr['warnings'])
    return row

rows=[]
for sub,jobs in [('attempt3','pilot_jobs.json'),('curve','jobs.json')]:
    folder=E/sub
    for j in json.loads((folder/jobs).read_text()):
        r=json.loads((folder/'field'/(j['name']+'_result.json')).read_text())
        assert r['finished'] and r['returncode']==0,r
        rows.append(read_job(folder,j))
with (P/'responses.csv').open('w',newline='',encoding='utf-8') as h:
    w=csv.DictWriter(h,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
zval=lambda r:complex(r['NEXT_real'],r['NEXT_imag'])

checks=[]
for fine in [r for r in rows if r['kind']=='tds' and r['level']=='M1']:
    coarse=next(r for r in rows if r['kind']=='tds' and r['level']=='M0' and abs(r['f_Hz']/fine['f_Hz']-1)<1e-10)
    delta=abs(zval(coarse)-zval(fine));limit=max(2e-7,.02*abs(zval(fine)));dd=abs(coarse['NEXT_dB']-fine['NEXT_dB'])
    checks.append(dict(f_Hz=fine['f_Hz'],M0_dB=coarse['NEXT_dB'],M1_dB=fine['NEXT_dB'],delta_dB=dd,delta_complex=delta,limit_complex=limit,passed=dd<=.2 and delta<=limit))
checks.sort(key=lambda r:r['f_Hz'])
refs=list(csv.DictReader((P/'paper_reference/digitized_feko.csv').open()));pairs=[]
for r in refs:
    f=float(r['f_Hz']);q=min((q for q in rows if q['kind']==r['model'] and q['level']=='M0'),key=lambda q:abs(q['f_Hz']/f-1))
    assert abs(q['f_Hz']/f-1)<1e-9,(f,q)
    pairs.append(dict(kind=r['model'],f_Hz=f,paper_dB=float(r['NEXT_dB']),FEKO_dB=q['NEXT_dB'],delta_dB=q['NEXT_dB']-float(r['NEXT_dB']),image_line_span_px=int(r['line_span_px'])))
with (P/'paper_comparison.csv').open('w',newline='') as h:
    w=csv.DictWriter(h,fieldnames=pairs[0].keys());w.writeheader();w.writerows(pairs)
stats=[]
for kind in ('free','tds'):
    q=[r for r in pairs if r['kind']==kind];v=np.array([r['delta_dB'] for r in q]);a=abs(v)
    stats.append(dict(kind=kind,count=len(q),fmin_Hz=q[0]['f_Hz'],fmax_Hz=q[-1]['f_Hz'],signed_median_dB=float(np.median(v)),median_absolute_dB=float(np.median(a)),p95_absolute_dB=float(np.quantile(a,.95)),max_absolute_dB=float(a.max()),paper_p95_gate_pass=bool(np.quantile(a,.95)<=1)))
summary=dict(paper_comparison=stats,local_mesh_checks=checks,all_mesh_checks_pass=all(r['passed'] for r in checks),
             solved_cases=len(rows),warnings=[r for r in rows if r['warnings']],negative_plate_loss=[r for r in rows if r['plate_loss_W']<0],
             total_solver_seconds=sum(r['seconds'] for r in rows),max_peak_MiB=max(r['peak_MiB'] for r in rows))
(P/'summary.json').write_text(json.dumps(summary,indent=2))

D={kind:sorted([r for r in rows if r['kind']==kind and r['level']=='M0'],key=lambda r:r['f_Hz']) for kind in ('free','tds')}
MT=P.parent/'paper_reproduction_20261114/evidence/results'
colors={'free':'#008b64','tds':'#2265b0'}
fig,ax=plt.subplots(2,2,figsize=(13,9))
for a,kind,title,models in [(ax[0,0],'tds','单层 CFRP：原文 Fig.6 黑色 FEKO 实线',['gi','dg50']),
                          (ax[0,1],'free','自由空间：原文 Fig.6 绿色 FEKO 实线',['free'])]:
    rr=D[kind];pp=[r for r in pairs if r['kind']==kind]
    a.semilogx([r['f_Hz']/1e6 for r in rr],[r['NEXT_dB'] for r in rr],'.-',ms=4,color=colors[kind],label='本次 FEKO 直接解')
    a.semilogx([r['f_Hz']/1e6 for r in pp],[r['paper_dB'] for r in pp],'o',mfc='none',mec='black',ms=5,label='论文 FEKO 实线数字化点')
    for model,cc in zip(models,['#e58022','#8c65a0']):
        d=np.load(MT/f'{model}.npz');a.semilogx(d['f_Hz']/1e6,db(d['NEXT']),'--',color=cc,lw=1,label={'gi':'现有 GI–MTL（来源重建）','dg50':'现有 DG–MTL（50 根）','free':'现有解析 MTL'}[model])
    a.axvspan(150,250,color='gray',alpha=.12,label='约150 MHz以上：额外检查')
    if kind=='tds':
        bad=[r for r in rr if r['plate_loss_W']<0]
        if bad:a.semilogx([r['f_Hz']/1e6 for r in bad],[r['NEXT_dB'] for r in bad],'rx',ms=6,label='本次薄层负耗散点')
    a.set(xlim=(.1,250),ylim=(-110,-40),title=title,xlabel='频率 (MHz)',ylabel='NEXT 幅值 (dB)');a.grid(alpha=.2);a.legend(fontsize=8,loc='lower left')
a=ax[1,0]
for kind in ('free','tds'):
    rr=[r for r in pairs if r['kind']==kind];a.semilogx([r['f_Hz']/1e6 for r in rr],[r['delta_dB'] for r in rr],'.-',c=colors[kind],label={'free':'自由空间','tds':'单层 CFRP'}[kind])
a.axhline(0,c='black',lw=.6);a.axhspan(-1,1,color='gray',alpha=.15)
a.set(title='原图可辨识段：本次 FEKO − 论文 FEKO',xlabel='频率 (MHz)',ylabel='幅差 (dB)');a.grid(alpha=.2);a.legend()
a=ax[1,1];a.semilogx([r['f_Hz']/1e6 for r in checks],[r['delta_dB'] for r in checks],'o-',c='#2265b0');a.axhline(.2,c='gray',ls='--',label='局部诊断门槛 0.2 dB')
a.set(title='仅改变地板网格：M0 / M1',xlabel='频率 (MHz)',ylabel='NEXT 幅差绝对值 (dB)');a.grid(alpha=.2);a.legend()
for i,a in enumerate(ax.ravel()):a.text(.5,-.23,f'({chr(97+i)})',transform=a.transAxes,ha='center')
fig.suptitle('Rotgerink 2021 原参数 FEKO 重建：近端差分串扰 NEXT',fontsize=17,y=.99)
fig.text(.5,.025,'1.8 m PEC 线对；r = 0.55 mm；a = 2.2 mm；d = 20 mm；h = 4 mm；εr = 2.5；两端 100 Ω 差分端接。\nCFRP：1.3 mm、16500 S/m；板面范围和桥线为重建假设。原图 FEKO 实线仅可追踪至约150 MHz；高频陷波有限采样。',ha='center',fontsize=9)
fig.subplots_adjust(left=.075,right=.98,bottom=.15,top=.90,hspace=.50,wspace=.25)
for ext in ('png','pdf'):fig.savefig(O/f'feko_paper_comparison.{ext}')
plt.close(fig)

im=np.asarray(Image.open(P/'paper_reference/fig6.jpeg'))
fig,a=plt.subplots(figsize=(10,9));a.imshow(im)
for kind,col in [('free','#0069cb'),('tds','#db7500')]:
    rr=D[kind];f=np.array([r['f_Hz'] for r in rr]);v=np.array([r['NEXT_dB'] for r in rr]);x=189+np.log10(f/1e5)*(1566-189)/3;y=130+(-40-v)*(1326-130)/70
    y[(y<130)|(y>1326)]=np.nan;a.plot(x,y,'.--',c=col,lw=1.3,ms=3,label='本次 FEKO '+{'free':'自由空间','tds':'单层 CFRP'}[kind])
x150=189+np.log10(150e6/1e5)*(1566-189)/3;a.axvspan(x150,1749,color='gray',alpha=.12)
a.set_axis_off();a.set_title('原文 Fig.6 + 本次 FEKO；灰区为额外检查',pad=12);a.legend(loc='upper center',bbox_to_anchor=(.5,-.015),ncol=2,frameon=False)
fig.tight_layout();fig.savefig(O/'fig6_feko_overlay.png',bbox_inches='tight');plt.close(fig)
print(json.dumps(summary,indent=2))
