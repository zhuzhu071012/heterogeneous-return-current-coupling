# Counterexample Investigation: claim-2-2 · 桥接触阻抗

**Mode** adversarial · scope full · domain none  
**Outcome** no_counterexample（按语境最自然的附加项读法）  
**Confidence** high（元件恒等式），medium（作者对 recover 的预期范围）  
**Budget** 5 min · stopped on budget: no

## Claim restated

p.4 II.D.1，paper.md 第 223 行原句为 “These parallel strip contributions recover $Z_{c,f}$ when the potential is uniform across each end of the bridge, an approximation that omits local current crowding around bolt holes.”

“these ... contributions” 紧接加到式（10）对角线的附加项。原文没有定义跨段端口增量，也没有把该句当成式（27）的推导。以下把两种读法分开。已目读 PDF 第 2–4、6、9、12–13 页对应公式和参数。PDF 文字层丢失上下标层次，图像与提供的转录一致。

## Preconditions

1. 每个被检查的桥至少含一条带，$w_k>0$，$w_f=\sum_{k\in\mathcal B_f}w_k$，均跨同一 $g^{(q)}>0$。无桥及零宽虚缝另处理。
2. 各带用同一 $Z_{c,f}=R_{c,f}+j\omega L_{c,f}$，按 $w_f/w_k$ 分配，$\omega>0$，$R_{c,f}\ge0$。每岸电势各自均匀，两岸之间允许压差。未另加螺栓孔附近的电流拥挤。
3. 仅检验强读法时，跨段采用式（6）–（13）的均匀、正电导、非磁性薄片模型，$L$ 正定，介质无损，信号线为 PEC，$Z$ 可逆，模态完备且无半波极点。此处是局部跨段试验，导线边界条件另行指定，无整体电路激励的主张。
4. 式（27）另假设两条等阻搭接带并联，在匹配的 $50\,\Omega$ 直通中集中串接，$L_c=0$。图 6(b) 的电阻片按材料电导设置直流值。两者各有独立定义。

## Attack surfaces attempted

### Attack surface 1 · 单条、非等宽、极短缝、复数与零接触

- **Source** audit issue 1
- **Hypothesis** 离散带宽或缝长改变附加接触阻抗。
- **Outcome** no_counterexample
- **Details** 记 $g=g^{(q)}$。孤立的附加串联项为 $z_k=g\Delta Z_{c,k}^{\rm lon}=Z_{c,f} w_f/w_k$，故 $\sum_k z_k^{-1}=1/Z_{c,f}$。此式对任意非零复阻抗成立。$Z_{c,f}=0$ 时所有附加项为零，并联值由连续极限得零。脚本以精确分数遍历 1–3 条带，各自相对宽度取 1、2、5、17，$g$ 取 0.5 mm、2 mm、$10^{-10}$ m，共 252 组，检查公因子消去和零值分支。

### Attack surface 2 · 端面各自等势能否保证整段端口的阻抗增量

- **Source** audit issue 1，model-map 的 recover 强读法
- **Hypothesis** $Z_{\rm port}(Z_c)-Z_{\rm port}(0)=Z_c$ 对所有端面等势情形成立。
- **Outcome** counterexample_found（仅针对上述额外命题）
- **Details** 跨段内 $V'=-ZI$，$I'=-YV$。完整压降还含式（10）的其余项，带电流也可沿程变化。即使将接触压降作宽度加权平均，准确关系仍为 $\sum_k(w_k/w_f)\int_0^g\Delta Z_{c,k}^{\rm lon}I_k(x)\,dx=(Z_c/g)\int_0^g\sum_k I_k(x)\,dx$，右侧涉及沿程平均电流。

### Attack surface 3 · 图 6(b) 与式（27）是否要求强读法

- **Source** 独立检查，pp.9、12–13
- **Hypothesis** 文中数值隐含使用了强读法。
- **Outcome** no_counterexample
- **Details** 图 6(b) 给定 $\sigma_B=g/(R_cw_ft_g)$，因此直流片桥 $g/(\sigma_Bw_ft_g)=R_c$，50 和 500 mΩ 均通过精确检查。式（27）将 0.01882、0.03584 dB 分别转为 0.4338163267635、0.8269514209463 Ω，舍入与文中一致，代回匹配直通的传输式也一致。这只检验算式，未识别实物界面电阻。

## Counterexamples found

### 仅针对附加的端口增量命题

采用表 III、S2 中央桥跨段的几何参数。用独立的测试电位激励这一个跨段，比较加接触前后。没有改动材料电导来模拟接触。

|量|测试值|
|---|---|
|$g,w_f,t_g$|2、5、1.5 mm|
|桥中心，条宽|$y=0$，2.5 + 2.5 mm；补充试验 1 + 4 mm|
|铝桥 $\sigma$|24 MS/m|
|线心 $y$，$h$，$r_w=r_0$|−11.1、−8.9、8.9、11.1 mm，4 mm，0.55 mm|
|两岸桥电势，四根线两端电势|左 +0.5 V，右 −0.5 V，线端全为 0 V，相对原文辅助参考|
|频率，$Z_{c,f}$|1、300 MHz，0 与 0.5 Ω|

以两岸压差除以流入左岸的带电流之和定义 $Z_{\rm port}$。反对称的电位使桥两端向内电流相反。下表单位为 Ω。

|各条宽度 (mm)|频率 (MHz)|强读法预测|计算的端口增量|
|---|---:|---:|---:|
|2.5 + 2.5|1|0.5|$0.500000000150-j4.80164\times10^{-9}$|
|2.5 + 2.5|300|0.5|$0.500013194188-j1.45581\times10^{-6}$|
|1 + 4|1|0.5|$0.499994900336+j4.53187\times10^{-5}$|
|1 + 4|300|0.5|$0.507311936792+j0.009912304921$|

等宽时差异很小，非等宽可放大偏差。1 + 4 mm 属额外网格测试。文中已指出片厚与缝长或桥宽接近时存在薄片近似局限。结果只说明模型内部无法保证端口增量恒等，不量化任何实际样品误差。附加项并联值在上述每个算例仍为 0.5 Ω。

|原文条件或边界|验证方式|
|---|---|
|带宽与接触参数、端面等势|按前提 1–2 直接构造。零接触保留片阻抗。零宽虚缝不代入分母。|
|正定、模态与传播|对 $L$ 检查正特征值。令 $D=\operatorname{diag}(1/w_1,1/w_2,0,0,0,0)$，对实对称 $L^{-1/2}DL^{-1/2}$ 正交分解可得完整模态。核对 $ZYT=T\operatorname{diag}(\gamma^2)$，$\det Z\ne0$，$0<|\gamma_i g|<1$。|
|端口符号、数值误差|55 位十进制精度，式（12）–（13）与独立一阶状态矩阵指数求解的左端电流向量差范数小于 $10^{-42}$ A，同时验证右端方向。|
|未定义的线端状态|钳零是为测试强读法而选的边界。原文未定义这种端口试验。它不复现整机的 50 Ω 激励。|

**Script** 从项目根目录运行 `python -B proofreader-report/counterexamples/claim-2-2-contact.py`，依赖 mpmath。

## Conclusion

附加接触项并联归一化成立。强读法有条件反例，无法据此否定原文按语境所指的元件关系，也不推翻式（27）。

## Recommended next step

建议将原句限定为 “For equipotential bridge ends, the added series impedances considered in isolation combine in parallel to give $Z_{c,f}$.” 保留式（27）的等阻、匹配解释即可。

## Problems encountered

初版脚本用 $10^{-4}$ 当作远离模态极点的下限，误将作者的数值展开切换阈值用作有效性条件。已改为检查极点及可逆性，使用高精度解析函数重跑通过。无额外形式化文件。未获取原始扫频数据，未重算式（26）的中位数。
