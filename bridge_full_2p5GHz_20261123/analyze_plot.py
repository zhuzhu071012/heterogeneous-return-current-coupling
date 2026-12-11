"""Postprocess archived solves only. No local field/MTL solve or fitted parameter."""
from pathlib import Path
import csv,json,hashlib,zipfile
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
P=Path(__file__).resolve().parent;E=P/'evidence';F=P/'figures';F.mkdir(exist_ok=True)
REF=P.parent/'compare_2p5GHz_4boards_20261116/evidence'
KINDS=['AA','CC','AC','CA'];NAMES={'AA':'All aluminum','CC':'All CFRP','AC':'Aluminum to CFRP','CA':'CFRP to aluminum'}
CHANNELS=['NEXT','FEXT','through','drive_V','S11','S21','Zin']
def z(a,k):return a[k+'_real'].to_numpy()+1j*a[k+'_imag'].to_numpy()
def db(a):return 20*np.log10(np.maximum(abs(a),1e-300))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
manifest=json.loads((E/'manifest.json').read_text())
bad=[str(p) for p,h in manifest.items() if sha(E/p)!=h];assert not bad,bad
old_manifest=json.loads((REF/'manifest.json').read_text());source_hash={}
old=pd.read_csv(E/'frozen_comparison.csv');mtl=pd.read_csv(E/'mtl_responses.csv')
assert len(mtl)==1600 and len(old)==1200
field=[];max_export_delta=0.
for _,r in old[old.method=='FEKO'].iterrows():
    rel=f'field\\{r.kind}_M1_i{int(r["index"]):03d}_loads.csv';p=REF/rel
    source_hash[rel]=sha(p);assert source_hash[rel]==old_manifest[rel]
    a=sorted(csv.DictReader(p.open()),key=lambda x:x['label'])
    v=np.array([complex(float(q['voltage_real_V']),float(q['voltage_imag_V'])) for q in a])
    drive=1-v[0]
    vals=dict(NEXT=-v[2]/drive,FEXT=-v[3]/drive,through=-v[1]/drive,drive_V=drive,S11=2*drive-1,S21=-2*v[1],Zin=drive/(v[0]/100.))
    row=dict(method='FEKO',kind=r.kind,index=int(r['index']),f_Hz=r.f_Hz)
    for k,value in vals.items():row[k+'_real']=value.real;row[k+'_imag']=value.imag
    for k in ('NEXT','FEXT','drive_V'):
        max_export_delta=max(max_export_delta,abs(vals[k]-complex(r[k+'_real'],r[k+'_imag'])))
    field.append(row)
assert max_export_delta<1e-12
fe=pd.DataFrame(field)
corrected=mtl[mtl.variant=='bridge_L'].copy();corrected['method']=corrected.method+' + bridge L'
ideal=mtl[mtl.variant=='ideal'].copy();ideal['method']=ideal.method+' ideal'
cols=['method','kind','index','f_Hz']+[q for k in CHANNELS for q in (k+'_real',k+'_imag')]
complete=pd.concat([fe[cols],corrected[cols]],ignore_index=True).sort_values(['kind','method','index'])
all_versions=pd.concat([complete,ideal[cols]],ignore_index=True).sort_values(['kind','method','index'])
for k in CHANNELS:
    complete[k+'_dB']=db(z(complete,k));complete[k+'_phase_deg']=np.angle(z(complete,k),deg=True)
assert len(complete)==1200 and np.isfinite(complete.select_dtypes('number').to_numpy()).all()
complete.to_csv(P/'comparison_complex.csv',index=False);all_versions.to_csv(P/'comparison_before_after_complex.csv',index=False)
for kind in KINDS:complete[complete.kind==kind].to_csv(P/f'{kind}_complex.csv',index=False)
errors=[];summary=[]
for (kind,method),g in all_versions[all_versions.method!='FEKO'].groupby(['kind','method']):
    a=fe[fe.kind==kind].merge(g,on=['kind','index'],suffixes=('_ref','_pred')).sort_values('index')
    assert len(a)==100 and np.allclose(a.f_Hz_ref,a.f_Hz_pred,rtol=1e-12,atol=1e-6)
    for k in CHANNELS:
        ref=a[k+'_real_ref'].to_numpy()+1j*a[k+'_imag_ref'].to_numpy();pred=a[k+'_real_pred'].to_numpy()+1j*a[k+'_imag_pred'].to_numpy()
        amp=db(pred/ref);ph=np.angle(pred/ref,deg=True);delta=abs(pred-ref)
        summary.append(dict(kind=kind,method=method,channel=k,n=100,mean_absolute_dB=float(np.mean(abs(amp))),max_absolute_dB=float(max(abs(amp))),
                            mean_absolute_phase_deg=float(np.mean(abs(ph))),max_absolute_phase_deg=float(max(abs(ph))),
                            absolute_complex_RMSE=float(np.sqrt(np.mean(delta**2))),relative_complex_L2=float(np.linalg.norm(pred-ref)/np.linalg.norm(ref))))
        for j,(_,r) in enumerate(a.iterrows()):errors.append(dict(kind=kind,method=method,index=int(r['index']),f_Hz=r.f_Hz_ref,channel=k,
            signed_dB=float(amp[j]),wrapped_phase_error_deg=float(ph[j]),absolute_complex_delta=float(delta[j])))
summary=pd.DataFrame(summary);summary.to_csv(P/'before_after_error_summary.csv',index=False)
summary[summary.method.str.contains('bridge')].to_csv(P/'error_summary.csv',index=False)
pd.DataFrame(errors).to_csv(P/'pointwise_errors.csv',index=False)
audit=dict(server_manifest_verified=len(manifest),bad=bad,feko_load_files_verified=len(source_hash),max_feko_export_absolute_delta=max_export_delta,
           mtl_checks=json.loads((E/'checks.json').read_text()),frozen_comparison_sha256=sha(E/'frozen_comparison.csv'))
(P/'verification.json').write_text(json.dumps(audit,indent=2))
(P/'feko_reference_hashes.json').write_text(json.dumps(source_hash,indent=2))
plt.rcParams.update({'font.family':'Times New Roman','mathtext.fontset':'stix','font.size':8,'axes.grid':True,'grid.alpha':.24,'axes.unicode_minus':True,'pdf.fonttype':42})
styles={'FEKO':('black','-'),'DG-MTL + bridge L':('#0072B2','--'),'GI-MTL + bridge L':('#D55E00','-.'),
        'DG-MTL ideal':('#0072B2',':'),'GI-MTL ideal':('#D55E00',':')}
main_methods=['FEKO','DG-MTL + bridge L','GI-MTL + bridge L']
def curve(ax,g,k,phase,method):
    g=g.sort_values('index');x=g.f_Hz.to_numpy()/1e6;zz=z(g,k);y=np.angle(zz,deg=True) if phase else db(zz)
    if phase:
        cut=np.flatnonzero(abs(np.diff(y))>180)+1
        x=np.insert(x,cut,np.nan);y=np.insert(y,cut,np.nan)
    color,ls=styles[method]
    ax.plot(x,y,color=color,linestyle=ls,linewidth=1.15 if method=='FEKO' else 1.0,label=method,
            marker='.' if method=='FEKO' else None,markersize=2.5)
    ax.set_xlim(0,2500);ax.set_xlabel('Frequency (MHz)')
    if phase:ax.set_ylim(-185,185);ax.set_yticks([-180,-90,0,90,180])
def single(kind,include_ideal=False):
    fig,axs=plt.subplots(2,2,figsize=(7.2,5.6));fig.subplots_adjust(left=.10,right=.98,bottom=.16,top=.85,hspace=.70,wspace=.28)
    methods=main_methods+(['DG-MTL ideal','GI-MTL ideal'] if include_ideal else [])
    data=all_versions[all_versions.kind==kind]
    for ax,k,phase,letter in [(axs[0,0],'NEXT',False,'a'),(axs[0,1],'FEXT',False,'b'),(axs[1,0],'NEXT',True,'c'),(axs[1,1],'FEXT',True,'d')]:
        for method in methods:curve(ax,data[data.method==method],k,phase,method)
        ax.set_ylabel(k+(' phase (deg)' if phase else ' (dB)'));ax.text(.5,-.32,f'({letter})',transform=ax.transAxes,ha='center',va='top',fontsize=10)
    handles,labels=axs[0,0].get_legend_handles_labels();fig.legend(handles,labels,loc='upper center',bbox_to_anchor=(.54,.94),ncol=3,frameon=False,fontsize=7.5)
    fig.suptitle(f'{kind}: {NAMES[kind]}'+(' | before / after bridge L' if include_ideal else ''),y=.995,fontsize=10)
    fig.text(.5,.015,'100 original frequencies; wrapped phase; common PEC-image bridge-L approximation',ha='center',fontsize=7)
    return fig
with PdfPages(P/'four_boards_complete.pdf') as pdf,PdfPages(P/'four_boards_before_after.pdf') as before:
    for kind in KINDS:
        fig=single(kind);fig.savefig(F/f'{kind}_amplitude_phase.png',dpi=240);fig.savefig(F/f'{kind}_amplitude_phase.pdf');pdf.savefig(fig);plt.close(fig)
        fig=single(kind,True);fig.savefig(F/f'{kind}_before_after.png',dpi=220);before.savefig(fig);plt.close(fig)
for phase,name in [(False,'amplitude_overview'),(True,'phase_overview')]:
    fig,axs=plt.subplots(2,4,figsize=(12.6,5.8));fig.subplots_adjust(left=.065,right=.99,bottom=.14,top=.88,hspace=.40,wspace=.34)
    for col,kind in enumerate(KINDS):
        for row,k in enumerate(('NEXT','FEXT')):
            ax=axs[row,col]
            for method in main_methods:curve(ax,complete[(complete.kind==kind)&(complete.method==method)],k,phase,method)
            ax.set_title(f'{kind} / {k}',fontsize=10);ax.set_ylabel(('Phase (deg)' if phase else 'Magnitude (dB)'))
    handles,labels=axs[0,0].get_legend_handles_labels();fig.legend(handles,labels,ncol=3,loc='upper center',frameon=False,fontsize=9)
    fig.text(.5,.025,'1 MHz–2.5 GHz, 100 original frequencies; same unfitted PEC-image bridge network on all four boards',ha='center',fontsize=9)
    fig.savefig(F/f'{name}.png',dpi=220);fig.savefig(F/f'{name}.pdf');plt.close(fig)

# Flat statistics for the requested NEXT/FEXT comparison, including the old baseline.
core=summary[summary.channel.isin(['NEXT','FEXT'])]
core.to_csv(P/'NEXT_FEXT_before_after_summary.csv',index=False)
table=core[core.method.str.contains('bridge')]
lines=['# 加桥线网络后的完整结果','',
       '频率 1 MHz–2.5 GHz，100 个原始线性频点；AA 全铝、CC 全 CFRP、AC 铝→CFRP、CA CFRP→铝。三个主对照是 FEKO、DG-MTL + bridge L、GI-MTL + bridge L。',
       '', 'FEKO 使用原来已含桥线的 400 个直接解，本轮未新增 FEKO。新增 800 组加桥线 MTL，另算 800 组零桥线对照。未调参。',
       '', '**适用性限制：四种板材共用上一轮 PEC 镜像近似桥线电感网络，不是材料相关端部网络的独立验证。100 点不能精确定位全部陷波；原 FEKO 的局部网格检查不等于全频段收敛。**',
       '', '![完整幅度总览](figures/amplitude_overview.png)','', '![完整包裹相位总览](figures/phase_overview.png)',
       '', '## 全 100 点误差', '', '相差为包裹复比相差的平均绝对值。复数 L2 为 ||预测−FEKO||₂/||FEKO||₂。深谷点未删除；dB/相位误差应与复数误差一起判断。', '',
       '| 板材 | 加桥线方法 | 通道 | 平均绝对幅差 dB | 平均绝对相差 ° | 相对复数 L2 |',
       '|---|---|---|---:|---:|---:|']
for _,r in table.iterrows():lines.append(f'| {r.kind} | {r.method} | {r.channel} | {r.mean_absolute_dB:.3f} | {r.mean_absolute_phase_deg:.3f} | {r.relative_complex_L2:.2%} |')
lines+=['','## 验证与数据来源','',f'服务器证据 {len(manifest)} 项哈希通过；原 FEKO 400 份加载数据逐项核验来源哈希，并复算观测量，最大复差 {max_export_delta:.3e}。',
        '', '数值检查：','', '```json',json.dumps(audit['mtl_checks'],indent=2),'```',
        '', '零桥线检查覆盖全部 800 组响应，模态/状态指数交叉检查覆盖四板材、两方法的 0/49/99 索引。已有 GI complex tanh 警告保留；所有输出有限，不能把这些代数检查当作物理模型验证。',
        '', '主 PDF：four_boards_complete.pdf（四页，每板材 NEXT/FEXT 幅相四图）。前后比较 PDF：four_boards_before_after.pdf（四页，包含原理想端接）。',
        '', '完整数据 comparison_complex.csv 共 1200 行，含实部、虚部、dB 和包裹相位。comparison_before_after_complex.csv 共 2000 行，另含原模型。Zin 的 dB 列表示 20log10(|Zin|/1Ω)，不作传输系数解释。四板材另有独立 CSV。',
        '', '统计见 error_summary.csv、before_after_error_summary.csv、NEXT_FEXT_before_after_summary.csv、pointwise_errors.csv。800 组桥线节点状态保存在 evidence/states。',
        '', '服务器目录 F:/CodexResearch/heterogeneous_bridge_full_20261123。本轮计算已结束。']
(P/'REPORT.md').write_text('\n'.join(lines)+'\n',encoding='utf8')
with zipfile.ZipFile(P/'complete_results.zip','w',zipfile.ZIP_DEFLATED) as zz:
    items=[x for x in P.iterdir() if x.suffix.lower() in ('.csv','.md','.pdf','.json')]+list(F.glob('*'))
    for x in items:zz.write(x,x.relative_to(P))
print('VERIFIED',json.dumps(audit['mtl_checks']));print(table.to_string(index=False))
