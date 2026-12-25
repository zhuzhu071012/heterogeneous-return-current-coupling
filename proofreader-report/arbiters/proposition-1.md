# Arbiter Verdict: Proposition 1 · II.D · pp. 5–6

**Mode**: adversarial  
**Verdict**: false_positive  
**Confidence**: high

## Verdict rationale

命题已明确要求合并两岸面元并在相同站位比较，证明又明确写出节点识别。原始两端口导纳块发散和仅并节点的误差都不违反该陈述。按式 (17)–(21) 合并支撑后，连续板的片阻、自感和互感均恢复。

## Auditor assessment

- **Claim** 原始跨缝块发散。**Upheld?** yes。式 (12)–(13) 的主项分别为 $\pm Z^{-1}/g$，但同位电压映射 $D=[I\ I]^T$ 给出 $D^TY_{\rm seam}D=gY+O(g^3)$，其中 $Z,Y$ 为每米参数。
- **Claim** 必须恢复联合面元的互感。**Upheld?** yes。式 (19) 的双重平均已规定互感随面元支撑重算。把这一实施提醒列为命题缺陷缺乏依据。
- **Overall audit quality** 审计对边界行为的判断正确，且将命题判为很可能正确。

## Defense assessment

- **Point** 互易性和逐频无源性成立。**Upheld?** yes。纵向双线性恒等式与向内端电流给出转置对称性。式 (9) 实部严格为正，式 (20) 的厄米部分正定，式 (21) 的实功率为支路耗散。纵向功率积分与端接耗散均非负。
- **Point** 仅并节点不满足条件。**Upheld?** yes。零长度传输矩阵为单位阵，合并两端 KCL 后跨缝段消失。对两片宽度 $a,b$，联合脉冲的电流分配系数为 $(a,b)^T/(a+b)$。将此映射扩为 $P$，节点已识别时，求逆前用 $P^TZ_yP$ 和 $P^TK_y$ 即得连续板算子。
- **Overall defense quality** 论证与原页相符，能解释两种操作顺序的差异。

## Independent findings

复跑指定脚本，95 位精度、48 组。整体导纳最大相对差在合并面元后为 $2.66\times10^{-96}$，仅并节点时为 1.9743%。后者度量整体矩阵差，不能解释为 NEXT 误差。最大相对对称残差为 $2.65\times10^{-97}$，最小耗散特征值为 $-6.44\times10^{-91}$ S，符合舍入误差量级。

## Unresolved dependencies

无。

## Recommended actions

可在证明末句补明按联合支撑重算式 (18)–(20) 后再消元。第 III 节的 2 mm 检验仅涉及有限缝宽的 CM NEXT。

## Problems encountered

无。数值核验限于所给小规模脚本，裁决依据为解析推导。
