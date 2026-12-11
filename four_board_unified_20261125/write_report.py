"""Postprocess stored scalar metrics into a Chinese report; no numerical solves."""
from pathlib import Path
import json
import pandas as pd
P=Path(__file__).resolve().parent
t=pd.read_csv(P/'total_errors.csv');d=t[t.band=='full'];c=pd.read_csv(P/'paired_board_changes.csv')
def table(mode):
    head='|板材|统一模型|NEXT复数相对L2|FEXT复数相对L2|NEXT/FEXT幅差中位数(dB)|NEXT/FEXT最大幅差(dB)|NEXT/FEXT最大相差(°)|\n|---|---|---:|---:|---:|---:|---:|\n'
    for kind in ('AA','CC','AC','CA'):
        for method in ('DG-MTL','GI-MTL'):
            a=d[(d.kind==kind)&(d['mode']==mode)&(d.method==method)].set_index('channel');n=a.loc['NEXT_'+('c' if mode=='CM' else 'd')];f=a.loc['FEXT_'+('c' if mode=='CM' else 'd')]
            head+=f"|{kind}|动态PEC＋{method[:2]}|{n.relative_complex_L2:.2%}|{f.relative_complex_L2:.2%}|{n.median_abs_dB:.3f} / {f.median_abs_dB:.3f}|{n.max_abs_dB:.3f} / {f.max_abs_dB:.3f}|{n.max_abs_phase_deg:.2f} / {f.max_abs_phase_deg:.2f}|\n"
    return head
report=r'''# 冻结统一算法的AA/CC/AC/CA四板对照

2026-11-25。**统一算法能够保持四种板材总NEXT/FEXT的主要曲线形状；AC/CA没有使总体误差明显恶化。但当前局部谷值和相位误差仍大，材料顺序的细小差异没有被可靠预测。** 本轮没有拟合参考、增加界面元件或调整物理参数。

## 1. 比较对象与复用范围

全部采用240×120mm、厚1.3mm板，200mm主线、4mm线高、0.55mm线半径、两对四根线。每根线端部经50Ω臂到本对共同点，再由竖直线接板。A为铝(3.5×10⁷S/m)，C为各向同性有效CFRP(16500S/m)。沿主扰激励方向，AA、CC为均匀板，AC为前铝后CFRP，CA反之；两段各100mm。接缝采用既有共节点理想电连接，无额外接触R/L/C。

FEKO直接复用既有M2的400个场解，每板100点；每场解保留两个源基向量，可重构DM和CM，共800行。所有复用场解均完成、返回码0、无原生警告。这里没有新增FEKO。频率仍为1MHz–2.5GHz的100个线性点。

解析侧为

\[
Z_{hyb}^{(m,k)}=Z_{G,PEC,18}+\bigl(Z_{MTL}^{(m,k)}-Z_{MTL,lossless}^{(m)}\bigr),\quad m\in\{DG,GI\}.
\]

共同使用先前验证的18阶动态PEC矩阵和原端部几何L，每个方法减自己的冻结无损参考。材料顺序只改变原分段MTL的对应材料。DG仍有92个离散地导体及既有横向星形连接，GI仍使用来源重建的地阻抗表达。二者均未增加接缝拟合网络。

CC的400行统一预测直接复用；AA/AC/CA新增600个材料网络，共1200行，合计1600行预测。另6个CC选点网络仅用于核对冻结流程，重算结果与旧CC端口结果完全一致。完整几何与观测量见[原FEKO定义](inputs/FEKO_MODEL.md)。NEXT/FEXT为实际加载间隙的模态电压传递比，不是未注明阻抗的S参数。

## 2. 共模完整结果

误差定义为各通道100个复数样本的\(\|H_{pred}-H_{FEKO}\|_2/\|H_{FEKO}\|_2\)。相位误差采用复数比值的主值角差，未删除谷值点。幅差中位数不是最坏误差。

'''+table('CM')+'''
![四板共模幅度](figures/CM_four_boards_amplitude_linear.png)

[共模相位总图](figures/CM_four_boards_phase_linear.png) · [共模对数频率幅度](figures/CM_four_boards_amplitude_log.png) · [共模对数频率相位](figures/CM_four_boards_phase_log.png)

AC/CA的幅差中位数约0.28–0.48dB；复数相对L2约14%–17.5%。这个总响应水平与本例均匀板相近，支持冻结算法继续应用验证。局部最大幅差仍达约5–10dB、相差约23–91°，不能仅凭曲线整体接近称全频精确。GI与DG没有在所有通道上形成统一优劣次序：GI的全带复数误差较小，但某些谷值及相位的最大误差较大。

本次AA是有限铝板参考；此前约4%的动态PEC独立验收是同边界无限PEC参考，两者的物理边界不同，不能将这里的14%解释成同一验收结果被推翻。

## 3. 差模完整结果

'''+table('DM')+'''
![四板差模幅度](figures/DM_four_boards_amplitude_linear.png)

[差模相位总图](figures/DM_four_boards_phase_linear.png) · [差模对数频率幅度](figures/DM_four_boards_amplitude_log.png) · [差模对数频率相位](figures/DM_four_boards_phase_log.png)

单板幅相图：[AA共模](figures/AA_CM_amplitude_phase.png)、[CC共模](figures/CC_CM_amplitude_phase.png)、[AC共模](figures/AC_CM_amplitude_phase.png)、[CA共模](figures/CA_CM_amplitude_phase.png)；[AA差模](figures/AA_DM_amplitude_phase.png)、[CC差模](figures/CC_DM_amplitude_phase.png)、[AC差模](figures/AC_DM_amplitude_phase.png)、[CA差模](figures/CA_DM_amplitude_phase.png)。图均同时保留NEXT/FEXT幅度与相位。

## 4. 材料与顺序效应的独立判断

![FEKO四板直接叠加](figures/FEKO_four_materials.png)

FEKO显示四板主峰/主谷频段相近，差异较集中于低频和谷值/峰值幅度。AC/CA共模FEXT几乎重合，不能据图说材料顺序产生了显著远端效应。

为避免实际激励端电压归一化的变化混入比较，另记录同入射归一化的Scc31/Scc41(以及差模Sdd31/Sdd41)配对变化。全100点中，FEKO的AC−CA共模NEXT增量范数约为CA背景的1.955%；当前DG/GI对这项增量的相对误差分别约94.5%/307.0%。因此总响应接近并不意味着这个细微顺序效应已被准确预测。

FEKO的AC−CA共模FEXT增量仅约背景的0.0094%，两个混合模型的相同归一化FEXT顺序增量近零。这个极小差别尚未做独立配对空间收敛，不把其相对误差百分比解读为可识别的物理效应。所有配对结果和绝对范数保存在[paired_board_changes.csv](paired_board_changes.csv)，未隐藏小分母。

本轮沿用原算法，没有独立提取局部界面网络，也没有验证界面复表面电流。以前均匀CFRP的宽频材料增量未过门槛的结论继续保留，见[先前验证记录](../pec_cfrp_validation_20261125/REPORT.md)。四板总曲线对比不能代替材料/接口机理验收。

## 5. 数值实现与警告审查

端口重构、独立expm组装、增广方程检查全部通过，详见results/summary_compact.json、results/checks.json。网络最大方程残差约3.48×10⁻¹³，选点独立expm端口差约1.58×10⁻¹³，增广混合方程端口差约2.47×10⁻¹³。必要的互易和S奇异值检查保留，未裁剪或修正矩阵；这些数值核对不等于物理精度验收。

冻结的GI铝材料内部np.tanh计算产生334908次重复RuntimeWarning(overflow encountered in tanh)，预测值全部有限；没有隐瞒为“零警告”。服务器另用数学等价的tanh(z)=−expm1(−2z)/(2+expm1(−2z))检查全100点、四板、DM/CM，数值差异与稳定性见results/tanh_audit.json。审查通过，没有改变归档的原预测或物理核。完整警告保存在原始JSON，另有按频点归类记录。

初次脚本的文件编码名称及向量缩放广播错误均修正并保留源/日志，见[执行记录](EXECUTION_NOTE.md)。修复没有变更物理方程。正式计算在服务器完成，本地只进行误差统计、数据重排和绘图。

## 6. 适用范围和交付

本轮复用M2参考，未为AC/CA新增网格收敛，未开展真实CFRP各向异性或接触电阻验证。100个线性频点间距约25.24MHz，1与26.24MHz之间没有其他计算点；对数图只改变坐标，连线不代表新增求解。峰谷位置仅为采样响应，不声称精确定位窄陷波。

新增600个材料网络及6个CC复算检查约21.2s，**不含已经复用的动态PEC矩阵构建、旧无损参考提取或FEKO耗时**，不能据此宣称整个算法的加速比。

建议继续冻结算法进行留出几何预测；当前证据支持总响应的工程近似，不支持“精确预测拼缝回流与材料顺序效应”的表述。

数据：[三方法完整复数响应](comparison_complex_responses.csv)、[全带/分带误差](total_errors.csv)、[逐频幅相误差](pointwise_errors.csv)、[配对材料与顺序变化](paired_board_changes.csv)。原始来源和服务器数值证据为results.zip与results/manifest.json；本地交付核查为verification.json及analysis_manifest.json。
'''
(P/'REPORT.md').write_text(report,encoding='utf8')
print('REPORT.md written')
print(d[(d['mode']=='DM')][['kind','method','channel','relative_complex_L2','max_abs_dB','max_abs_phase_deg']].to_string(index=False))
