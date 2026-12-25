# Counterexample Investigation · claim-2-1 · 辅助参考导体

**Mode** adversarial · **Outcome** inconclusive · **Confidence** high（限于无法裁定有限距离断言） · **Budget** 5 minutes · stopped on budget no

## Claim restated

PDF 第 2 页 II.B.1 式（8）后原文，数学符号按版面恢复。已对读第 2–6 页公式、参数与转录，未见影响判定的差异。

> Changing the auxiliary reference adds a matrix of the form $\mathbf a\mathbf1^T+\mathbf1\mathbf a^T+c\mathbf1\mathbf1^T$ to $\mathbf L^{\mathrm{lon}}_x$. For zero net current ($\mathbf1^T\mathbf I=0$), this shifts only the common series voltage offset. Because $\mathbf C^{\mathrm{lon}}_x$ and $\mathbf G^{\mathrm{lon}}_x$ invert $\mathbf L^{\mathrm{lon}}_x$ directly, residual shunt coupling to the auxiliary reference vanishes asymptotically as $D_{i0}\to\infty$ and is negligible at $D_{i0}=100$ m across our frequency range.

## Preconditions

1. 固定截面、固定半径 $r_0=r_w$，参考位于 $(0,-D)$。各实际距离按 $D_{i0}=\sqrt{y_i^2+(D+z_i)^2}$ 计算。式（6）中自项与互项均保持原定义。
2. 串联偏移结论要求 $\mathbf1^TI=0$。文中没有要求原有限距离系统各截面均满足此约束。
3. 同质非磁介质，固定正频率，式（7）–（8）取逆，$L$ 实对称正定。空气算例取 $\varepsilon'_r=1,\sigma_{d,\mathrm{eff}}=0$。渐近论证还要求材料系数有界。
4. 端口检查取第 III 节 S1/S2、表 III 默认尺寸和电导，48 条等宽、4 根无损线、20 站、2 mm 缝和 5 mm 铝桥、零附加接触阻抗。薄片近似和无延迟横向网络按文中假设，50 Ω 端接，式（24）–（25）纯模激励。模态分解、非极点、可解性和分母条件只作数值检查。

## Attack surfaces attempted

### 1 · 零净电流下串联电压偏移

- **Source** audit issue 1 · **Outcome** no_counterexample
- 令 $e=\mathbf1$。直接相乘得 $\Delta LI=e(a^TI)$，任取 $Q^Te=0$ 均有 $Q^T\Delta LQ=0$。该证明确切成立，脚本另在四个距离核对投影。它没有约束 $e^TCV$。

### 2 · 共向残余的极限与 100 m 数值

- **Source** audit issue 1 · **Outcome** 极限 no_counterexample，有限距离 inconclusive
- 在正交基 $[e/\sqrt n,Q]$ 下记 $L=\left[\begin{smallmatrix}a_D&b_D^T\\b_D&B\end{smallmatrix}\right]$。式（6）给出 $B$ 不变且正定，$b_D$ 有界，$a_D=(n\mu_0/\pi)\ln(D/1\,\mathrm m)+O(1)$。故 $e^TL^{-1}e=n/(a_D-b_D^TB^{-1}b_D)$，$L^{-1}e=O(1/\ln D)$。有限距离下正定性保证前者严格为正。式（8）同理，空气算例 $G=0$。
- 60 位精度小例子取一条宽 5 mm 的带条及正上方 4 mm 处半径 0.55 mm 的单线。在 100 m 处 $e^TCe=2.42024$ pF/m，零净回路电容 $\mu_0\varepsilon_0/(p^TLp)=16.46780$ pF/m，$p=(1,-1)^T$。两项对应不同激励，不能以其比值表示端口误差。
- 表 III 四线完整截面在 $D=100,1000,10^6,10^{30}$ m 时 $e^TCe$ 依次为 2.75097、2.24071、1.43963、0.37295 pF/m。100 m、300 MHz 时总共向容纳为 5.18546 mS/m。这里所有导体同电位，区别于式（24）的线对相对本地回流板的 CM。

### 3 · 实际端接是否抑制共向项

- **Source** audit issue 1 · **Outcome** inconclusive
- 独立实现式（6）–（13）、（17）–（25），完整 940 支路和 1036 节点。横向矩形积分用 $1/R$ 的双轴二重原函数在边界作差。线端至左岸取 $x_k=20+99\sin(k\pi/16)$ mm，$k=0,\ldots,8$，右侧对称，外加两板端。S1 在 100 MHz 的 CM 桥左端总电流为 3.776、2.292 mA，文中第 III.B 节为 3.790、2.291 mA。站坐标未给全，结果仅作独立敏感度检查。
- 两例各在 0.3、1、10、100、300 MHz 计算 CM/DM 的 NEXT/FEXT，比较同频带载电压比的绝对 dB 差与折回相角差。下表为这 40 个量中的最大值，均发生在 S2、300 MHz 的 CM NEXT。

|相对 100 m 的对照|最大幅度变化|最大相位变化|
|---|---:|---:|
|1000 m|0.007593 dB|0.04733°|
|零净电流投影模型|0.041224 dB|0.26281°|

|语义、边界|脚本处理|
|---|---|
|有限距离|保留所有电位及逆矩阵中的共向分量，改变 $D$ 时同时更新串、并联项|
|投影对照|每跨段选共同桥条为锚，以 $P$ 的列 $e_i-e_{\rm anchor}$ 表示零净电流，使用 $P^TLP$、$P^TZ_{\rm sheet}P$ 及投影后电感的逆，再映回节点。每站固定一个电位。该对照不单独分离并联项|
|极点、奇异、零分母|正定分解、零模数量、非极点、线性求解、KCL 相对残差与端口非零逐项检查，失败即中止|
|“negligible”|未给阈值，不作通过或失败判定|

## Counterexamples found

无可确认的反例。脚本 [claim-2-1-distance.py](claim-2-1-distance.py) 已运行。从项目根目录执行 python -B proofreader-report/counterexamples/claim-2-1-distance.py。

## Conclusion

串联投影和固定截面的并联极限成立。有限参考的残余衰减较慢，所测端口变化较小，不能据此设定作者的容差或覆盖全部工况。

## Recommended next step

请作者说明所指量及容差，按实际站位与全部频点报告参考距离变化时各端口最大幅相差。若只需解析结论，保留极限并删除 100 m 的定性保证。

## Model map additions

对所有导体同时施加单位电压得到的总对参考电容与带载 CM 端口比应分列。极限模型的共向自由度必须先固定或消去。

## Problems encountered

没有原始站坐标表和判定容差，未复现所有频点或作者代码。首次投影测试误将去掉一个自由度后的无损模态数仍取四，已按矩阵秩改为三并加断言复跑，上表只取修正后的数值。未使用外部模型或形式化库。
