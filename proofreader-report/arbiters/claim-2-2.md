# Arbiter Verdict: claim-2-2 · 接触阻抗的并联归一化

**Mode**: adversarial  
**Verdict**: false_positive  
**Confidence**: high

## Verdict rationale

第 4 页 II.D.1 的主语 “These parallel strip contributions” 直接回指加到式（10）对角线的接触项。令 $a_k=w_k/w_f$，则单独考察这些附加项时，$z_k=g^{(q)}\Delta Z^{\mathrm{lon}}_{c,k}=Z_{c,f}/a_k$，故 $\sum_k1/z_k=1/Z_{c,f}$，零接触取连续极限。原文未声称完整跨段加入接触前后的端口阻抗之差恒等于 $Z_{c,f}$。

## Auditor assessment

- **Claim**　端面等势不足以保证完整跨段的端口增量恒等。**Upheld?** yes。式（11）允许沿程分流，式（10）还含其他压降。
- **Claim**　由此认定第 4 页存在中等程度逻辑缺口。**Upheld?** no。额外的端口增量命题超出原句范围。
- **Overall audit quality**　两种读法区分准确，问题等级偏高。

## Defense assessment

- **Point**　分配系数及宽度加权压降恒等式成立。**Upheld?** yes。因 $a_k\Delta Z^{\mathrm{lon}}_{c,k}=Z_{c,f}/g^{(q)}$，加权接触压降等于 $Z_{c,f}$ 乘沿程平均总电流。
- **Point**　反例只推翻更强的命题。**Upheld?** yes。重跑指定脚本，252 组归一化检查通过。两岸各自等势、四根线两端钳零、两条带各宽 2.5 mm 时，300 MHz 的端口增量为 $0.500013194-j0.000001456\,\Omega$。模态法与状态矩阵指数法结果一致，而两条附加阻抗各为 $1\,\Omega$，并联值仍为 $0.5\,\Omega$。
- **Overall defense quality**　答辩准确限定了反例适用范围。式（27）另外明示等阻并联与匹配直通假设。

## Independent findings

令 $I=\sum_k I_k$。任一截面有 $\sum_k |I_k|^2/a_k=|I|^2+\sum_k|I_k-a_kI|^2/a_k$。因此电流偏离按宽度分流时，即使归一化正确，也不能直接用总电流和单个 $R_c$ 计算实际接触损耗。

## Unresolved dependencies

无。局部端口试验不能用于估算实物样品的误差。

## Recommended actions

可在 “parallel strip contributions” 后加 “considered in isolation”，保留电流拥挤的限制说明。无需改动接触项公式。

## Problems encountered

无。已目读 PDF 第 4 页并重跑反例脚本。
