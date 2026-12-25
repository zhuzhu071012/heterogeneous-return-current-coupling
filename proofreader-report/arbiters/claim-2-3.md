# Arbiter Verdict: claim-2-3 · 式 (23) 后的纵向面电流

**Mode**: adversarial  
**Verdict**: true_positive  
**Confidence**: high

## Verdict rationale

成立的问题限于 “span-averaged” 未区分端点均值和沿段积分均值。已核对 PDF 第 4 页右栏末及第 5 页续句，按向内约定，原式确为 $[I_k(0)+I_k(\ell_m)]/(2w_k)$，符号正确。对均匀段积分 $\mathbf V'=-\mathbf Z\mathbf I$，严格平均为 $[\mathbf Z^{-1}(\mathbf V_L-\mathbf V_R)]_k/(\ell_m w_k)$，两者一般不同。原文没有明称精确，故只判为轻微表述问题。

## Auditor assessment

- **Claim** 端点平均通常不等于积分平均。**Upheld?** yes。由式 (12)–(13)，非零均值单模的两者之比为 $(z/2)\coth(z/2)=1+z^2/12+O(z^4)$，$z=\gamma\ell_m$。
- **Claim** 严重推导缺陷。**Upheld?** no。此处是求解后的电流重建，未见传播或端口解依赖该均值。
- **Overall audit quality** 数学判断准确，严重性高估。

## Defense assessment

- **Point** 原式可定义离散代表值。**Upheld?** yes。它精确平均了两端电流的线性插值，但文中未声明采用这种插值。
- **Point** 反例不能给出原图误差。**Upheld?** yes。复跑指定脚本通过。正电导、可逆串联矩阵、无极点、向内方向和四线端接均符合局部检验。自选 S2 粗网格可检验一般等式，图 4 却用 S1 和 M3。
- **Overall defense quality** 正确限定了问题和影响范围，仍需澄清平均方式。

## Independent findings

脚本两次计算串扰复用同一节点解，只能检查后处理未改写解。端口结果独立于重建量的依据是式 (22)–(25) 及端口电压定义。

## Unresolved dependencies

无影响本裁决的外部依赖。缺少图 4 原网格的逐段复电压与绘图程序，无法量化该图的差异。

## Flaw classification

- **Flaw type**: notation_ambiguity
- **Flaw type notes**: 端点梯形近似未标明。
- **Safety impact**: no_safety_impact
- **Safety impact notes**: 不影响节点 KCL、端口串扰或命题 1 的功率积分。
- **Quantitative severity**: 100 MHz 下 S2 粗网格 99 mm 铝段的复相对差为 0.360151%，相位差为 $+0.000648^\circ$。2 mm 桥段复相对差为 0.00014673%。均非原图误差界。
- **Affected result type**: definition
- **Severity**: minor
- **Scope**: isolated
- **Downstream results affected**: 仅需核查图 4 和 III.B 中实际用到该重建量的比较。

## Recommended actions

保留算法时改为 “We approximate the span average of the longitudinal surface current density by the trapezoidal rule.” 若改用严格平均，先解 $\mathbf Z\mathbf u=\mathbf V_L-\mathbf V_R$，取 $u_k/(\ell_m w_k)$ 并复核相关图表。

## Problems encountered

指定反例脚本复跑通过。未做形式化或外部检索。
