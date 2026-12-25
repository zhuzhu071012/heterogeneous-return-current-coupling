# Counterexample Investigation: claim-3-1 · 横向延迟的可辨识性

**Mode**: adversarial · short  
**Outcome**: inconclusive  
**Confidence**: high（针对设计缺口）  
**Budget**: 5 minutes · stopped on budget: no

## Claim restated

第 4 页 II.C.1 写道 “We further assume electrically small transverse dimensions and neglect phase retardation in the transverse partial inductance. Section III quantifies each of these approximations against a nonretarded 3-D surface PEEC baseline.”

按相邻两句的自然读法，“each”包括忽略横向部分电感中的相位延迟。若仅指前文的电容和纵向电感局部化，则表 VI 有相应的顺序对照。此次仅检验较宽读法。

## Preconditions

1. 固定表 VI 的同一算例（S1 或 S2）、频率（1、10、30、100、200、300 MHz）、共模激励和 NEXT 端口定义。第 3 列为 NEXT 和 FEXT 的最大幅度差，不能作为单独的 NEXT 相位观测。
2. 第 4 页式 (19) 对面元上的 $1/R$ 取双重面积平均。第 5 页 II.D.2 明示 R0 使用同一节点网格，共享 $L_y$、片阻抗、端接及端口电压定义。
3. 识别单独的延迟效应需要在其余设置和 $L_y$ 的保留位置不变时比较有、无延迟的核，或提供独立分解依据。正文未给出这样的分解。此检查不假定各项误差线性相加。

## Attack surfaces attempted

### Attack surface 1: 表 VI 是否存在匹配对照

- **Source**: audit claim-3-1，II.C.1、II.D.2、III.A.6，pp.4–5、8–9。
- **Hypothesis**: R4a–c 或其他阶段间的差异能否独立量化忽略横向延迟的影响。
- **Outcome**: inconclusive
- **Details**: 用离散类别逐项匹配表 VI 的 8 个阶段，每组枚举 28 种无序行对。12 组共 336 种候选配对中，仅改变延迟的有 0 种，仅改变 $L_y$ 保留范围的有 72 种。计数指设计上可能组成的配对，表格仅给汇总统计。

|原文阶段与基准|脚本中的差异|可判断的内容|
|---|---|---|
|R0 → R1gap 或 R1|电容处理|跨岸电容删项或局部化|
|R1 → R2 → R3|依次改变纵向电感和跨段求解|前一步条件下的纵向变化|
|R0 → R4a、R4b、R4c|分别保留同岸、同站、对角项|无延迟核下的删项敏感性|
|vs. MoM|外部参考，未当作同网格的第 9 个阶段|含离散和其他算子差异的总偏差|

## Counterexamples found

无物理反例。全部阶段的延迟标志均相同，增加频点也没有在相同频率下改变这项设置。脚本末尾构造的单项切换仅用于检验匹配规则，未计入表格。

## Conclusion

表 VI 无法单独识别忽略横向延迟所造成的误差。即使第 4 列相位差非零，也只说明其他算子变化能改变端口相位。横向延迟的实际影响大小及方向仍未知。

## Recommended next step

建议将第 4 页末句改为 “Section III quantifies the effects of localizing the scalar potential and longitudinal inductance relative to a nonretarded 3-D surface PEEC baseline. The effect of neglecting retardation in the transverse partial inductance is not isolated.” 若保留原量化主张，可另做同网格、同端接、仅切换横向核的受控敏感性试验，逐频报告复数 NEXT 比值的幅相变化。

## Problems encountered

所涉公式和表 VI 与原页图像一致。未重跑电磁求解器。复核命令为 `python -B proofreader-report/counterexamples/claim-3-1-design.py`，仅使用 Python 标准库及 [paper.md](../paper.md)。
