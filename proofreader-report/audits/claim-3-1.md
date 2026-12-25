# Audit · claim-3-1 · 表 VI 是否分离了横向延迟误差

Mode \`adversarial\` · Verdict \`uncertain\` · Confidence \`medium\` · Domain packs \`none\` · Formula basis \`mixed\`

Result truth \`uncertain\` · Proof soundness \`unsound\` · Soundness-pattern tag \`none\`

## Summary

“Section III quantifies each of these approximations” 紧接“neglect phase retardation”。R0 与横向算子删项试验均没有只切换传播延迟的对照。MoM 总差异可能含多种来源。 公式已对读 PDF 与同版源。此处为反例搜索和裁决前的判断。

## Issues

- Type \`logical_gap\` · Severity \`moderate\` · Location II.C.1 p.4 · III.A.6 pp.8–9 · L179–179
- 影响范围　“Section III quantifies each of these approximations” 紧接“neglect phase retardation”。R0 与横向算子删项试验均没有只切换传播延迟的对照。MoM 总差异可能含多种来源。
- Suggested fix　明确列出已隔离的近似。若坚持量化延迟，增加其余算子固定、仅改变传播核的受控比较。将 0.24λ 保留为本组算例的上限。
- Counterexample-falsifiable? no

## Positively verified

R0、R1、R2、R3 是有条件的顺序比较。R4a–c 对 R0 的横向互感范围做删项。R1gap 删跨岸电容保持行和。既有比较能回答各自的算子改动问题。

## Recommended next step

短检验表 VI 设计是否能辨识横向延迟。不要把假想模型当作论文数据的反例。

## OCR-based equations

**OCR — Eq. (15), page 3**  · PDF 版面目读并对照同版排版源

~~~tex
\begin{equation}
    L_{xy,ij} = \frac{\mu_0}{4\pi w_i \Delta x_j}\iint_{S_{x,i}}\!\iint_{S_{y,j}} \frac{\hat{\mathbf{x}}\cdot(-\hat{\mathbf{y}})}{|\mathbf{r}-\mathbf{r}'|}\,\mathrm{d}S'\,\mathrm{d}S \equiv 0.
    \label{eq:orthog}
\end{equation}
~~~

**Human-check** none — all symbols rendered clearly.

**OCR — Eq. (19), page 4**  · PDF 版面目读并对照同版排版源

~~~tex
\begin{equation}
    L_{y,pp'} = \frac{\mu_0}{4\pi}\,s_p s_{p'}\,\overline{\left(\frac{1}{R}\right)}_{S_p\times S_{p'}},
    \label{eq:Ly}
\end{equation}
~~~

**Human-check** none — all symbols rendered clearly.
