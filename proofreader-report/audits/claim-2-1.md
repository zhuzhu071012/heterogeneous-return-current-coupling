# Audit · claim-2-1 · 辅助参考导体的远场极限与 100 m 判断

Mode \`adversarial\` · Verdict \`uncertain\` · Confidence \`medium\` · Domain packs \`none\` · Formula basis \`mixed\`

Result truth \`uncertain\` · Proof soundness \`unsound\` · Soundness-pattern tag \`none\`

## Summary

“is negligible at ... 100 m across our frequency range” 没有指明可忽略的量和阈值。对零净电流的串联投影不控制有限距离时的并联残余，更不直接控制串扰误差。 公式已对读 PDF 与同版源。此处为反例搜索和裁决前的判断。

## Issues

- Type \`logical_gap\` · Severity \`moderate\` · Location II.B.1 · p.2 · L112–112
- 影响范围　“is negligible at ... 100 m across our frequency range” 没有指明可忽略的量和阈值。对零净电流的串联投影不控制有限距离时的并联残余，更不直接控制串扰误差。
- Suggested fix　分开检验距离极限、有限距离的残余和端口量。给出扩展参考距离后的最大幅相变化，或限定该句的对象。
- Counterexample-falsifiable? yes

## Positively verified

对固定截面，参考距离变化导致的两项可分离。在零净电流子空间，电压变化沿全一向量。把共向与差向分块后，若差向块可逆，增长的公共对数项使逆矩阵的共向分量按对数倒数趋零。

## Recommended next step

保留参考位置、几何和频率条件下的有限距离敏感性。检查零净串联投影、逆矩阵残余与端口可观测量的不同。

## OCR-based equations

**OCR — Eq. (6), page 2**  · PDF 版面目读并对照同版排版源

~~~tex
\begin{equation}
    L^{\mathrm{lon}}_{x,ij} = \frac{\mu_0}{2\pi}\bigl(\ln D_{i0} + \ln D_{j0} - \overline{\ln R}_{ij} - \ln r_0\bigr).
    \label{eq:Lx}
\end{equation}
~~~

**Human-check** none — all symbols rendered clearly.

**OCR — Eq. (7)–(8), page 2**  · PDF 版面目读并对照同版排版源

~~~tex
\begin{align}
    \mathbf{C}^{\mathrm{lon}}_x &= \mu_0\varepsilon_0\varepsilon'_r\bigl(\mathbf{L}^{\mathrm{lon}}_x\bigr)^{-1}, \label{eq:Cx}\\
    \mathbf{G}^{\mathrm{lon}}_x &= \mu_0\sigma_{d,\mathrm{eff}}\bigl(\mathbf{L}^{\mathrm{lon}}_x\bigr)^{-1}. \label{eq:Gx}
\end{align}
~~~

**Human-check** none — all symbols rendered clearly.
