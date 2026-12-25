# 100 m 辅助参考的影响需要给出量化范围

Proofreader 2.0 · Codex · 2026-12-25 · 中等 · 论证缺口 · [原稿](../../dg_seam_pilot_20261126/paper_ieee_temc/main_10page.pdf) p.2，II.B.1 式 (8) 后 · 源文件 L112

原文写道 “residual shunt coupling to the auxiliary reference vanishes asymptotically … and is negligible at … 100 m across our frequency range.” 渐近结论成立。有限距离部分没有给出比较量、误差尺度或适用频点。现有数值支持保留 100 m 这一选择。

## 渐近结论可以怎样证明

记 $e=\mathbf1$，$A=L^{-1}$，令 $Q$ 列正交归一且张成 $e^\perp$。式 (6) 中改变参考位置，只给 $L$ 增加 $ae^T+ea^T+cee^T$。因此当 $e^TI=0$ 时串联变化为 $e(a^TI)$，且 $Q^TLQ$ 与参考位置无关。分块求逆得

$$
 A-Q(Q^TLQ)^{-1}Q^T=\frac{(Ae)(Ae)^T}{e^TAe}.
$$

固定截面与参考半径，公共方向二次型随 $\ln D$ 增长，交叉块有界，故差值按 $1/\ln D$ 的量级趋零。对式 (7)–(8) 乘回标量即可。该收敛速度和有限距离上的误差容限分属不同问题。

## 辩护与裁决

[独立辩护](../defenses/claim-2-1.md)选取并联导纳算子的相对谱范数。100 m 的完整截面、无信号线板端、S1 与 S2 缝截面相对残余分别约 0.139%、0.142%、0.863%、1.066%。谱范数比不能保证每个激励的相对误差，也不能直接换算成 NEXT。[裁决](../arbiters/claim-2-1.md)判为 true_positive，确认的是支撑不足。未得到证明 100 m 工程选择失效的反例。

## 最小改法

可删除 “and is negligible …” 并保留渐近结论。若要增加与全文输出量直接相关的依据，可用下面两句替换原末句。

> For a fixed cross section and reference radius, the residual shunt coupling to the auxiliary reference vanishes as the reference distance tends to infinity. Across the 110 case–frequency samples in the five principal four-wire benchmarks, moving the auxiliary reference from 100 m to 10 km changed CM and DM NEXT and FEXT by at most 0.013 dB in magnitude and 0.082° in phase.

第二句来自[原网格补算](../numerical-checks.md)，保守向上取整。最大变化在 S2、300 MHz、CM NEXT。仅适用于上述算例、频点与两种有限参考距离。没有核验 500 MHz 扩展组、其他几何或无穷远误差上界。

[初审](../audits/claim-2-1.md) · [独立反例搜索](../counterexamples/claim-2-1.md) · [逐点数据](../reference-distance.csv) · [总报告](../report.md)
