# Paper context · Modeling Crosstalk Across Metal–CFRP Fastener Seams With Transverse-Coupled Discrete-Ground Transmission Lines

输入为 [main_10page.pdf](../dg_seam_pilot_20261126/paper_ieee_temc/main_10page.pdf)。作者栏为空。PDF 以 PyMuPDF 1.28.0 读取 14 页文字、图像与绘图对象，逐页目读，公式转录用同名 TeX 和 AUX 校对，编号与页码以 PDF 为准。正文和表格见 [paper.md](paper.md)。

## Sections

I · pp.1–2 · L42–59。II · pp.2–6 · L60–282。III · pp.6–9，图延至 p.11 · L283–474。IV · pp.9–13 · L475–549。V · pp.13–14 · L550–555。文献 p.14。

## Formal results

唯一编号命题 Proposition 1 · II.D · pp.5–6 · L248–259。证明存在，核对式 (9)、(21) 和功率积分。其余推导及文字主张编号见 evaluation.md。


~~~tex
\begin{proposition}[Reciprocity, Per-Frequency Passivity, and Virtual-Seam Consistency]
\label{prop:passivity}
Assume a nonsingular assembled system, finite span admittances away from modal poles, reciprocal per-unit-length matrices with positive-definite $\mathbf L_x^{\mathrm{lon}}$, nonnegative series resistance and dielectric conductivity ($\sigma_{d,\mathrm{eff}}\ge0$), real symmetric $\mathbf L_y$, positive sheet conductivities and terminal resistances, and $\Re Z_{c,f}\ge0$. Then at each real $\omega>0$, the source-free nodal admittance $\mathbf Y_{\mathrm{TC\text{-}DG}}(\omega)$ is complex symmetric and satisfies $\Re(\mathbf V^H\mathbf Y_{\mathrm{TC\text{-}DG}}\mathbf V)\ge0$ for all $\mathbf V$. Moreover, on a homogeneous panel, inserting a zero-width virtual seam ($g^{(q)}\to0$, $Z_{c,f}=0$, all strips bridged) and merging the split tributary widths across the interface recovers the continuous-panel nodal admittance on the same stations.
\end{proposition}
\begin{proof}
For any two solutions of a reciprocal MTL span, $\frac{\mathrm d}{\mathrm dx}(\mathbf v_1^T\mathbf i_2-\mathbf i_1^T\mathbf v_2)=0$ by the telegrapher equations, so inward end currents yield a complex-symmetric two-port span admittance. Because $\mathbf L_x^{\mathrm{lon}}$ is real symmetric positive definite and $\sigma_{d,\mathrm{eff}}\ge0$, $\mathbf G_x^{\mathrm{lon}}=\mu_0\sigma_{d,\mathrm{eff}}(\mathbf L_x^{\mathrm{lon}})^{-1}$ is positive semidefinite. The real power entering span $m$ equals
\begin{equation*}
\tfrac12\int_0^{\ell_m}\!\bigl(\mathbf i^H\Re\mathbf Z_x^{\mathrm{lon}}\mathbf i+
\mathbf v^H\mathbf G_x^{\mathrm{lon}}\mathbf v\bigr)\,\mathrm dx\ge0,
\end{equation*}
since for skin depth $\delta_\alpha=\sqrt{2/(\omega\mu_0\sigma_\alpha)}$ and $\xi=t_g/\delta_\alpha>0$, sheet impedance~\eqref{eq:Zs} gives $\Re Z_{s,\alpha}=[\sinh(2\xi)+\sin(2\xi)]/\{\sigma_\alpha\delta_\alpha[\cosh(2\xi)-\cos(2\xi)]\}>0$. In~\eqref{eq:Yperp}, $\mathbf Z_y$ is complex symmetric, so $\mathbf Y_{y,n}$ is complex symmetric; letting $\mathbf u=\mathbf Z_y^{-1}\mathbf K_y\mathbf V$ gives $\Re(\mathbf V^H\mathbf Y_{y,n}\mathbf V)=\mathbf u^H\Re(\mathbf Z_{y,\mathrm{int}})\mathbf u\ge0$. Adding reciprocal passive terminations $\mathbf Y_{\mathrm{term}}$ preserves symmetry and nonnegativity. Finally, when $g^{(q)}\to0$ with $Z_{c,f}=0$ and all strips bridged on a uniform panel, the zero-length seam span reduces to node identification while restoring the merged tributary patch width $\Delta x_{m_L}+\Delta x_{m_R}$ reproduces the continuous-plate $\mathbf Z_y$ and $\mathbf Y_{x,n}$.
\end{proof}
~~~

## Label / ref topology

| Label | Number | Page | Source line | References (lines) |
|---|---|---|---|---|
| sec:form | II | 2 | 61 | 58 |
| eq:dg_v | 1 | 2 | 79 | — |
| eq:dg_i | 2 | 2 | 80 | — |
| eq:dg_lii | 3 | 2 | 84 | 147 |
| eq:dg_lij | 4 | 2 | 85 | 147 |
| eq:dg_zcyl | 5 | 2 | 90 | 148 |
| eq:Lx | 6 | 2 | 103 | 147 |
| eq:Cx | 7 | 2 | 109 | — |
| eq:Gx | 8 | 2 | 110 | — |
| fig:concept | 1 | 3 | 70 | 65 |
| eq:Zs | 9 | 3 | 119 | 148, 258, 289 |
| eq:Zx | 10 | 3 | 123 | 223 |
| eq:Yx | 11 | 3 | 124 | — |
| eq:Am | 12 | 3 | 131 | 149, 155 |
| eq:Bm | 13 | 3 | 132 | 149, 155 |
| tab:dg_upgrade | I | 3 | 138 | 134 |
| eq:mpie | 14 | 3 | 163 | 197 |
| eq:orthog | 15 | 3 | 168 | 179 |
| eq:continuity | 16 | 4 | 175 | — |
| eq:tributary | 17 | 4 | 193 | 405 |
| eq:branch_vi | 18 | 4 | 200 | — |
| eq:Ly | 19 | 4 | 205 | — |
| eq:Zy_mat | 20 | 4 | 212 | — |
| eq:Yperp | 21 | 4 | 217 | 258 |
| eq:Yglob | 22 | 4 | 234 | — |
| eq:Ysum | 23 | 4 | 235 | — |
| fig:circuit | 2 | 5 | 184 | 188 |
| eq:xt_cm | 24 | 5 | 243 | 352, 523 |
| eq:xt_dm | 25 | 5 | 244 | 352, 523 |
| prop:passivity | 1 | 5 | 249 | 371 |
| tab:operators | II | 6 | 263 | 281 |
| sec:num | III | 6 | 284 | 43, 58, 94, 126, 179, 281, 521, 521, 523 |
| tab:geom | III | 6 | 293 | 285, 352 |
| fig:master | 3 | 7 | 318 | 313 |
| tab:acc | IV | 7 | 323 | 289, 313, 366, 408 |
| tab:perf | V | 8 | 375 | 403, 405 |
| tab:topdown | VI | 8 | 412 | 408 |
| sec:power | \mbox  {III-C} | 9 | 470 | 289 |
| sec:exp | IV | 9 | 476 | 58, 126 |
| fig:currents | 4 | 10 | 441 | 445 |
| fig:causal | 5 | 10 | 450 | 453 |
| fig:aniso | 6 | 11 | 458 | 461, 461 |
| fig:power_app | 7 | 11 | 466 | 471 |
| fig:exp_setup | 8 | 12 | 485 | 477, 480, 523, 526, 528, 531 |
| fig:exp_val | 9 | 12 | 491 | 477, 531, 546 |
| eq:excess | 26 | 12 | 536 | — |
| eq:estimated | 27 | 12 | 537 | 539 |
| tab:exp | VII | 13 | 496 | 477, 544 |
| sec:conc | V | 13 | 551 | 58 |

Unresolved []

## Bibliography and restatements

引用均作背景、模型或公式来源，未复述具名的外部定理。下列条目按 BBL 保留，编号对应 PDF 第 14 页。

- [1] rotgerink2021 · J.~{Lansink Rotgerink}, R.~Serra, and F.~Leferink, ``Multiconductor transmission line modeling of crosstalk between cables in the presence of composite ground planes,'' \emph{IEEE Trans. Electromagn. Compat.}, vol.~63, no.~4, pp. 1231--1239, Aug. 2021.
- [2] sarto2008 · I.~M. De~Rosa, F.~Sarasini, M.~S. Sarto, and A.~Tamburrano, ``{EMC} impact of advanced carbon fiber/carbon nanotube reinforced composites for next-generation aerospace applications,'' \emph{IEEE Trans. Electromagn. Compat.}, vol.~50, no.~3, pp. 556--563, Aug. 2008.
- [3] holloway2005 · C.~L. Holloway, M.~S. Sarto, and M.~N. Johansson, ``Analyzing carbon-fiber composite materials with equivalent-layer models,'' \emph{IEEE Trans. Electromagn. Compat.}, vol.~47, no.~4, pp. 833--844, Nov. 2005.
- [4] alachkar2020 · G.~Al~Achkar, L.~Pichon, L.~Daniel, and N.~Benjelloun, ``Effective electromagnetic properties of woven fiber composites for shielding applications,'' \emph{IEEE Trans. Electromagn. Compat.}, vol.~62, no.~4, pp. 1082--1089, Aug. 2020.
- [5] plaza2021 · B.~Plaza, D.~L{\'o}pez, and D.~Poyatos, ``Characterization of joints between carbon fiber composite parts using a microstrip transmission line method,'' \emph{Sensors}, vol.~21, no.~4, Feb. 2021, art. no. 1142.
- [6] laudani2021 · A.~A.~M. Laudani, E.~C. Senis, P.~L. Lewin, I.~O. Golosnoy, J.~Kremer, H.~Klein, and O.~T. Thomsen, ``Estimation of contact resistivity in lightning protection equipotential bonding joints of wind turbine blades,'' \emph{IEEE Trans. Electromagn. Compat.}, vol.~63, no.~4, pp. 1163--1178, Aug. 2021.
- [7] monferran2020p2 · P.~Monferran, C.~Guiffaut, A.~Reineix, F.~Fustin, and F.~Tristant, ``Lightning currents on fastening assemblies of an aircraft fuel tank---part {II}: {FDTD} modeling merged with a circuit model supplemented by a statistical model,'' \emph{IEEE Trans. Electromagn. Compat.}, vol.~62, no.~3, pp. 818--828, Jun. 2020.
- [8] rotgerink2020compare · J.~{Lansink Rotgerink}, G.~Erotas, N.~Moonen, and F.~Leferink, ``Comparing various measurement and simulation techniques for estimating crosstalk,'' in \emph{Proc. Int. Symp. Electromagn. Compat. ({EMC EUROPE})}, Rome, Italy, Sep. 2020, pp. 1--6.
- [9] liaw1996 · H.-J. Liaw and H.~Merkelo, ``Signal integrity issues at split ground and power planes,'' in \emph{Proc. 46th IEEE Electron. Compon. Technol. Conf. ({ECTC})}, May 1996, pp. 752--755.
- [10] wu2013 · T.-L. Wu, F.~Buesink, and F.~Canavero, ``Overview of signal integrity and {EMC} design technologies on {PCB}: Fundamentals and latest progress,'' \emph{IEEE Trans. Electromagn. Compat.}, vol.~55, no.~4, pp. 624--638, Aug. 2013.
- [11] kim2005split · J.~Kim, H.~Lee, and J.~Kim, ``Effects on signal integrity and radiated emission by split reference plane on high-speed multilayer printed circuit boards,'' \emph{IEEE Trans. Adv. Packag.}, vol.~28, no.~4, pp. 724--735, Nov. 2005.
- [12] ye2020 · L.~Ye, X.~Sun, T.~Huang, Y.~Sun, S.~Jin, B.~Chen, and J.~Fan, ``Modeling stripline with slotted ground plane in multilayered circuit board using {PEEC} formulation,'' \emph{IEEE Trans. Electromagn. Compat.}, vol.~62, no.~1, pp. 280--284, Feb. 2020.
- [13] paul2008mtl · C.~R. Paul, \emph{Analysis of Multiconductor Transmission Lines}, 2nd~ed.\hskip 1em plus 0.5em minus 0.4em\relax Hoboken, NJ, USA: Wiley-IEEE Press, 2008.
- [14] tesche1996emc · F.~M. Tesche, M.~Ianoz, and T.~Karlsson, \emph{{EMC} Analysis Methods and Computational Models}.\hskip 1em plus 0.5em minus 0.4em\relax New York, NY, USA: John Wiley \& Sons, 1996.
- [15] rao1982rwg · S.~M. Rao, D.~R. Wilton, and A.~W. Glisson, ``Electromagnetic scattering by surfaces of arbitrary shape,'' \emph{IEEE Trans. Antennas Propag.}, vol.~30, no.~3, pp. 409--418, May 1982.
- [16] senior1995ibc · T.~B.~A. Senior and J.~L. Volakis, \emph{Approximate Boundary Conditions in Electromagnetics}.\hskip 1em plus 0.5em minus 0.4em\relax London, U.K.: Institution of Engineering and Technology (IET), 1995.
- [17] feko2020manual · \emph{Altair {FEKO} 2020 User Manual}, Altair Engineering, Inc., Troy, MI, USA, 2020.
- [18] ruehli1972peec · A.~E. Ruehli, ``Inductance calculations in a complex integrated circuit environment,'' \emph{IBM J. Res. Dev.}, vol.~16, no.~5, pp. 470--481, Sep. 1972.
- [19] ruehli2017book · A.~E. Ruehli, G.~Antonini, and L.~J. Jiang, \emph{Circuit Oriented Electromagnetic Modeling Using the {PEEC} Techniques}.\hskip 1em plus 0.5em minus 0.4em\relax Hoboken, NJ, USA: Wiley-IEEE Press, 2017.
- [20] bandinelli2015 · M.~Bandinelli, A.~Mori, G.~Galgani, D.~Romano, G.~Antonini, A.-L.~G. Dieudonn{\'e}, and M.~Dunand, ``A surface {PEEC} formulation for high-fidelity analysis of the current return networks in composite aircrafts,'' \emph{IEEE Trans. Electromagn. Compat.}, vol.~57, no.~5, pp. 1027--1036, Oct. 2015.
- [21] yang2021return · Z.~Yang, Q.~Zhang, Z.~Sui, and X.~Shi, ``Impedance analysis of current return networks in composite aircraft based on partial element equivalent circuit,'' \emph{Electron. Lett.}, vol.~57, no.~22, pp. 842--844, Oct. 2021.
- [22] wollenberg1999 · G.~Wollenberg and A.~G{\"o}risch, ``Coupling of {PEEC} models with transmission line models for simulation of wiring structures,'' in \emph{Proc. IEEE Int. Symp. Electromagn. Compat. ({EMC})}, Seattle, WA, USA, Aug. 1999, pp. 848--853.
- [23] du2025 · Z.~Du, Y.~Ding, Y.~Du, X.~Zhao, and R.~Qi, ``Performance assessment of grounding system for large-scale grid-connected-photovoltaic system using the {PEEC--MTL} hybrid model,'' \emph{IEEE Trans. Electromagn. Compat.}, vol.~67, no.~2, pp. 658--666, Apr. 2025.
- [24] wang2018 · Y.~Wang, D.~Liu, Y.~S. Cao, R.~W. Kautz, N.~Altunyurt, S.~Chandra, and J.~Fan, ``Evaluating field interactions between multiple wires and the nearby surface enabled by a generalized {MTL} approach,'' \emph{IEEE Trans. Electromagn. Compat.}, vol.~60, no.~4, pp. 971--980, Aug. 2018.
- [25] wang2019 · Y.~Wang, Y.~S. Cao, D.~Liu, R.~W. Kautz, N.~Altunyurt, and J.~Fan, ``A generalized multiple-scattering method for modeling a cable harness with ground connections to a nearby metal surface,'' \emph{IEEE Trans. Electromagn. Compat.}, vol.~61, no.~1, pp. 261--270, Feb. 2019.
- [26] ouyang2020harness · M.~Ouyang, X.~Wang, N.~Altunyurt, V.~Sanphuang, N.~Parsa, and J.~Fan, ``Cable harness modeling using {MTL} parameters derived from integral equations,'' in \emph{Proc. IEEE Int. Conf. Comput. Electromagn. ({ICCEM})}, Aug. 2020, pp. 66--68.
- [27] rosa1908gmd · E.~B. Rosa, ``The self and mutual inductances of linear conductors,'' \emph{Bull. Bur. Stand.}, vol.~4, no.~2, pp. 301--344, Jan. 1908.
- [28] schelkunoff1934 · S.~A. Schelkunoff, ``The electromagnetic theory of coaxial transmission lines and cylindrical shields,'' \emph{Bell Syst. Tech. J.}, vol.~13, no.~4, pp. 532--579, Oct. 1934.
- [29] rotgerink2019rules · J.~{Lansink Rotgerink}, H.~Schippers, and F.~Leferink, ``Low-frequency analysis of multiconductor transmission lines for crosstalk design rules,'' \emph{IEEE Trans. Electromagn. Compat.}, vol.~61, no.~5, pp. 1612--1620, Oct. 2019.
- [30] bockelman1995mixed · D.~E. Bockelman and W.~R. Eisenstadt, ``Combined differential and common-mode scattering parameters: Theory and simulation,'' \emph{IEEE Trans. Microw. Theory Techn.}, vol.~43, no.~7, pp. 1530--1539, Jul. 1995.
- [31] khan2019conductivity · J.~B. Khan, A.~C. Smith, P.~M. Tuohy, M.~Gresil, C.~Soutis, and A.~Lambourne, ``Experimental electrical characterisation of carbon fibre composites for use in future aircraft applications,'' \emph{IET Sci. Meas. Technol.}, vol.~13, no.~8, pp. 1131--1138, Oct. 2019.
- [32] scholle2021contacts · P.~Scholle, S.~R{\"u}ther, and M.~Sinapius, ``Comparison of electrical contacting techniques to carbon fiber reinforced plastics for self-strain-sensing applications,'' \emph{C---J. Carbon Res.}, vol.~7, no.~4, Nov. 2021, art. no. 81.
- [33] ren2025cables · Y.~Ren, J.~Tian, Y.~Jia, J.~Zuo, X.~Xie, Y.~Liu, Z.~Xu, and P.~Zhang, ``Research on crosstalk calculation methods of installed cables,'' \emph{Electronics}, vol.~14, no.~23, Nov. 2025, art. no. 4640.
- [34] urabe2006ferrite · J.~Urabe, K.~Fujii, Y.~Dowaki, Y.~Jito, Y.~Matsumoto, and A.~Sugiura, ``A method for measuring the characteristics of an {EMI} suppression ferrite core,'' \emph{IEEE Trans. Electromagn. Compat.}, vol.~48, no.~4, pp. 774--780, Nov. 2006.
- [35] malik2025contact · S.~A. Malik, M.~Jalalvand, M.~D. Wadge, J.~D. Acosta, and R.~M. Felfel, ``Robust electrical contact with low interface resistance using embedded co-cured electrodes in carbon fibre composites,'' \emph{Appl. Compos. Mater.}, vol.~32, no.~6, pp. 2625--2652, Dec. 2025.

## Notation

见 [model-map.md](model-map.md)。

## Extraction warnings

未安装 pymupdf4llm，回退到 PyMuPDF。原文本层会压平上下标、分数及跨栏数学式。因此完整文本采用与 PDF 对读的 TeX，保留公式环境和表格。图中标注另录。未发现影响判定且无法辨认的符号。

## OCR transcriptions

**OCR — Eq. (1)–(2), page 2**  · PDF 版面目读并对照同版排版源

~~~tex
\begin{align}
    \frac{\mathrm{d}\mathbf{V}(x)}{\mathrm{d}x} &= -\mathbf{Z}^{\mathrm{lon}}_{\mathrm{DG}}(\omega)\mathbf{I}(x), \label{eq:dg_v}\\
    \frac{\mathrm{d}\mathbf{I}(x)}{\mathrm{d}x} &= -\mathbf{Y}^{\mathrm{lon}}_{\mathrm{DG}}(\omega)\mathbf{V}(x), \label{eq:dg_i}
\end{align}
~~~

**Human-check** none — all symbols rendered clearly.

**OCR — Eq. (3)–(4), page 2**  · PDF 版面目读并对照同版排版源

~~~tex
\begin{align}
    L^{\mathrm{lon}}_{\mathrm{DG},ii} &= \frac{\mu_0}{2\pi}\ln\!\left(\frac{D_{i0}^2}{r_i r_0}\right), \label{eq:dg_lii}\\
    L^{\mathrm{lon}}_{\mathrm{DG},ij} &= \frac{\mu_0}{2\pi}\ln\!\left(\frac{D_{i0}D_{j0}}{d_{ij} r_0}\right) \quad (i\neq j), \label{eq:dg_lij}
\end{align}
~~~

**Human-check** none — all symbols rendered clearly.

**OCR — Eq. (5), page 2**  · PDF 版面目读并对照同版排版源

~~~tex
\begin{equation}
    z^{\mathrm{lon}}_{\mathrm{cyl}}(\omega) = \frac{\gamma_{\mathrm{gd}}}{2\pi (d_g/2)\sigma_{\mathrm{gd}}}\frac{I_0(\gamma_{\mathrm{gd}} d_g/2)}{I_1(\gamma_{\mathrm{gd}} d_g/2)},
    \label{eq:dg_zcyl}
\end{equation}
~~~

**Human-check** none — all symbols rendered clearly.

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

**OCR — Eq. (9), page 3**  · PDF 版面目读并对照同版排版源

~~~tex
\begin{equation}
    Z_{s,\alpha}(\omega) = \frac{\gamma_\alpha}{\sigma_\alpha}\coth(\gamma_\alpha t_g)
    = \frac{\gamma_\alpha}{\sigma_\alpha}\cdot\frac{1+e^{-2\gamma_\alpha t_g}}{1-e^{-2\gamma_\alpha t_g}},
    \label{eq:Zs}
\end{equation}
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

**OCR — Eq. (14), page 3**  · PDF 版面目读并对照同版排版源

~~~tex
\begin{equation}
    \mathbf{E}_t(\mathbf{r}) = -j\omega\mathbf{A}_t(\mathbf{r}) - \nabla_s\Phi(\mathbf{r}) = \overline{\overline{\mathbf{Z}}}_s(\omega)\cdot\mathbf{J}_s(\mathbf{r}).
    \label{eq:mpie}
\end{equation}
~~~

**Human-check** none — all symbols rendered clearly.

**OCR — Eq. (15), page 3**  · PDF 版面目读并对照同版排版源

~~~tex
\begin{equation}
    L_{xy,ij} = \frac{\mu_0}{4\pi w_i \Delta x_j}\iint_{S_{x,i}}\!\iint_{S_{y,j}} \frac{\hat{\mathbf{x}}\cdot(-\hat{\mathbf{y}})}{|\mathbf{r}-\mathbf{r}'|}\,\mathrm{d}S'\,\mathrm{d}S \equiv 0.
    \label{eq:orthog}
\end{equation}
~~~

**Human-check** none — all symbols rendered clearly.

**OCR — Eq. (16), page 4**  · PDF 版面目读并对照同版排版源

~~~tex
\begin{equation}
    \frac{\partial J_x}{\partial x} + \frac{\partial J_y}{\partial y} + j_{d,n} + j\omega\rho_s = 0.
    \label{eq:continuity}
\end{equation}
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

**OCR — KCL, page 4**  · PDF 版面目读并对照同版排版源

~~~tex
\begin{equation*}
I_{R,k}^{(m-1)}+I_{L,k}^{(m)}+I_{y,(m,k-1)}-I_{y,(m,k)}=0,
\end{equation*}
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

**OCR — Eq. (24)–(25), page 5**  · PDF 版面目读并对照同版排版源

~~~tex
\begin{align}
    \mathrm{XT}_{\mathrm{CM}}^{(\tau)} &= \frac{v_{\tau,c}}{v_{\mathrm{drv},c}}, \label{eq:xt_cm}\\
    \mathrm{XT}_{\mathrm{DM}}^{(\tau)} &= \frac{v_{\tau,d}}{v_{\mathrm{drv},d}}. \label{eq:xt_dm}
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

**OCR — Eq. (26)–(27), page 12**  · PDF 版面目读并对照同版排版源

~~~tex
\begin{align}
\Delta L_i &= \underset{f\in\mathcal F_L}{\operatorname{median}}
   \big[\Delta T_i^0(f)-\Delta T_i^{\mathrm{meas}}(f)\big], \label{eq:excess}\\
R_{c,i} &= 4Z_0\big(10^{\Delta L_i/20}-1\big),\quad Z_0=50\,\Omega. \label{eq:estimated}
\end{align}
~~~

**Human-check** none — all symbols rendered clearly.

**OCR — Jx, Jy, page 4**  · PDF 版面目读并对照同版排版源

~~~tex
J_{x,k}^{(m)}=(I_{L,k}^{(m)}-I_{R,k}^{(m)})/(2w_k),\quad J_{y,p}=-I_{y,p}/\Delta x_m
~~~

**Human-check** Jx 在第 4 页末，Jy 在第 5 页开头，均为向内端口电流约定。

**OCR — Contact, page 4**  · PDF 版面目读并对照同版排版源

~~~tex
\Delta Z^{\mathrm{lon}}_{c,k}=(Z_{c,f}/g^{(q)})(w_f/w_k)
~~~

**Human-check** none — all symbols rendered clearly.

**OCR — Sheet loss, page 5**  · PDF 版面目读并对照同版排版源

~~~tex
\Re Z_{s,\alpha}=[\sinh(2\xi)+\sin(2\xi)]/\{\sigma_\alpha\delta_\alpha[\cosh(2\xi)-\cos(2\xi)]\}>0
~~~

**Human-check** none — all symbols rendered clearly.

**OCR — Fig. 1, page 3**  · PDF 版面目读并对照同版排版源

~~~tex
Seg-DG: Y_{y,n}=0. TC-DG-MTL: Y_{x,n}+Y_{y,n}.
~~~

**Human-check** 核对示意图和标注。曲线的精确数值不由像素反推。

**OCR — Fig. 2, page 5**  · PDF 版面目读并对照同版排版源

~~~tex
Z_{c,f}=R_{c,f}+j\omega L_{c,f}. Strip k+1: bridge. k, k-1: open gap. Inter-station L_y (p ≠ p′).
~~~

**Human-check** 核对示意图和标注。曲线的精确数值不由像素反推。

**OCR — Fig. 3, page 7**  · PDF 版面目读并对照同版排版源

~~~tex
S1 CM (a,d), S2 CM (b), M3 CM (c,f), M1 DM (e).
~~~

**Human-check** 核对示意图和标注。曲线的精确数值不由像素反推。

**OCR — Fig. 4, page 10**  · PDF 版面目读并对照同版排版源

~~~tex
FEKO MoM (50 Ω), Full TC-DG, S1/M3 at 100 MHz. Phase-aligned J_s direction, |J_s| ≥ 1.5% peak.
~~~

**Human-check** 核对示意图和标注。曲线的精确数值不由像素反推。

**OCR — Fig. 5, page 10**  · PDF 版面目读并对照同版排版源

~~~tex
ΔNEXT (M4 minus M2). M2 S2: −40,+40. M4 S2: −10,+10 mm.
~~~

**Human-check** 核对示意图和标注。曲线的精确数值不由像素反推。

**OCR — Fig. 6, page 11**  · PDF 版面目读并对照同版排版源

~~~tex
Model crossover (5.35 MHz). UD-90° (2,40), UD-0° (40,2) kS/m.
~~~

**Human-check** 核对示意图和标注。曲线的精确数值不由像素反推。

**OCR — Fig. 7, page 11**  · PDF 版面目读并对照同版排版源

~~~tex
25 odd harmonics (2.5–122.5 MHz). +33.0% (1.24 → 1.65 V). Dotted: Seg-DG open: 9.31 V.
~~~

**Human-check** 核对示意图和标注。曲线的精确数值不由像素反推。

**OCR — Fig. 8, page 12**  · PDF 版面目读并对照同版排版源

~~~tex
C2 straps (y=±40 mm), C3 straps (y=0,+10 mm). P1/P2 above P3/P4.
~~~

**Human-check** 核对示意图和标注。曲线的精确数值不由像素反推。

**OCR — Fig. 9, page 12**  · PDF 版面目读并对照同版排版源

~~~tex
S31 NEXT, S41 FEXT. C2 (edge) minus C3 (center).
~~~

**Human-check** 核对示意图和标注。曲线的精确数值不由像素反推。
