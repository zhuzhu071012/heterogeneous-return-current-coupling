# Audit · claim-2-2 · 接触附加项能否恢复整桥阻抗

Mode \`adversarial\` · Verdict \`uncertain\` · Confidence \`medium\` · Domain packs \`none\` · Formula basis \`mixed\`

Result truth \`uncertain\` · Proof soundness \`mostly_sound\` · Soundness-pattern tag \`none\`

## Summary

“These parallel strip contributions recover” 若仅指附加串联项，宽度权重归一化严格成立。若指端面等势就能恢复整段输入增量，沿程并联电流和其他串联压降没有消失。 公式已对读 PDF 与同版源。此处为反例搜索和裁决前的判断。

## Issues

- Type \`logical_gap\` · Severity \`moderate\` · Location II.D.1 · p.4 · L223–223
- 影响范围　“These parallel strip contributions recover” 若仅指附加串联项，宽度权重归一化严格成立。若指端面等势就能恢复整段输入增量，沿程并联电流和其他串联压降没有消失。
- Suggested fix　写明只对孤立的接触贡献做归一化。若要声称端口增量相同，补充分布段的计算条件。
- Counterexample-falsifiable? yes

## Positively verified

附加项乘缝长得 $Z_c w_f/w_k$，其倒数求和为 $1/Z_c$。零接触取连续极限。(27) 另有等阻、匹配、集中串联的明示假设。

## Recommended next step

对照纯并联元件与带分布参数的跨段，检查较强解释是否真为原文所需。

## OCR-based equations

**OCR — Eq. (10)–(11), page 3**  · PDF 版面目读并对照同版排版源

~~~tex
\begin{align}
    \mathbf{Z}^{\mathrm{lon},(m)}_x &= j\omega\mathbf{L}^{\mathrm{lon},(m)}_x + \mathbf{Z}^{\mathrm{lon},(m)}_{\mathrm{sheet}}, \label{eq:Zx}\\
    \mathbf{Y}^{\mathrm{lon},(m)}_x &= \mathbf{G}^{\mathrm{lon},(m)}_x + j\omega\mathbf{C}^{\mathrm{lon},(m)}_x, \label{eq:Yx}
\end{align}
~~~

**Human-check** none — all symbols rendered clearly.

**OCR — Eq. (12)–(13), page 3**  · PDF 版面目读并对照同版排版源

~~~tex
\begin{align}
    \mathbf{A}_m &= \bigl(\mathbf{Z}^{\mathrm{lon},(m)}_x\bigr)^{-1}\mathbf{T}\mathbf{D}_A\mathbf{T}^{-1}, \label{eq:Am}\\
    \mathbf{B}_m &= -\bigl(\mathbf{Z}^{\mathrm{lon},(m)}_x\bigr)^{-1}\mathbf{T}\mathbf{D}_B\mathbf{T}^{-1}, \label{eq:Bm}
\end{align}
~~~

**Human-check** none — all symbols rendered clearly.

**OCR — Eq. (26)–(27), page 12**  · PDF 版面目读并对照同版排版源

~~~tex
\begin{align}
\Delta L_i &= \underset{f\in\mathcal F_L}{\operatorname{median}}
   \big[\Delta T_i^0(f)-\Delta T_i^{\mathrm{meas}}(f)\big], \label{eq:excess}\\
R_{c,i} &= 4Z_0\big(10^{\Delta L_i/20}-1\big),\quad Z_0=50\,\Omega. \label{eq:estimated}
\end{align}
~~~

**Human-check** none — all symbols rendered clearly.

**OCR — Contact, page 4**  · PDF 版面目读并对照同版排版源

~~~tex
\Delta Z^{\mathrm{lon}}_{c,k}=(Z_{c,f}/g^{(q)})(w_f/w_k)
~~~

**Human-check** none — all symbols rendered clearly.
