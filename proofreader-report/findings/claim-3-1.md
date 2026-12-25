# 表 VI 没有分离横向传播延迟

Proofreader 2.0 · Codex · 2026-12-25 · 轻微 · [原稿](../../dg_seam_pilot_20261126/paper_ieee_temc/main_10page.pdf) pp.4–5、8 · 源文件 L179、239、408、434

第 4 页式 (16) 后，文中刚说忽略横向部分电感的相位延迟，接着写 “Section III quantifies each of these approximations against a nonretarded 3-D surface PEEC baseline.” 读者会以为每项近似都有对应的单变量对照。建议保留表 VI，明确列出比较了哪些项。

## 证据

- p.5 的 Surface PEEC 与主模型共享 $L_y$。原式 (19) 使用 $1/R$，没有传播相位项。
- R0 → R1 改电容，R1 → R2 在电容已局部化的前提下改纵向电感，R2 → R3 换成解析跨段。
- R4a–c 各自相对 R0 改变保留的横向互感条目。保留跨站互感与引入传播延迟是两个不同操作。读表 VI 第四列的相位误差也不能区分这两个因素。
- [设计复核](../counterexamples/claim-3-1.md)在各工况和频点均找不到只切换延迟的配对。FEKO 提供总差异，还伴随离散和算子差异。没有据此推断被忽略的延迟有多大。

## 辩护与裁决

最有力的辩护是 “each” 只回指电容与纵向电感的两项局部化，这与第 5 页的比较目的相符。第 4 页的语序没有限定该范围。[裁决](../arbiters/claim-3-1.md)为 true_positive，问题限于验证范围写得过宽。现有比较和表内数值仍可保留。

## 推荐替换 L179 最后一句

> Section III quantifies the successive effects of localizing the scalar potential and longitudinal inductance relative to a nonretarded 3-D surface PEEC baseline. Both models neglect retardation in the transverse partial inductance.

如果保留“已量化延迟”的主张，就要补充只改变横向传播核、固定网格和其余算子的复数端口对照。当前改文无须新增仿真。

[初审](../audits/claim-3-1.md) · [辩护](../defenses/claim-3-1.md) · [复算](../numerical-checks.md) · [总报告](../report.md)
