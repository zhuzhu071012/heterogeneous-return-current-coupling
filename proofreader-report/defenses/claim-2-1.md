# Defense: claim-2-1 · 辅助参考导体（p.2，式 8 后）

**Mode**: adversarial  
**Defense verdict**: partially_defended  
**Confidence**: high

## Claimed issue (audit's summary)

审计认可串联投影和并联极限，质疑“is negligible at … 100 m across our frequency range”缺乏指标和容差。

## Precondition analysis

- **固定截面、固定参考半径、均匀介质**：满足。按 p.2 取参考位置 $(0,-D)$，各 $D_{i0}$ 取实际距离。表 III 默认 S1/S2 在空气中，$G=0$。
- **正定性**：所测截面满足。沿用命题 1 的正定条件即可保证差向块可逆。
- **零净电流**：仅串联结论明示此条件。浮置端接不能保证有限距离下每个截面均满足它。

## Missing context

| Reference | Why it matters | Likely impact | Retrieval priority |
|---|---|---|---|
|作者的参考距离扫描及原定容差（文中无链接）|确定“可忽略”的判据与覆盖范围|unknown|高|

## Formula and terminology checks

- 审计公式正确，PDF 原页与转录一致。令 $e=\mathbf1$，则 $e^TI=0$ 时 $\Delta LI=e(a^TI)$。
- 审计区分了并联残余和串扰。原句的主语是 “residual shunt coupling”，没有承诺所有端口误差的上界。

## Counterexample analysis

- **总电容**：数值有效，不能证伪原句。$e^TCe=2.751$ pF/m 对应所有导体相对辅助参考同电位，式（24）的 CM 取线对相对本地抽头的电压。
- **端口对照**：复跑指定脚本，S1/S2 各五频点，100 m 改为 1000 m 的最大变化为 0.00759 dB、0.0473°，与零净投影模型比较为 0.0412 dB、0.263°。两组均同时改变串、并联处理，站位为重建值。未发现确定反例。

## Strongest defense argument

可直接量化并联算子。记 $L=L_x^{\mathrm{lon}}(D)$，$Q$ 为 $e^\perp$ 的正交基，$A=L^{-1}$。分块求逆给出
$$
A-Q(Q^TLQ)^{-1}Q^T=\frac{(Ae)(Ae)^T}{e^TAe}.
$$
式（6）使 $Q^TLQ$ 恒定，公共方向的对角元按 $\ln(D/1\,\mathrm m)$ 增长，交叉块有界，故右端按对数倒数趋零。式（7）–（8）、（11）中 $Y$ 为 $A$ 的标量倍数，因而只要该倍数非零，$\|Y_D-Y_\infty\|_2/\|Y_D\|_2$ 与频率无关。用指定脚本的 line(100) 取各活动导体主子阵独立计算，该比值在完整 52 导体、48 条板端、S1 缝、S2 缝分别为 **0.139%、0.142%、0.863%、1.066%**。这是可支持原句的一个具体读法，指标由本次辩护选取。它不控制每个激励下的相对误差，特别是 $Y_\infty e=0$。

## Acknowledged flaws (if any)

**Flaw type**: proof_gap · **Severity**: moderate · **Safety impact**: 未见命题 1 或求解公式失效。**Notes**: 100 m 处“可忽略”的定量依据缺失，尚无证据判为错误。

## Recommended actions

保留极限，删除定性保证，或明确报告上述矩阵范数和适用截面。若意指串扰，另以实际站位给出全组频点的最大幅相差。

## Problems encountered

未提供完整站坐标与容差。按要求未联网、未形式化。
