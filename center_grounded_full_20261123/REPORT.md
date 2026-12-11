# 双50Ω共同点接地：FEKO / DG-MTL / GI-MTL 完整重算

2026-11-23。**已完成，未拟合参数。差模主趋势能跟随，但GHz陷波仍偏移；共模峰谷明显未吻合。不能将当前偏差直接归因于材料拼接，也不能宣称两种MTL已完成该结构的宽频精度验证。**

## 本轮范围与输入

1 MHz–2.5 GHz，100个等间隔频点；AA=全铝、CC=全CFRP、AC=铝→CFRP、CA=CFRP→铝，材料顺序沿主扰近端到远端。两对四根200 mm PEC主线，板240×120 mm，离板4 mm。CFRP采用σ=16500 S/m的等效各向同性导电模型，铝σ=3.5×10⁷ S/m；厚度参数1.3 mm，FEKO为SK3表面模型。理想拼接，不含独立界面接触阻抗。

四个端部各为两个1.1 mm、半径55 μm的50 Ω加载臂汇入N，再经4 mm竖直导线接到板面共享网格顶点。DM=(-0.5,+0.5)V；CM=(+0.5,+0.5)V。旧悬浮100 Ω端接的结果未混入。理想差模/共模电阻为100/25 Ω，不代表宽频实际模式匹配。

所有新全波、MTL和电感计算均在授权服务器完成。本地只做后处理。FEKO主扫400个板材—频率直接解，每个解计算两个独立源基向量，再精确线性重构DM/CM；不是频率插值。另做4个板+线网格对照及2个主线分段对照。MTL同时保存原截面+理想端部、原截面+几何电感端部，未拟合LC、材料、延时或端部参数。

主图采用几何电感端部。该端部矩阵为未拟合的均匀电流/软化Neumann核/PEC镜像工程近似，遗漏端部电容、迟滞及完整主线—端部耦合，不能写成已验证的精确端部提取。数学、端口与DG/GI板面近似见[MODEL.md](<E:/Document_E/我的论文/Heterogeneous Material Interface Return-Current Coupling/center_grounded_full_20261123/MODEL.md>)，输入冻结见[PROTOCOL.md](<E:/Document_E/我的论文/Heterogeneous Material Interface Return-Current Coupling/center_grounded_full_20261123/PROTOCOL.md>)。

## 完整图与复数数据

每张模式图均含四种板材，左列NEXT、右列FEXT。相位按相同复数电压比计算。100个直接采样点用直线连接显示，不以平滑曲线代替原生解。

| 路径 | 幅值 | 相位 |
|---|---|---|
| DM→DM | [PNG](<E:/Document_E/我的论文/Heterogeneous Material Interface Return-Current Coupling/center_grounded_full_20261123/figures/DM_to_DM_magnitude.png>) / [PDF](<E:/Document_E/我的论文/Heterogeneous Material Interface Return-Current Coupling/center_grounded_full_20261123/figures/DM_to_DM_magnitude.pdf>) | [PNG](<E:/Document_E/我的论文/Heterogeneous Material Interface Return-Current Coupling/center_grounded_full_20261123/figures/DM_to_DM_phase.png>) / [PDF](<E:/Document_E/我的论文/Heterogeneous Material Interface Return-Current Coupling/center_grounded_full_20261123/figures/DM_to_DM_phase.pdf>) |
| DM→CM | [PNG](<E:/Document_E/我的论文/Heterogeneous Material Interface Return-Current Coupling/center_grounded_full_20261123/figures/DM_to_CM_magnitude.png>) / [PDF](<E:/Document_E/我的论文/Heterogeneous Material Interface Return-Current Coupling/center_grounded_full_20261123/figures/DM_to_CM_magnitude.pdf>) | [PNG](<E:/Document_E/我的论文/Heterogeneous Material Interface Return-Current Coupling/center_grounded_full_20261123/figures/DM_to_CM_phase.png>) / [PDF](<E:/Document_E/我的论文/Heterogeneous Material Interface Return-Current Coupling/center_grounded_full_20261123/figures/DM_to_CM_phase.pdf>) |
| CM→DM | [PNG](<E:/Document_E/我的论文/Heterogeneous Material Interface Return-Current Coupling/center_grounded_full_20261123/figures/CM_to_DM_magnitude.png>) / [PDF](<E:/Document_E/我的论文/Heterogeneous Material Interface Return-Current Coupling/center_grounded_full_20261123/figures/CM_to_DM_magnitude.pdf>) | [PNG](<E:/Document_E/我的论文/Heterogeneous Material Interface Return-Current Coupling/center_grounded_full_20261123/figures/CM_to_DM_phase.png>) / [PDF](<E:/Document_E/我的论文/Heterogeneous Material Interface Return-Current Coupling/center_grounded_full_20261123/figures/CM_to_DM_phase.pdf>) |
| CM→CM | [PNG](<E:/Document_E/我的论文/Heterogeneous Material Interface Return-Current Coupling/center_grounded_full_20261123/figures/CM_to_CM_magnitude.png>) / [PDF](<E:/Document_E/我的论文/Heterogeneous Material Interface Return-Current Coupling/center_grounded_full_20261123/figures/CM_to_CM_magnitude.pdf>) | [PNG](<E:/Document_E/我的论文/Heterogeneous Material Interface Return-Current Coupling/center_grounded_full_20261123/figures/CM_to_CM_phase.png>) / [PDF](<E:/Document_E/我的论文/Heterogeneous Material Interface Return-Current Coupling/center_grounded_full_20261123/figures/CM_to_CM_phase.pdf>) |



![四板材同模总览](<E:/Document_E/我的论文/Heterogeneous Material Interface Return-Current Coupling/center_grounded_full_20261123/figures/same_mode_overview.png>)

[同模相位总览](<E:/Document_E/我的论文/Heterogeneous Material Interface Return-Current Coupling/center_grounded_full_20261123/figures/same_mode_overview_phase.png>)；[仅FEKO板材比较](<E:/Document_E/我的论文/Heterogeneous Material Interface Return-Current Coupling/center_grounded_full_20261123/figures/FEKO_material_comparison.png>)；[全铝端部电感控制](<E:/Document_E/我的论文/Heterogeneous Material Interface Return-Current Coupling/center_grounded_full_20261123/figures/AA_endpoint_control.png>)；[差模输入阻抗](<E:/Document_E/我的论文/Heterogeneous Material Interface Return-Current Coupling/center_grounded_full_20261123/figures/DM_input_impedance.png>)；[共模输入阻抗](<E:/Document_E/我的论文/Heterogeneous Material Interface Return-Current Coupling/center_grounded_full_20261123/figures/CM_input_impedance.png>)。

[完整三方法复数CSV](<E:/Document_E/我的论文/Heterogeneous Material Interface Return-Current Coupling/center_grounded_full_20261123/comparison_complex.csv>)共2400行（含两种输入模式）；每行同时保留差模/共模输出。另有[误差表](<E:/Document_E/我的论文/Heterogeneous Material Interface Return-Current Coupling/center_grounded_full_20261123/error_summary.csv>)、[板材差异](<E:/Document_E/我的论文/Heterogeneous Material Interface Return-Current Coupling/center_grounded_full_20261123/material_changes.csv>)、[采样极小值](<E:/Document_E/我的论文/Heterogeneous Material Interface Return-Current Coupling/center_grounded_full_20261123/sampled_minima.csv>)、[网格变化](<E:/Document_E/我的论文/Heterogeneous Material Interface Return-Current Coupling/center_grounded_full_20261123/mesh_changes.csv>)、[主线分段变化](<E:/Document_E/我的论文/Heterogeneous Material Interface Return-Current Coupling/center_grounded_full_20261123/wire_changes.csv>)。

## 幅相与复数误差：先看均匀全铝

下表使用全频100点，不删陷波。幅值/相位栏为绝对误差中位数，相位误差按复比的主值角度计算。复数相对L2=||H_MTL−H_FEKO||₂/||H_FEKO||₂，未用幅值替代复数。完整误差表同时保留最大值及弱响应阈值统计。

| 模式 | 量 | 方法 | 幅差中位数 dB | 相差中位数 ° | 复数相对L2 |
|---|---|---|---:|---:|---:|
| DM→DM | NEXT | DG-MTL | 2.37 | 2.79 | 0.355 |
| DM→DM | NEXT | GI-MTL | 1.36 | 2.71 | 0.296 |
| DM→DM | FEXT | DG-MTL | 1.53 | 3.68 | 0.346 |
| DM→DM | FEXT | GI-MTL | 1.35 | 3.75 | 0.326 |
| CM→CM | NEXT | DG-MTL | 3.13 | 15.15 | 0.915 |
| CM→CM | NEXT | GI-MTL | 3.13 | 22.80 | 1.020 |
| CM→CM | FEXT | DG-MTL | 2.67 | 2.73 | 0.916 |
| CM→CM | FEXT | GI-MTL | 2.77 | 3.17 | 1.018 |



差模趋势较接近，不等于陷波准确：全铝DD-NEXT在0.6–0.85 GHz窗口内的采样极小值为FEKO 783.52 MHz、DG/GI 758.27 MHz；DD-FEXT为808.76 MHz、DG 758.27 MHz、GI 783.52 MHz。

共模差异更严重：同一窗口CM→CM NEXT为FEKO 758.27 MHz、DG/GI 682.55 MHz；CM→CM FEXT为FEKO 758.27 MHz、DG 682.55 MHz、GI 657.30 MHz。这里只报告100点网格上的极小值，频率步长25.2424 MHz，未通过局部加密精确定位连续陷波。

几何端部电感对差模有实质改善，例如全铝GI的DD-FEXT复数相对L2由理想端部0.655降为0.326，相位误差中位数由21.46°降为3.75°。但它不普遍改善所有指标：全铝GI的CM→CM FEXT复数相对L2由0.997变为1.018，虽其幅差中位数减小。因此不能用局部幅值改善宣布共模修复。

均匀全铝就有上述差异，界面不是这些差异的必要条件。有限板二维回流/辐射、板面点接地与横向电流闭合、截面近似、端部电容及动态耦合都是待分离的贡献；本轮未唯一确定主因。

## 板材拼接是否影响结果

以FEKO自身作板材控制：

| 板材相对AA | 模式 | 量 | 全频绝对dB差中位数 | 最大dB差 | 最大差所在 MHz |
|---|---|---|---:|---:|---:|
| AC / AA | DM→DM | NEXT | 0.169 | 5.02 | 1566.03 |
| AC / AA | DM→DM | FEXT | 0.518 | 7.96 | 808.76 |
| AC / AA | CM→CM | NEXT | 0.313 | 7.00 | 1.00 |
| AC / AA | CM→CM | FEXT | 0.234 | 10.14 | 758.27 |



**大部分频点的同模板材差异较小，低频和抵消谷附近可以明显。** 例如1 MHz时AC相对AA的CM→CM NEXT/FEXT约提高7.00/7.58 dB；但这是改变半块板材后的总差异，不能单独称为界面局部回流效应。谷附近的数dB差也可能对应很小的绝对复数变化，需结合完整复数表和电流分布。当前没有提取界面独立网络，也没有用本轮端口曲线证明其必要性。

## 验证证据与边界

- 404个主campaign全波解全部正常退出、0个原生警告；另2个主线控制也正常退出、0警告。基向量1 MHz核对八端口电压最大绝对差2.10×10⁻¹⁶ V。

- 四个较细网格控制：AA/AC各在1.237879/2.5 GHz，将板网格由4×2 mm改为2×2 mm、主线64改96段。四条NEXT/FEXT模态通道最大幅值变化0.191 dB、最大相位变化1.231°。只代表这些点，不等于全频接触区收敛。

- 全铝657.303/733.030 MHz单独主线64→96段控制，所有已输出NEXT/FEXT模态通道最大变化0.072 dB、0.492°。这两点单独主线分段不足以解释主要共模偏差。

- MTL最大方程相对残差3.012e-12；两种数值实现最大端口相对差2.356e-13；3200行MTL数据全部有限。GI tanh溢出提示保留并审计，400200个核函数采样与稳定等价式相对差<9.2×10⁻¹⁶，未改参数或结果。

- 原生404份输出均核对到4个线—面连接点。两列S子矩阵的最大必要功率特征值0.999996442<1；仅有S12/S21可直接核对的互易绝对缺口最大3.728e-05，并非精确为零。未计算其余六列，不能据此声称完整8端口S已无源、互易验收。弱转换通道应保留这一限制。

- 下载归档3340项哈希全部通过。[verification.json](<E:/Document_E/我的论文/Heterogeneous Material Interface Return-Current Coupling/center_grounded_full_20261123/verification.json>)、[原生连接/部分S检查](<E:/Document_E/我的论文/Heterogeneous Material Interface Return-Current Coupling/center_grounded_full_20261123/native_port_checks.csv>)、[原始归档](<E:/Document_E/我的论文/Heterogeneous Material Interface Return-Current Coupling/center_grounded_full_20261123/results.zip>)。服务器新目录F:/CodexResearch/heterogeneous_center_grounded_full_20261123，全部本轮求解已结束，无待运行项。



本轮结论：新拓扑的差模可用于趋势和初步量级估计，共模宽频精度仍未通过。下一步应先在全铝控制中分离基础端部/有限板回流误差，再判断材料界面网络是否提供额外价值；不宜直接在当前差异上拟合一个界面阻抗。