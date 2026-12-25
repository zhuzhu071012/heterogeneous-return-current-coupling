# Arbiter Verdict: claim-3-1 · 横向延迟是否已单独量化

**Mode**: adversarial  
**Verdict**: true_positive  
**Confidence**: high

## Verdict rationale
第 4 页先将两项局部化合称为 “an approximation”，再说忽略横向部分电感的相位延迟。紧随其后的 “each of these approximations” 按自然读法包含后者，超出了表 VI 的证据范围。第 5 页明确 R0 与主模型共用式 (19) 的无延迟横向核，故该问题只涉及验证范围的表述。

## Auditor assessment
- **Claim** 表 VI 未分离横向延迟。**Upheld?** yes。R4a–c 仅改变保留哪些互感项。第 4 列统计 CM NEXT 相位差，亦未改变传播核。FEKO 对比还包含离散等差异。
- **Overall audit quality** 核心判断成立。仅凭此处措辞，不能判定忽略延迟造成了显著误差。

## Defense assessment
- **Point** 两项局部化已逐步量化。**Upheld?** yes。第 8 页 R1 对 R0 为 0.15/0.35 dB，正文另报 R2 对 R1 为 0.63/0.53 dB，后者以电容已局部化为条件。
- **Point** “each” 只指两项局部化。**Upheld?** partially。第 5 页的比较目的支持此意图，但第 4 页原句没有排除紧邻的延迟假设。
- **Overall defense quality** 可保留表 VI 及其局部化结论，仍须收窄第 4 页的表述。

## Independent findings
复跑 claim-3-1-design.py，12 组共 336 个候选行对，仅切换延迟的为 0，仅改变横向互感保留范围的为 72。延迟标志按原文编码，计数只核验对照设计，不能估计延迟的影响。

## Unresolved dependencies
无外部依赖。横向延迟单独造成的幅相变化未知。

## Flaw classification
- **Flaw type**: other
- **Flaw type notes**: 量化范围表述过宽。
- **Safety impact**: misleading_comparison
- **Safety impact notes**: 易使读者误认为横向无延迟假设已独立验证。
- **Quantitative severity**: 0 个仅切换延迟的对照，无法给出 dB 或角度误差。
- **Affected result type**: claim
- **Severity**: minor
- **Scope**: isolated
- **Downstream results affected**: 无。表 VI 的既有比较及 MoM 总误差仍可报告。

## Recommended actions
1. 将第 4 页该句改为 “Section III quantifies the successive effects of localizing the scalar potential and longitudinal inductance relative to a nonretarded 3-D surface PEEC baseline. Both models neglect retardation in the transverse partial inductance.”
2. 若需量化横向延迟，固定其余算子、网格、端接和互感保留范围，仅切换横向传播核，逐频报告复数 NEXT 的幅相变化。

## Problems encountered
无。已核对 PDF、原页图及设计脚本，未重跑电磁求解器。
