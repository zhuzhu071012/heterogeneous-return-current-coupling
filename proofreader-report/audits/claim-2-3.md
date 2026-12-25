# Audit · claim-2-3 · 纵向面电流的跨段平均

Mode \`adversarial\` · Verdict \`likely_flawed\` · Confidence \`high\` · Domain packs \`none\` · Formula basis \`mixed\`

Result truth \`likely_false\` · Proof soundness \`unsound\` · Soundness-pattern tag \`none\`

## Summary

“The span-averaged longitudinal surface current density” 给出的端点算术平均没有积分权重。若按严格空间平均理解，解析 MTL 的沿程变化使两者通常不等。错误若存在仅直接落在电流重建层。 公式已对读 PDF 与同版源。此处为反例搜索和裁决前的判断。

## Issues

- Type \`logical_gap\` · Severity \`serious\` · Location II.D.2 · pp.4–5 · L237–237
- 影响范围　“The span-averaged longitudinal surface current density” 给出的端点算术平均没有积分权重。若按严格空间平均理解，解析 MTL 的沿程变化使两者通常不等。错误若存在仅直接落在电流重建层。
- Suggested fix　标为梯形近似，或直接用电压差积分式，再核对依赖该量的图表。
- Counterexample-falsifiable? yes

## Positively verified

右端向内电流取负，故两端同向电流平均的符号正确。将 $V^\prime=-ZI$ 在均匀段积分，严格平均为 $Z^{-1}(V_L-V_R)/(\ell w_k)$ 的第 k 个电流分量，需先进行矩阵求解。

## Recommended next step

检验无极点、非恒定电流的均匀段，同时检查近零电长度与文中尺度。

## OCR-based equations

**OCR — Eq. (1)–(2), page 2**  · PDF 版面目读并对照同版排版源

~~~tex
\begin{align}
    \frac{\mathrm{d}\mathbf{V}(x)}{\mathrm{d}x} &= -\mathbf{Z}^{\mathrm{lon}}_{\mathrm{DG}}(\omega)\mathbf{I}(x), \label{eq:dg_v}\\
    \frac{\mathrm{d}\mathbf{I}(x)}{\mathrm{d}x} &= -\mathbf{Y}^{\mathrm{lon}}_{\mathrm{DG}}(\omega)\mathbf{V}(x), \label{eq:dg_i}
\end{align}
~~~

**Human-check** none — all symbols rendered clearly.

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

**OCR — Eq. (22)–(23), page 4**  · PDF 版面目读并对照同版排版源

~~~tex
\begin{align}
    \mathbf{Y}_{\mathrm{TC\text{-}DG}}(\omega)\mathbf{V}(\omega) &= \mathbf{I}_{\mathrm{src}}(\omega), \label{eq:Yglob}\\
    \mathbf{Y}_{\mathrm{TC\text{-}DG}}(\omega) &= \mathbf{Y}_{x,n}(\omega) + \mathbf{Y}_{y,n}(\omega) + \mathbf{Y}_{\mathrm{term}}(\omega). \label{eq:Ysum}
\end{align}
~~~

**Human-check** none — all symbols rendered clearly.

**OCR — Jx, Jy, page 4**  · PDF 版面目读并对照同版排版源

~~~tex
J_{x,k}^{(m)}=(I_{L,k}^{(m)}-I_{R,k}^{(m)})/(2w_k),\quad J_{y,p}=-I_{y,p}/\Delta x_m
~~~

**Human-check** Jx 在第 4 页末，Jy 在第 5 页开头，均为向内端口电流约定。
