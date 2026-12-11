"""Postprocessing only; G3 kept exploratory if its predeclared controls fail."""
from pathlib import Path
import json,hashlib,zipfile
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
P=Path(__file__).resolve().parent;E=P/'evidence_full';F=P/'figures';F.mkdir(exist_ok=True)
manifest=json.loads((E/'manifest.json').read_text())
bad=[k for k,v in manifest.items() if hashlib.sha256((E/k).read_bytes()).hexdigest()!=v];assert not bad,bad
old=pd.read_csv(E/'frozen_bridge.csv');fe=old[(old.kind=='AA')&(old.method=='FEKO')].sort_values('index').copy()
old[(old.kind=='AA')&(old.method=='DG-MTL + bridge L')].to_csv(P/'DG_current_reference.csv',index=False)
d=pd.read_csv(E/'responses.csv');sensitivity=pd.read_csv(E/'full_sensitivity.csv')
channels=['NEXT','FEXT','through','drive_V','S11','S21','Zin']
def z(g,k):return g[k+'_real'].to_numpy()+1j*g[k+'_imag'].to_numpy()
def db(a):return 20*np.log10(np.maximum(abs(a),1e-300))
def metric(ref,pred):
    err=db(pred/ref);ph=np.angle(pred/ref,deg=True)
    return dict(mean_absolute_dB=float(np.mean(abs(err))),max_absolute_dB=float(max(abs(err))),mean_absolute_phase_deg=float(np.mean(abs(ph))),
        max_absolute_phase_deg=float(max(abs(ph))),relative_complex_L2=float(np.linalg.norm(pred-ref)/np.linalg.norm(ref)),absolute_complex_RMSE=float(np.sqrt(np.mean(abs(pred-ref)**2))))
cols=['index','f_Hz']+[a for k in channels for a in (k+'_real',k+'_imag')]
combined=pd.concat([fe[cols].assign(group='FEKO'),d[cols+['group']]],ignore_index=True)
for k in channels:combined[k+'_dB']=db(z(combined,k));combined[k+'_phase_deg']=np.angle(z(combined,k),deg=True)
combined.to_csv(P/'comparison_complex.csv',index=False)
summary=[];errors=[]
for name,g in d.groupby('group'):
    g=g.sort_values('index')
    for k in channels:
        ref,pred=z(fe,k),z(g,k);summary.append(dict(group=name,channel=k,n=100,**metric(ref,pred)))
        for j in range(100):errors.append(dict(group=name,channel=k,index=j,f_Hz=float(g.iloc[j].f_Hz),delta_dB=float(db(pred[j]/ref[j])),
            phase_delta_deg=float(np.angle(pred[j]/ref[j],deg=True)),absolute_complex_delta=float(abs(pred[j]-ref[j]))))
summary=pd.DataFrame(summary);summary.to_csv(P/'error_summary.csv',index=False);pd.DataFrame(errors).to_csv(P/'pointwise_errors.csv',index=False)
controls=pd.read_csv(E/'endpoint_controls.csv');channel_checks=[]
for (name,k),g in controls.groupby(['control','channel']):
    ref=g.base_real.to_numpy()+1j*g.base_imag.to_numpy();rel=np.linalg.norm(g.absolute_delta)/np.linalg.norm(ref)
    channel_checks.append(dict(control=name,channel=k,relative_complex_L2=float(rel),max_dB=float(g.delta_dB.abs().max()),max_phase_deg=float(g.phase_delta_deg.abs().max())))
pd.DataFrame(channel_checks).to_csv(P/'endpoint_control_by_channel.csv',index=False)
sens_summary=[];sens_reference=[];mins=[]
base=d[d.group=='G3_endpoint_LC'].sort_values('index')
for name,g in sensitivity.groupby('control'):
    g=g.sort_values('index')
    for k in channels:
        sens_summary.append(dict(control=name,channel=k,**metric(z(base,k),z(g,k))))
        sens_reference.append(dict(control=name,channel=k,**metric(z(fe,k),z(g,k))))
pd.DataFrame(sens_summary).to_csv(P/'full_sensitivity_vs_G3.csv',index=False)
pd.DataFrame(sens_reference).to_csv(P/'full_sensitivity_vs_FEKO.csv',index=False)
for name,g in combined.groupby('group'):
    g=g.sort_values('index')
    for k in ('NEXT','FEXT'):
        a=abs(z(g,k));ix=np.flatnonzero((a[1:-1]<a[:-2])&(a[1:-1]<a[2:]))+1
        for rank,i in enumerate(ix):mins.append(dict(group=name,channel=k,rank=rank+1,f_MHz=float(g.iloc[i].f_Hz/1e6),value_dB=float(db(a[i]))))
pd.DataFrame(mins).to_csv(P/'sampled_local_minima.csv',index=False)
section=np.load(E/'sections.npz');lc_stats={}
for name in ('L','C'):
    a,b=section['old_'+name],section['finite_'+name]
    lc_stats[name+'_relative_change']=float(np.linalg.norm(b-a)/np.linalg.norm(a))
    lc_stats['old_'+name]=a.tolist();lc_stats['finite_'+name]=b.tolist()
(P/'LC_comparison.json').write_text(json.dumps(lc_stats,indent=2))
verification=dict(manifest_verified=len(manifest),bad=bad,baseline_reproduction=json.loads((E/'baseline_reproduction.json').read_text()),
    numerical_complete=json.loads((E/'complete.json').read_text()),section_checks=json.loads((E/'section_checks.json').read_text()),
    endpoint_checks=json.loads((E/'endpoint_checks.json').read_text()),endpoint_control_summary=json.loads((E/'control_summary.json').read_text()))
(P/'verification.json').write_text(json.dumps(verification,indent=2))

plt.rcParams.update({'font.family':'Times New Roman','mathtext.fontset':'stix','font.size':8,'axes.grid':True,'grid.alpha':.24,'pdf.fonttype':42})
style={'FEKO':('black','-','FEKO'),'G1_current':('#0072B2','--','G1: current bridge L'),
       'G2_finite_LC':('#009E73','-.','G2: finite-radius L/C'),'G3_endpoint_LC':('#D55E00','-','G3: endpoint L/C (exploratory)')}
def plot(ax,g,k,phase,group):
    g=g.sort_values('index');x=g.f_Hz.to_numpy()/1e6;v=z(g,k);y=np.angle(v,deg=True) if phase else db(v)
    if phase:
        cuts=np.flatnonzero(abs(np.diff(y))>180)+1;x=np.insert(x,cuts,np.nan);y=np.insert(y,cuts,np.nan)
    color,ls,label=style[group];ax.plot(x,y,color=color,linestyle=ls,label=label,linewidth=1.0,marker='.' if group=='FEKO' else None,markersize=2.5)
    ax.set_xlim(0,2500);ax.set_xlabel('Frequency (MHz)');ax.set_ylabel(k+(' phase (deg)' if phase else ' (dB)'))
    if phase:ax.set_ylim(-185,185);ax.set_yticks([-180,-90,0,90,180])
def figure(ch1,ch2,title):
    fig,axs=plt.subplots(2,2,figsize=(7.2,5.7));fig.subplots_adjust(left=.11,right=.98,bottom=.16,top=.84,hspace=.68,wspace=.30)
    for ax,k,phase,letter in [(axs[0,0],ch1,False,'a'),(axs[0,1],ch2,False,'b'),(axs[1,0],ch1,True,'c'),(axs[1,1],ch2,True,'d')]:
        for group in style:plot(ax,combined[combined.group==group],k,phase,group)
        ax.text(.5,-.32,f'({letter})',transform=ax.transAxes,ha='center',fontsize=10)
    h,l=axs[0,0].get_legend_handles_labels();fig.legend(h,l,ncol=2,loc='upper center',bbox_to_anchor=(.53,.96),frameon=False,fontsize=8)
    fig.suptitle(title,y=.995,fontsize=10);fig.text(.5,.012,'All-aluminum; GI-MTL controls; 100 original frequencies; G3 did not pass all independence checks',ha='center',fontsize=7)
    return fig
with PdfPages(P/'three_controls_complete.pdf') as pdf:
    for ch1,ch2,name,title in [('NEXT','FEXT','NEXT_FEXT','All-aluminum: three GI-MTL controls'),('S11','S21','S11_S21','All-aluminum: reflection and transmission')]:
        fig=figure(ch1,ch2,title);fig.savefig(F/f'{name}.png',dpi=240);fig.savefig(F/f'{name}.pdf');pdf.savefig(fig);plt.close(fig)
fig,axs=plt.subplots(2,2,figsize=(7.2,5.7));fig.subplots_adjust(left=.11,right=.98,bottom=.16,top=.84,hspace=.68,wspace=.30)
for ax,k,phase,letter in [(axs[0,0],'NEXT',False,'a'),(axs[0,1],'FEXT',False,'b'),(axs[1,0],'NEXT',True,'c'),(axs[1,1],'FEXT',True,'d')]:
    plot(ax,fe,k,phase,'FEKO');plot(ax,base,k,phase,'G3_endpoint_LC')
    for name,color in [('cut1p5625','#0072B2'),('cut6p25','#009E73'),('lead4_arm2','#CC79A7')]:
        g=sensitivity[sensitivity.control==name].sort_values('index');x=g.f_Hz.to_numpy()/1e6;y=np.angle(z(g,k),deg=True) if phase else db(z(g,k))
        if phase:
            cuts=np.flatnonzero(abs(np.diff(y))>180)+1;x=np.insert(x,cuts,np.nan);y=np.insert(y,cuts,np.nan)
        ax.plot(x,y,color=color,linestyle=':',linewidth=.9,label=name)
    ax.text(.5,-.32,f'({letter})',transform=ax.transAxes,ha='center',fontsize=10)
h,l=axs[0,0].get_legend_handles_labels();fig.legend(h,l,ncol=3,loc='upper center',bbox_to_anchor=(.53,.96),frameon=False,fontsize=7)
fig.suptitle('G3 reference-plane / discretization sensitivity: no baseline selection',y=.995,fontsize=10)
fig.savefig(F/'G3_sensitivity.png',dpi=240);fig.savefig(P/'G3_sensitivity.pdf');plt.close(fig)

rows=summary[summary.channel.isin(['NEXT','FEXT','S21'])]
lines=['# 全铝三组对照：结果及未通过项','',
 '**范围：本轮三组主对照采用 GI-MTL，不是 DG/GI 各自三组。** 全铝板、1 MHz–2.5 GHz、原 100 个线性频点。FEKO 保持冻结参考，未重算或拟合。',
 '', 'G1：当前 GI-MTL+bridge L。G2：同一个 bridge L，替换有限半径 PEC 截面 L/C，原 GI 地阻抗保留。G3：原截面参数，端部更换为含分段电感/节点电容的三维准静态电路。',
 '', '**G2 没有一致改善。G3 在预定 3.125 mm 参考截面下改善明显，但尚未通过全部端部离散和参考截面独立性门槛，不应当作已验证的新正式模型。**',
 '', '![三组幅相对比](figures/NEXT_FEXT.png)','', '## 原 100 点统计','',
 '| 组别 | 通道 | 平均绝对幅差 dB | 平均绝对相差 ° | 相对复数 L2 |','|---|---|---:|---:|---:|']
for _,r in rows.iterrows():lines.append(f'| {r.group} | {r.channel} | {r.mean_absolute_dB:.3f} | {r.mean_absolute_phase_deg:.3f} | {r.relative_complex_L2:.2%} |')
lines+=['', '全频点均保留；相位为包裹复比相差。相对复数 L2 是逐通道 ||预测−参考||₂/||参考||₂，不把大信号 through 与弱串扰混合平均。100 点无法精确定位全部谷值。',
 '', '## G2 的实现和限制','',
 '采用四根圆导体表面电荷 Fourier 展开、PEC 平面镜像、空气背景。12阶独立角度边界残差及8/12阶差异见 verification.json；C 正定且互易，L=μεC⁻¹。截面提取数值通过，不等于与三维薄线 FEKO 自动等价。FEKO 的薄线导体近似、端部、有限板模型未同时改变，因而不保证整体吻合改善。',
 '', '## G3 的实现和限制','',
 '原 200 mm MTL 两端各扣除3.125 mm，剩余193.75 mm；扣除部分由端部电路内的四线引出段恢复。桥线仍总长2.2 mm、半径55 μm，中央0.7333 mm支路保持100 Ω源负载。每端主线分2段，桥线外侧臂各1段。共32节点、28支路；由几何 Neumann/Coulomb 线积分得到部分 L 和电荷势系数 P，C=P⁻¹，半径用于对称平滑。PEC镜像下的原GI有限导电增量补入引出支路。',
 '', '没有从冻结 FEKO 反推 L/C。但该模型仍是近似：分段均匀电流/电荷、平滑线核、无限PEC镜像；未完整包括端部与剩余长主线的非局部场耦合、延迟和辐射、有限板边缘散射。不是完整全波PEEC复现。',
 '', '## 独立检查','',f'归档{len(manifest)}项哈希通过；G1还原及数值残差见verification.json。G3电感/电容矩阵正定、互易；积分阶数检查通过。',
 '', '预先参考面/离散门槛为幅差≤0.2 dB、相差≤2°且复数L2≤2%；原 lead4、arm2 和两个参考面控制未全部通过。参考面改变时陷波附近最大相差约78°/168°，不能只用远离谷值的接近宣称模型稳定。',
 '', '原 control_summary.json 的混合通道 L2 受 through 大信号支配，不用于弱串扰判定；后处理逐通道结果见 endpoint_control_by_channel.csv。以下为追加全100点的参考面/离散敏感性；原G3基线不替换，也不从中选取最吻合者。',
 '', '![G3全频敏感性](figures/G3_sensitivity.png)', '',
 '| 控制 | 通道 | 对原G3平均幅差 dB | 平均相差 ° | 逐通道相对复数L2 |','|---|---|---:|---:|---:|']
for r in sens_summary:
    if r['channel'] in ('NEXT','FEXT'):lines.append(f"| {r['control']} | {r['channel']} | {r['mean_absolute_dB']:.3f} | {r['mean_absolute_phase_deg']:.3f} | {r['relative_complex_L2']:.2%} |")
lines+=['','参考面敏感性提示局部端部与主线之间的场耦合/参考面闭合仍需改进，尚未唯一定位到某一电容或互感项。',
 '', '全频弱串扰的逐通道复数敏感性约12%–23%，不是原混合through统计看上去的小于1%。加密版本约1.4 GHz出现局部尖峰；未平滑或删去。这也是G3尚不替换正式基线的依据。',
 '', '## 数学与物理性审计','',
 '详见MATHEMATICAL_AUDIT.md。G3实际使用人为选定的半径平滑线核，不是已经独立验证的真实圆柱表面/体积分；未拟合不等于物理准确，曲线改善仍可能包含误差抵消。',
 '', '## 结论','',
 '保留G1为当前基线。G2有限半径截面本身数值可靠，但这次整体误差没有一致改善，暂不替换。G3是更有希望的改进方向：其预定配置在幅度、相位与复数误差上同时改善；但现阶段保留为探索性结果，优先解决参考面和离散独立性，再讨论替换正式模型。',
 '', '没有追加G2与G3组合，避免在尚未验收时混合两项改动。没有开展DG三组替代，因为其圆柱地排/星形回流边界需要单独一致建模。',
 '', '数据：comparison_complex.csv含FEKO和三组共400行；error_summary.csv、pointwise_errors.csv、sampled_local_minima.csv；全频敏感性见full_sensitivity_vs_G3.csv和full_sensitivity_vs_FEKO.csv。DG当前曲线另存DG_current_reference.csv，仅为冻结参考。全部原状态保存在evidence_full/states。',
 '', '参考：[Ruehli 1974](https://doi.org/10.1109/TMTT.1974.1128204)，仅采用部分元件思路，不声称严格复现。',
 '', '服务器目录 F:/CodexResearch/heterogeneous_aa_three_controls_20261123，主计算及补充均已结束。']
(P/'REPORT.md').write_text('\n'.join(lines)+'\n',encoding='utf8')
with zipfile.ZipFile(P/'three_controls_results.zip','w',zipfile.ZIP_DEFLATED) as archive:
    for x in [p for p in P.iterdir() if p.suffix in ('.csv','.json','.md','.pdf','.py')]+list(F.glob('*')):archive.write(x,x.relative_to(P))
print('HASH VERIFIED',len(manifest));print(rows.to_string(index=False));print('SENSITIVITY');print(pd.DataFrame(sens_summary).query("channel in ['NEXT','FEXT']").to_string(index=False))
