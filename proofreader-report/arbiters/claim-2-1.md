# Arbiter Verdict: claim-2-1 · 辅助参考导体

**Mode**: adversarial  
**Verdict**: true_positive  
**Confidence**: high

## Verdict rationale

第 2 页式（8）后的有限距离判断存在证据缺口。固定截面及参考半径时，零净电流下的串联偏移和并联残余的渐近消失均成立。原稿未说明按何种尺度和容差判断 100 m 处的残余在全频段可忽略，现有检查也未证伪这一工程判断。

## Auditor assessment

- **Claim** 零净串联投影不能约束有限距离并联残余。**Upheld?** yes。令 $e=\mathbf1$，$e^TI=0$ 时 $\Delta LI=e(a^TI)$，但有限距离下 $L\succ0$ 给出 $e^TL^{-1}e>0$。
- **Claim** 缺少 100 m 判断依据。**Upheld?** yes。式（6）在 $e^\perp$ 的限制固定且正定，公共方向对角元按 $\ln D$ 增长，交叉块有界。分块求逆得到 $L^{-1}e=O(1/\ln D)$，无法仅凭此极限判定有限距离误差。

**Overall audit quality** 质疑成立。原句指并联残余，未明确承诺端口误差上界。

## Defense assessment

- **Point** 并联残余可用相对谱范数量化。**Upheld?** yes。按脚本截面独立用 QR 构造 $e^\perp$ 的正交基 $Q$，令 $A=L^{-1}$，复核 $A-Q(Q^TLQ)^{-1}Q^T=(Ae)(Ae)^T/(e^TAe)$，相对残差低于 $1.5\times10^{-14}$。式（11）标量因子非零时相对谱范数与频率无关。
- **Point** 重建算例中端口影响较小。**Upheld?** yes。复跑 [距离检查](../counterexamples/claim-2-1-distance.py)，S1、S2 各五频点，100 m 改为 1000 m 的最大幅相变化为 0.00759 dB、0.0473°，改用零净投影模型为 0.0412 dB、0.263°。两种对照均同时改变串、并联处理。

**Overall defense quality** 数值支持一种合理读法。谱范数由辩护方选取，原稿没有规定判据。

## Independent findings

以所有导体同电位的 $e$ 激励，极限并联电流为零，残余占有限距离响应的 100%。这说明相对谱范数不能作为逐激励的相对误差界。该激励与式（24）的带载 CM 不同。

## Unresolved dependencies

| Reference | Likely impact | Direction if retrieved |
|---|---|---|
|作者采用的容差、完整站位及参考距离扫描|可限定有限距离判断的适用范围|未知|

## Flaw classification

- **Flaw type**: proof_gap
- **Flaw type notes**: 渐近结论未给出 100 m 处可接受的误差尺度。
- **Safety impact**: no_safety_impact
- **Safety impact notes**: 未见命题 1 或串扰求解公式因此失效。
- **Quantitative severity**: 独立复核 $\|Y_{100}-Y_\infty\|_2/\|Y_{100}\|_2$，完整截面、板端、S1 缝、S2 缝分别为 0.139%、0.142%、0.863%、1.066%。
- **Affected result type**: claim
- **Severity**: moderate
- **Scope**: isolated
- **Downstream results affected**: 未证实表 IV 或表 VII 的数值有误。

## Recommended actions

1. 保留渐近结论及参考位置，删除 100 m 处的定性保证，或直接报告各截面的并联残余和所用尺度。
2. 若要说明串扰不敏感，用实际站位和全部报告频点给出最大幅相差。

## Problems encountered

原稿未列完整站坐标，脚本采用重建网格。未作外部检索或形式化验证。
