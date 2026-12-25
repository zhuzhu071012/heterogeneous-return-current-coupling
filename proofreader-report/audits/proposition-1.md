# Audit · proposition-1 · 互易性、逐频无源性与虚拟拼缝一致性

Mode \`adversarial\` · Verdict \`likely_correct\` · Confidence \`high\` · Domain packs \`none\` · Formula basis \`mixed\`

Result truth \`likely_true\` · Proof soundness \`mostly_sound\` · Soundness-pattern tag \`none\`

## Summary

“reduces to node identification” 需按约束后的节点空间理解。跨缝两端的原始导纳块含 $1/g$，零长度本身没有逐元素有限极限。合并面元须按并集重建互感。 公式已对读 PDF 与同版源。此处为反例搜索和裁决前的判断。

## Issues

- Type \`boundary_case\` · Severity \`minor\` · Location II.D · pp.5–6 · L248–259
- 影响范围　“reduces to node identification” 需按约束后的节点空间理解。跨缝两端的原始导纳块含 $1/g$，零长度本身没有逐元素有限极限。合并面元须按并集重建互感。
- Suggested fix　将虚缝操作写成同位节点约束与按联合面元重新组装。无需把非零宽度的检查当作恒等证明。
- Counterexample-falsifiable? no

## Positively verified

互易双线性量导数为零。纵向实功率由非负电阻和电导构成，片阻分子因 sinh(t)>t≥|sin(t)| 为正，横向实部正定保证可逆，实对称互感不消耗实功率。全桥零接触时传输矩阵趋于单位阵，识别同位节点并重建支撑后所有元件与连续板相同。

## Recommended next step

短检验对称性、无源性与合并面元的同维等价。区分合并前矩阵和命题指定的操作。

## OCR-based equations

**OCR — Eq. (7)–(8), page 2**  · PDF 版面目读并对照同版排版源

~~~tex
\begin{align}
    \mathbf{C}^{\mathrm{lon}}_x &= \mu_0\varepsilon_0\varepsilon'_r\bigl(\mathbf{L}^{\mathrm{lon}}_x\bigr)^{-1}, \label{eq:Cx}\\
    \mathbf{G}^{\mathrm{lon}}_x &= \mu_0\sigma_{d,\mathrm{eff}}\bigl(\mathbf{L}^{\mathrm{lon}}_x\bigr)^{-1}. \label{eq:Gx}
\end{align}
~~~

**Human-check** none — all symbols rendered clearly.

**OCR — Eq. (9), page 3**  · PDF 版面目读并对照同版排版源

~~~tex
\begin{equation}
    Z_{s,\alpha}(\omega) = \frac{\gamma_\alpha}{\sigma_\alpha}\coth(\gamma_\alpha t_g)
    = \frac{\gamma_\alpha}{\sigma_\alpha}\cdot\frac{1+e^{-2\gamma_\alpha t_g}}{1-e^{-2\gamma_\alpha t_g}},
    \label{eq:Zs}
\end{equation}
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

**OCR — Eq. (17), page 4**  · PDF 版面目读并对照同版排版源

~~~tex
\begin{align}
    \Delta x_m &= x_{m,\mathrm{hi}} - x_{m,\mathrm{lo}}=(d_{l,m}+d_{r,m})/2, \nonumber\\
    x_{c,m} &= \frac{x_{m,\mathrm{lo}} + x_{m,\mathrm{hi}}}{2}
             = x_m + \frac{d_{r,m}-d_{l,m}}{4}.
    \label{eq:tributary}
\end{align}
~~~

**Human-check** none — all symbols rendered clearly.

**OCR — Eq. (18), page 4**  · PDF 版面目读并对照同版排版源

~~~tex
\begin{equation}
    \Delta V_{y,p} = Z_{y,\mathrm{int},p}(\omega)\,I_{y,p} + j\omega\sum_{p'=1}^{N_y} L_{y,pp'}\,I_{y,p'},
    \label{eq:branch_vi}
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

**OCR — Eq. (20), page 4**  · PDF 版面目读并对照同版排版源

~~~tex
\begin{equation}
    \mathbf{Z}_y(\omega) = \mathbf{Z}_{y,\mathrm{int}}(\omega) + j\omega\mathbf{L}_y.
    \label{eq:Zy_mat}
\end{equation}
~~~

**Human-check** none — all symbols rendered clearly.

**OCR — Eq. (21), page 4**  · PDF 版面目读并对照同版排版源

~~~tex
\begin{equation}
    \mathbf{Y}_{y,n}(\omega) = \mathbf{K}_y^T\mathbf{Z}_y(\omega)^{-1}\mathbf{K}_y.
    \label{eq:Yperp}
\end{equation}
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

**OCR — Power, page 5**  · PDF 版面目读并对照同版排版源

~~~tex
\begin{equation*}
\tfrac12\int_0^{\ell_m}\!\bigl(\mathbf i^H\Re\mathbf Z_x^{\mathrm{lon}}\mathbf i+
\mathbf v^H\mathbf G_x^{\mathrm{lon}}\mathbf v\bigr)\,\mathrm dx\ge0,
\end{equation*}
~~~

**Human-check** none — all symbols rendered clearly.

**OCR — Sheet loss, page 5**  · PDF 版面目读并对照同版排版源

~~~tex
\Re Z_{s,\alpha}=[\sinh(2\xi)+\sin(2\xi)]/\{\sigma_\alpha\delta_\alpha[\cosh(2\xi)-\cos(2\xi)]\}>0
~~~

**Human-check** none — all symbols rendered clearly.
