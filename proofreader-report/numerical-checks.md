# 主稿的数值复核与建议改文

对应 [14 页原稿](../dg_seam_pilot_20261126/paper_ieee_temc/main_10page.pdf) · 2026-12-25 · [返回报告](report.md)

本页是基于项目文件的补充检查。Proofreader 的反例环节只看论文与指定材料，故其自选小算例不承担复现原网格的任务。此处另用作者求解器检查原网格，用归档复响应核算幅值、相位和统计口径。没有重跑 FEKO、采集新测量或重新拟合接触参数。

## 1　式 (23) 后的平均电流 · pp.4–5，图 4

对均匀段，$\mathbf I_L=\mathbf I(0)$、$\mathbf I_R=-\mathbf I(\ell)$。原式严格给出两端同向电流的算术平均。由 $\mathbf V'=-\mathbf Z^{\mathrm{lon}}\mathbf I$ 积分可得

$$
\overline J_{x,k}=\frac{\left[(\mathbf Z^{\mathrm{lon}})^{-1}(\mathbf V_L-\mathbf V_R)\right]_k}{\ell\,w_k}.
$$

实际计算先求解 $\mathbf Z^{\mathrm{lon}}\mathbf u=\mathbf V_L-\mathbf V_R$，再提取 $u_k/(\ell w_k)$。这里的 $k$ 要索引该段实际存在的条带，避开信号线分量。不能只用对角元代替矩阵求解。解析式和端点均值仅在若干特殊情形严格一致。

[绘图脚本](../dg_seam_pilot_20261126/paper_ieee_temc/export_10page_figures.py) 第 174–206 行读取 S1 和 M3 的两个复电流数组。[原求解器](../dg_seam_pilot_20261126/campaign_1p5mm_al6061/recompute_all_unified_sk3.py) 第 407–414、634–641 行使用端点平均。用同一组节点电压计算两种重建值，另用状态矩阵指数和每跨 5 点高斯积分复核积分式，最大跨段电流向量相对差 $6.42\times10^{-13}$。

|100 MHz，CM|端点算法与存档复数组相对差|两种算法的面积加权相对差|单跨向量最大相对差|
|---|---:|---:|---:|
|S1，20 站|$1.70\times10^{-13}$|0.01023%|0.01602%|
|M3，23 站|$3.55\times10^{-13}$|0.00952%|0.01495%|

面积加权项为 $\sqrt{\sum_{mk}\ell_m w_k |J^{\rm end}_{mk}-\bar J_{mk}|^2/\sum_{mk}\ell_m w_k |\bar J_{mk}|^2}$。该指标只比较 TC 模型内的两种 $J_x$ 重建。它不衡量相对 FEKO 的误差，也不等于局部峰值误差。端口电压先由式 (22) 解出，修改后处理不反馈至式 (24)–(25)。

保持现有作图数据时，可将原句改为

> We approximate the span-averaged longitudinal surface current density by the trapezoidal rule, $J_{x,k}^{(m)}\approx (I_{L,k}^{(m)}-I_{R,k}^{(m)})/(2w_k)$, with both terminal currents defined into the span.

[汇总](Jx-summary.csv) · [逐跨数值](Jx-spans.csv)

## 2　辅助参考距离 · p.2，式 (8) 后

固定表 III 基准参数，分别用 $D=100,1000,10000$ m 重算五个主算例的 Full TC-DG-MTL。对每个截面，包括跨缝和无导线段，按式 (6) 更新 $L$ 的两个对数距离项并按式 (7) 重算 $C$。材料、网格、激励、端接和横向网络不变。对每个新距离取 5 案例 × 22 频点 × 2 模式 × 2 端口，共 440 个复比值 $H_D/H_{100}$。下表分别给出绝对 dB 变化和折回相位变化的最大值。

|案例|100→1000 m，dB|角度，°|100→10000 m，dB|角度，°|
|---|---:|---:|---:|---:|
|S1|0.00153|0.00579|0.00259|0.00978|
|S2|0.00732|0.04815|0.01236|0.08161|
|M1|0.00158|0.01108|0.00267|0.01874|
|M2|0.00183|0.00518|0.00310|0.00876|
|M3|0.00527|0.02522|0.00889|0.04266|

两组全局极值均出现在 S2、300 MHz、CM NEXT。重算基准与历史同工况响应最大相对复差为 $3.57\times10^{-6}$，对应 M2、0.3 MHz、DM FEXT。这里用重算的 100 m 作为分母，避免混用历史数值。独立反例脚本自行构造余弦网格，不能与这里的原站位逐点互换。

$\mathbf1^T\mathbf I=0$ 时，串联矩阵的变化只产生共同电压梯度。有限距离仍有 $\mathbf1^T C\mathbf1>0$。两种有限距离的对比可以支持给定端口在取样频带内对距离不敏感，不能给出到无限远的严格上界。文章还有 500 MHz 扩展、实验结构和其他几何，本表没有覆盖这些对象。

> Across the 110 case–frequency samples in the five principal four-wire benchmarks, moving the auxiliary reference from 100 m to 10 km changed CM and DM NEXT and FEXT by at most 0.013 dB in magnitude and 0.082° in phase.

[880 条逐点结果](reference-distance.csv) · [独立小例和极限分析](counterexamples/claim-2-1.md)

## 3　表 IV 和图 5 的主要数字 · pp.6–10

按复数比值取 $|20\log_{10}|\eta||$ 和 $|\arg\eta|$ 后等权平均。每个模式各 110 个同频点，S1、S2 读 fig2，M1–M3 读 e6，FEKO 取 dense 文件中 Mesh-1。同名的 AC_edge2 在两个模型文件中有不同站位，按表 III 用 fig2 中的 20 站版本。

|模式、端口|Seg-DG 幅度 / 相位|Full 幅度 / 相位|
|---|---:|---:|
|CM NEXT|14.5521 dB / 26.6086°|0.7275 dB / 1.5511°|
|CM FEXT|14.6487 dB / 23.9299°|0.6000 dB / 0.6685°|
|DM NEXT|6.6277 dB / 5.4529°|0.3682 dB / 2.2457°|
|DM FEXT|8.6498 dB / 14.8504°|0.7807 dB / 2.8186°|

固定桥面积，100 MHz 的 M4 减 M2 得 FEKO −3.22964 dB、Full −3.23866 dB、Seg-DG +4.99314 dB。Full 在 10–300 MHz 八个点的最大幅度差为 0.193243 dB，扩展到 0.3–300 MHz 的 11 点为 0.229520 dB，11 点的相对相位变化最大误差为 3.444°。摘要使用八点限定，成立。图 6 的各向异性曲线按对数频率插值得 5.35129 MHz，与当前稿一致，仍是模型预测。

## 4　表 VI 与跨缝电容 · pp.4、8–9

[算子试验源代码](../dg_seam_pilot_20261126/campaign_1p5mm_al6061/run_peec_topdown_and_harmonics.py) 的横向项共用非延迟核。R1 到 R2 的 CM NEXT 平均绝对差由逐频复数比值算得 0.6322 / 0.5299 dB，R2 到 R3 在两端口的最大幅度变化为 0.02322 dB。这些量支持文中给出的局部化及解析跨段替代结果。它们无法度量忽略横向相位延迟的单项影响。

第 8 页末至第 9 页 “Lumped across-gap sheet capacitance therefore alters CM NEXT by less than 0.08 dB through 300 MHz.” 需把删项范围保留在结论句中。下面用[已存逐层删项结果](../dg_seam_pilot_20261126/verify_gemini_20261217/local_gap.csv)按六个测试频点取最大绝对值，所列幅度与相位均为相对于 R0 的 CM NEXT 变化。

|每岸参与删项的条带行数|跨岸配对数|S1 幅度 / 相位|S2 幅度 / 相位|
|---|---:|---:|---:|
|1|2,304|0.04673 dB / 0.0833°|0.07766 dB / 0.2731°|
|2|9,216|0.08329 dB / 0.1491°|0.16257 dB / 0.5684°|
|4|36,864|0.12992 dB / 0.2358°|0.33055 dB / 1.1389°|
|10，R1gap|230,400|0.25139 dB / 0.4741°|0.81986 dB / 2.8396°|

原文前一句已经区分两种删项。小于 0.08 dB 的数字有依据，仅能指相邻的两行。整板删项包含远端配对，也不能当作局部物理缝隙电容的唯一真值。

> Removing only the mutual capacitances between the two strip rows immediately bordering the seam changed CM NEXT by less than 0.08 dB at the six test frequencies for S1 and S2.

## 5　图 7(c) 的 “within 5%” · pp.9、11

按[图 7 脚本](../dg_seam_pilot_20261126/paper_ieee_temc/export_power_10page.py) 的 400 V、15 ns 上升时间、2.5 MHz、25 个奇次谐波条件，用保存的 $H_{\rm oc}$ 复数响应独立合成一个周期的 4000 个点。对波形绝对值取最大值，计算中不先舍入。

|量|FEKO|Full TC-DG-MTL|相对 FEKO 的绝对误差|
|---|---:|---:|---:|
|完好时峰值|1.244086 V|1.199128 V|3.61%|
|故障时峰值|1.653855 V|1.576486 V|4.68%|
|电压增量 $\Delta V$|0.409769 V|0.377358 V|**7.91%**|
|相对增幅 $\Delta V/V_{\rm intact}$|32.9373%|31.4693%|**4.46%**|

相对增幅相差 1.468 个百分点。原图有 +33.0% 标注，作图脚本先将峰值舍入到 0.001 V 再算百分比，故图中的 33.0% 与不提前舍入时的 32.9% 有末位差异。建议直接写两项增幅，并同步由未舍入数据生成图中标注。

> Opening the bridge increased the peak victim voltage by 32.94% in FEKO and 31.47% in Full TC-DG-MTL, a difference of 1.47 percentage points.

若保留图中 “+33.0%”，可写 “approximately 33% in FEKO and 31.5% in Full TC-DG-MTL”。[重建结果](fig7.csv)

## 6　式 (26)–(27)、表 VII · pp.12–13

从 [E7 存档](../E7_h4_g0p5_revision/) 的 observations、through、Seg、sheet、diag、intra、TC 各 NPZ 读取相同 401 点复数网格。按本版论文将两种拼缝组件依次记为 C2、C3。低频 110 点 $S_{21}$ 反算每条带 0.433713、0.827005 Ω，反向 $S_{12}$ 得 0.566770、0.798819 Ω。C2 差异约 30.7%。该量包含当前模型未分离的影响，不能当作独立测得的接触电阻。

30–300 MHz 的 134 点中，实测 C2 减 C3 的 NEXT 均值为 5.45988 dB，Full 为 6.48189 dB，Self 为 4.92137 dB。Full 在全部 134 点上高估 NEXT 和 FEXT 差值，最小正偏差分别为 0.6941 和 0.9742 dB。Self 的 C2 NEXT 幅度平均误差较小，0.641 对 0.912 dB，但相位平均误差较大，9.214° 对 8.394°。五个模型的 50 个表格误差项见 [checks.txt](checks.txt)，与表 VII 的两位小数一致。这里只核算从归档复响应到统计值的过程。

## 复核入口

在项目根目录运行。第一条汇总已有复数数据，第二条重算图 4、图 7 和参考距离检查。脚本仅读取项目输入，输出位于本报告目录。求解器文件名和数据入口见脚本。环境为 Python 3.11、NumPy 1.24.3、SciPy 1.11.3，反例脚本另用 mpmath。

~~~powershell
python -B proofreader-report/check_claims.py
python -B proofreader-report/recheck.py
~~~

原求解器 recompute_all_unified_sk3.py 的 SHA-256 为 `2a481d6a4b48fd562b65b4a9ef2c78a1fb6e85ff901865e595d87c0b0ae09a56`，tc_dg_mtl.py 为 `5e80816d28d62c42274195295da58f7767a1810ea1bbb50e60079452993e1a2e`。
