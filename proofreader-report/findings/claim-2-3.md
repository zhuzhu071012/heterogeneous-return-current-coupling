# 式 (23) 后给出的是端点梯形平均

Proofreader 2.0 · Codex · 2026-12-25 · 轻微 · [原稿](../../dg_seam_pilot_20261126/paper_ieee_temc/main_10page.pdf) pp.4–5 · 源文件 L237

“The span-averaged longitudinal surface current density” 容易被理解为严格空间积分。原式右端是端点均值。保留原算法时，明确标为梯形近似即可。

## 哪一步不同

两端向内，$I_{R,k}=-I_k(\ell)$，原稿取 $(I_{L,k}-I_{R,k})/(2w_k)$，符号正确。对任意均匀段，积分 $\mathbf V'=-\mathbf Z\mathbf I$ 得

$$
\bar J_{x,k}
=\frac{1}{\ell w_k}\int_0^\ell I_k(x)\,dx
=\frac{[\mathbf Z^{-1}(\mathbf V_L-\mathbf V_R)]_k}{\ell w_k}.
$$

反过来用式 (12)–(13)，离散平均为 $[(A-B)(V_L-V_R)]_k/(2w_k)$。对均值非零的单模，两者之比为 $(z/2)\coth(z/2)$，其中 $z=\gamma\ell$。展开为 $1+z^2/12+O(z^4)$，一般不等于 1。

## 反例与实际影响

[独立反例](../counterexamples/claim-2-3.md)选取 S2 几何、7 条、6 站、100 MHz 和 99 mm 均匀段。端点算法给出 $-0.383876+j0.431299$ A/m，积分给出 $-0.385258+j0.432863$ A/m，复相对差 0.360151%。它只反驳普遍严格等式。

[原网格补算](../numerical-checks.md)另查图 4 两例。S1、M3 在 100 MHz 的面积加权复相对差各为 0.01023% 和 0.00952%。未发现由此否定回流分布趋势的依据。式 (22)–(25) 不使用这个后处理量。

## 辩护与裁决

若作者定义的是线性插值的代表值，原式成立。正文没有区分这种离散值和严格积分值。[裁决](../arbiters/claim-2-3.md)为 true_positive，严重度由初筛的潜在严重问题下调为轻微术语歧义。与命题 1 的功率积分无关。

## 推荐替换 L237 对应分句

> We approximate the span-averaged longitudinal surface current density by the trapezoidal rule, $J_{x,k}^{(m)}\approx (I_{L,k}^{(m)}-I_{R,k}^{(m)})/(2w_k)$, with both terminal currents defined into the span.

[初审](../audits/claim-2-3.md) · [辩护](../defenses/claim-2-3.md) · [总报告](../report.md)
