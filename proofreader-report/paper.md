# Modeling Crosstalk Across Metal–CFRP Fastener Seams With Transverse-Coupled Discrete-Ground Transmission Lines

源自当前 PDF 及同名排版源。正文按源文件阅读顺序，浮动图表按出现处保留，页码依 PDF。公式与语句的排版符号见原页。文献号由同次编译 AUX 解析。

\begin{abstract}
When a wire crosses a gap between metal and carbon-fiber-reinforced polymer (CFRP) panels, the return current can spread sideways to reach a fastener. A model that connects longitudinal ground strips only at the panel ends can predict the wrong direction of the crosstalk change when a fastener moves. Our transverse-coupled discrete-ground multiconductor transmission-line (TC-DG-MTL) model connects analytical multiconductor transmission-line spans to a transverse network of sheet impedances and partial inductances at shared nodes. Across five configurations with four wires, the mean absolute error in common-mode (CM) near-end crosstalk (NEXT) relative to thin-sheet method-of-moments (MoM) simulations fell from 14.55 to 0.73\,dB over 110 samples from 0.3 to 300\,MHz. Moving two bridges inward at fixed area reduced CM NEXT by 3.23--5.55\,dB at eight frequencies from 10 to 300\,MHz, and the model predicted this reduction within 0.20\,dB. On a two-wire coupon, the edge-strap assembly gave 5.46\,dB more NEXT than the center-strap assembly on average from 30 to 300\,MHz. With effective strap resistances estimated from low-frequency through transmission, Full TC-DG-MTL predicted 6.48\,dB, whereas a simpler transverse network with self-inductance alone predicted 4.92\,dB. Modeling local transverse return paths is therefore essential to capture bridge-placement trends across seams, while isolating transverse mutual inductance on bolted joints requires independent contact characterization.
\end{abstract}

\begin{IEEEkeywords}
Carbon-fiber-reinforced polymer, crosstalk, discrete ground, multiconductor transmission lines, partial inductance, return current.
\end{IEEEkeywords}

\section{Introduction}
\IEEEPARstart{M}{oving} a pair of fasteners can change crosstalk between wires even when the total conducting area across a seam stays fixed. Consider two wire pairs above a carbon-fiber-reinforced polymer (CFRP) panel flanked by two aluminum (Al) panels. In the double-seam example in Section~III, moving two bridges on the second seam toward the wires reduces common-mode (CM) near-end crosstalk (NEXT) by 3.23\,dB at 100\,MHz in a thin-sheet method-of-moments (MoM) simulation. A baseline model that connects ground strips only at the panel ends predicts a 4.99\,dB increase.

The return path depends on panel conductivity~[1, 2, 3, 4] and on the connections at each joint~[5, 6, 7]. Because composite sheet impedance increases sensitivity to return-path geometry, CM crosstalk over CFRP varies substantially across ground-return arrangements and measurement setups~[8]. A split in the reference plane also interrupts the return path directly beneath a trace~[9, 10]. Kim~et al. [11] measured the resulting change in crosstalk between traces, and Ye~et al. [12] modeled coupling between a stripline and a slot. On a fastened panel, the return current must reach a conducting bridge to cross the gap, so local transverse diversion near the seam governs how much return flux links adjacent wires.

Multiconductor transmission-line (MTL) theory describes propagation along uniform wires~[13, 14]. The discrete-ground MTL (DG-MTL) formulation of Lansink Rotgerink~et al. [1] represents a continuous plate by longitudinal conductors connected only at the ends. We adapt this end-tied arrangement to a segmented plate with discrete bridges and call the resulting baseline Seg-DG. If a strip ends at an unbridged part of the seam, Seg-DG provides no local path for current to turn onto a neighboring strip.

Full-wave surface MoM with Rao--Wilton--Glisson (RWG) basis functions~[15] and a surface impedance boundary condition~[16, 17] resolves both current directions, as do surface and volume formulations of the partial element equivalent circuit (PEEC) method~[18, 19] applied to composite aircraft return networks~[20, 21]. Other hybrid approaches combine PEEC and transmission-line (TL) models in separate structural regions (PEEC--TL)~[22, 23], couple generalized MTL equations to a mixed-potential integral equation (GMTL--MPIE)~[24, 25], or derive equivalent MTL parameters from integral equations for a harness and nearby plane~[26]. However, meshing an entire long panel in MoM or surface PEEC scales poorly with harness length because uniform axial runs still populate dense potential and longitudinal partial-inductance matrices, whereas existing end-tied DG-MTL models omit in-plane transverse detours at bolted seams.

To bridge this gap, we separate the two current directions on the same plate in a transverse-coupled DG-MTL (TC-DG-MTL) formulation. Retaining analytical MTL spans along the harness avoids dense axial partial-inductance and potential matrices, permits local transverse windowing around seams so computational cost remains nearly independent of total harness length, and preserves direct compatibility with multi-branch MTL harness networks. The main contributions of this paper are as follows:
\begin{enumerate}
    \item We formulate TC-DG-MTL by coupling analytical coplanar-strip longitudinal MTL spans to a shared-node transverse network of anisotropic sheet impedances and 3-D partial inductances on the same plate, unlike end-tied DG-MTL~[1], region-partitioned PEEC--TL hybrids~[22, 23], and integral-equation-coupled GMTL--MPIE~[24, 25], and establish conditions for reciprocity and per-frequency passivity.
    \item Through systematic operator-reduction tests against an in-house surface PEEC solver and thin-sheet MoM simulations, we separate the effect of adding local transverse conduction paths from the incremental roles of transverse self-, intra-station, and inter-station partial inductances, including bridge-relocation sign reversal and seam-windowed length scaling.
    \item We evaluate five return-network variants against two-wire S-parameter measurements on bolted Al--CFRP assemblies using through-estimated effective strap resistances, bounding where transverse return paths improve crosstalk prediction and where bolted-overlap approximations limit the separation of transverse mutual inductance.
\end{enumerate}

Section~II derives the TC-DG-MTL formulation. Section~III uses four-wire MoM and surface PEEC benchmarks to separate the effects of transverse paths, magnetic coupling, and seam windowing. Section~IV compares five model variants with two-wire measurements for edge and center strap assemblies, and Section~V concludes the paper.

\section{TC-DG-MTL Formulation}
\label{sec:form}
We first examine why end-tied discrete-ground models fail at a partially bridged seam, then derive the longitudinal coplanar-strip MTL spans and the shared-node transverse partial-inductance network, and finally assemble the global nodal equations and port quantities.

\subsection{Return Paths in Conventional and Segmented DG-MTL}
Consider a strip of the plate directly beneath a wire in Fig.~1(a). If the strip ends at the gap, current flowing toward a fastener must move sideways onto another strip. We call the direction along the wires $x$ and the transverse direction across the plate $y$. TC-DG-MTL represents these two components of the same return current by longitudinal MTL spans and transverse branches that share the strip node voltages.

\begin{figure*}[t]
    \centering
    \includegraphics[width=0.84\textwidth]{figures/fig1_modeling_concept.pdf}
    \caption{Return paths at a metal and carbon-fiber-reinforced polymer (CFRP) fastener seam. (a) Aluminum (Al, conductivity $\sigma_{\mathrm{Al}}$) and anisotropic CFRP ($\sigma_x,\sigma_y$) panels bridged by discrete fasteners of contact impedance $Z_c$. (b) Conventional discrete-ground multiconductor transmission-line (DG-MTL) modeling~[1] and our segmented baseline (Seg-DG) tie ground conductors only at the plate ends. (c) Transverse-coupled DG-MTL (TC-DG-MTL) combines flat-strip geometric mean distance (GMD) spans with transverse branches coupled by Kirchhoff's current law (KCL) and partial inductances $L_{y,pp'}$ (conductor counts are schematic). Unlike end-tied models that block near-seam lateral detours on unbridged strips, TC-DG-MTL enables local current diversion toward fasteners.\label{fig:concept}}
\end{figure*}

The plate has length $L_{\mathrm{tot}}$, width $W$, thickness $t_g$, and upper surface at $z=0$. The $N_w$ parallel wires extend from $x_{wL}$ to $x_{wR}$ at nominal height $h$. The four-wire benchmark uses two pairs of wires of radius $r_w$. The principal conductivities of each panel are $\sigma_x$ and $\sigma_y$. A seam $q$ separates adjacent panels over $[x_{sL}^{(q)},x_{sR}^{(q)}]$ with gap width $g^{(q)}=x_{sR}^{(q)}-x_{sL}^{(q)}$. Only the bridged strips in $\mathcal B^{(q)}$ cross this gap. Superscript $\mathrm{lon}$ denotes longitudinal per-unit-length quantities.

Conventional DG-MTL~[1] represents an unbroken isotropic plate of conductivity $\sigma_g$ by $N_g$ touching cylinders of diameter $d_g=t_g$ centered at $z=-t_g/2$. In our implementation, a floating star connects them at each plate end, $x=0$ and $x=L_{\mathrm{tot}}$, with admittance $\mathbf Y_{\hat g}=R_g^{-1}(\mathbf I_{N_g}-\mathbf1\mathbf1^T/N_g)$, where $R_g=1$\,m$\Omega$ and $\mathbf1$ is the vector of ones. The cylinders can carry different longitudinal currents but have no conducting paths between them inside the plate.

For this uniform line, the voltage and current vectors obey
[OCR p.2]
\begin{align}
    \frac{\mathrm{d}\mathbf{V}(x)}{\mathrm{d}x} &= -\mathbf{Z}^{\mathrm{lon}}_{\mathrm{DG}}(\omega)\mathbf{I}(x), \label{eq:dg_v}\\
    \frac{\mathrm{d}\mathbf{I}(x)}{\mathrm{d}x} &= -\mathbf{Y}^{\mathrm{lon}}_{\mathrm{DG}}(\omega)\mathbf{V}(x), \label{eq:dg_i}
\end{align}

where $\mathbf Z^{\mathrm{lon}}_{\mathrm{DG}}=\mathbf R^{\mathrm{lon}}_w+\mathbf Z^{\mathrm{lon}}_{g,\mathrm{DG}}+j\omega\mathbf L^{\mathrm{lon}}_{\mathrm{DG}}$ and $\mathbf Y^{\mathrm{lon}}_{\mathrm{DG}}=\mathbf G^{\mathrm{lon}}_{\mathrm{DG}}+j\omega\mathbf C^{\mathrm{lon}}_{\mathrm{DG}}$. Here $\mathbf R^{\mathrm{lon}}_w$ accounts for wire series resistance when wire loss is modeled. The auxiliary reference conductor of radius $r_0=r_w$ lies at $(y,z)=(0,-100\,\mathrm{m})$. With distances $D_{i0}$ to the reference and $d_{ij}$ between conductor centers, the thin-wire expressions~[1, 13] give
[OCR p.2]
\begin{align}
    L^{\mathrm{lon}}_{\mathrm{DG},ii} &= \frac{\mu_0}{2\pi}\ln\!\left(\frac{D_{i0}^2}{r_i r_0}\right), \label{eq:dg_lii}\\
    L^{\mathrm{lon}}_{\mathrm{DG},ij} &= \frac{\mu_0}{2\pi}\ln\!\left(\frac{D_{i0}D_{j0}}{d_{ij} r_0}\right) \quad (i\neq j), \label{eq:dg_lij}
\end{align}

where $r_i$ is $r_w$ or $d_g/2$. The ground contribution $\mathbf Z^{\mathrm{lon}}_{g,\mathrm{DG}}$ is diagonal, with zero wire entries and cylinder entries
[OCR p.2]
\begin{equation}
    z^{\mathrm{lon}}_{\mathrm{cyl}}(\omega) = \frac{\gamma_{\mathrm{gd}}}{2\pi (d_g/2)\sigma_{\mathrm{gd}}}\frac{I_0(\gamma_{\mathrm{gd}} d_g/2)}{I_1(\gamma_{\mathrm{gd}} d_g/2)},
    \label{eq:dg_zcyl}
\end{equation}

where $\sigma_{\mathrm{gd}}=4\sigma_g/\pi$, $\gamma_{\mathrm{gd}}=\sqrt{j\omega\mu_0\sigma_{\mathrm{gd}}}$, and $I_0$ and $I_1$ are modified Bessel functions of the first kind.

We adapt the end connections of Lansink Rotgerink~et al. [1] to a segmented plate in Seg-DG. Seg-DG and Full TC-DG-MTL use the same flat coplanar strips, longitudinal spans, bridges, and wire terminations. Seg-DG retains the two end-star connections, whereas Full TC-DG-MTL replaces them with transverse branches between neighboring strips at each axial station, including both plate ends. Section~III also tests the transverse branches with the end stars retained.

\subsection{Longitudinal MTL Spans}
The $M$ axial stations $x_0,\ldots,x_{M-1}$ divide the structure into uniform spans of length $\ell_m=x_{m+1}-x_m$. We place stations at the plate and wire ends and on both banks of each seam, with cosine spacing near the seams. Each span includes only the conductors present in its cross section: the plate overhangs contain only ground strips, and each seam span contains the wires and the bridged strips in $\mathcal B^{(q)}$.

\subsubsection{Cross-sectional parameters}
We divide the sheet at $z=0$ into $N_g$ contiguous strips of centers $y_k$ and widths $w_k$ with $\sum_k w_k=W$. Using the geometric mean distance (GMD)~[13, 27], the external inductance becomes
[OCR p.2]
\begin{equation}
    L^{\mathrm{lon}}_{x,ij} = \frac{\mu_0}{2\pi}\bigl(\ln D_{i0} + \ln D_{j0} - \overline{\ln R}_{ij} - \ln r_0\bigr).
    \label{eq:Lx}
\end{equation}

For two strips, $\overline{\ln R}_{ij}$ averages $\ln|y-y'|$ over their widths, and the self term is $\ln w_k-3/2$. For a wire $i$ at $(y_i,h_i)$, where $h_i$ is its center height above the plate ($h_i=h$ for a uniform-height harness), we average $\tfrac12\ln[(y-y_i)^2+h_i^2]$ over the strip. Wire pairs use their center-to-center spacing, and a wire self term uses $\ln r_w$. We evaluate these averages in closed form~[27].

For a homogeneous nonmagnetic surrounding dielectric, let $\varepsilon_r=\varepsilon'_r-j\varepsilon''_r$ and $\sigma_{d,\mathrm{eff}}=\sigma_d+\omega\varepsilon_0\varepsilon''_r$, where $\sigma_d$ is the static dielectric conductivity. The shunt parameters are
[OCR p.2]
\begin{align}
    \mathbf{C}^{\mathrm{lon}}_x &= \mu_0\varepsilon_0\varepsilon'_r\bigl(\mathbf{L}^{\mathrm{lon}}_x\bigr)^{-1}, \label{eq:Cx}\\
    \mathbf{G}^{\mathrm{lon}}_x &= \mu_0\sigma_{d,\mathrm{eff}}\bigl(\mathbf{L}^{\mathrm{lon}}_x\bigr)^{-1}. \label{eq:Gx}
\end{align}

The same relations apply to the cylinder model with $\mathbf L^{\mathrm{lon}}_{\mathrm{DG}}$. Changing the auxiliary reference adds a matrix of the form $\mathbf a\mathbf1^T+\mathbf1\mathbf a^T+c\mathbf1\mathbf1^T$ to $\mathbf L^{\mathrm{lon}}_x$. For zero net current ($\mathbf1^T\mathbf I=0$), this shifts only the common series voltage offset. Because $\mathbf C^{\mathrm{lon}}_x$ and $\mathbf G^{\mathrm{lon}}_x$ invert $\mathbf L^{\mathrm{lon}}_x$ directly, residual shunt coupling to the auxiliary reference vanishes asymptotically as $D_{i0}\to\infty$ and is negligible at $D_{i0}=100$\,m across our frequency range.

\subsubsection{Sheet impedance}
Along each principal axis $\alpha\in\{x,y\}$, we use the scalar good-conductor thin-sheet approximation~[16, 17, 28]. It neglects internal displacement current and assumes $t_g$ is small relative to the wavelength and lateral scale of field variation. The sheet impedance, in ohms per square, is
[OCR p.3]
\begin{equation}
    Z_{s,\alpha}(\omega) = \frac{\gamma_\alpha}{\sigma_\alpha}\coth(\gamma_\alpha t_g)
    = \frac{\gamma_\alpha}{\sigma_\alpha}\cdot\frac{1+e^{-2\gamma_\alpha t_g}}{1-e^{-2\gamma_\alpha t_g}},
    \label{eq:Zs}
\end{equation}

with $\gamma_\alpha=\sqrt{j\omega\mu_0\sigma_\alpha}$ and $\Re\gamma_\alpha>0$. This one-sided sheet model relates tangential electric field to total sheet current without separating top- and bottom-surface currents, which limits accuracy where $t_g$ is comparable to the seam gap or bridge width. For span $m$, the per-unit-length matrices are
[OCR p.3]
\begin{align}
    \mathbf{Z}^{\mathrm{lon},(m)}_x &= j\omega\mathbf{L}^{\mathrm{lon},(m)}_x + \mathbf{Z}^{\mathrm{lon},(m)}_{\mathrm{sheet}}, \label{eq:Zx}\\
    \mathbf{Y}^{\mathrm{lon},(m)}_x &= \mathbf{G}^{\mathrm{lon},(m)}_x + j\omega\mathbf{C}^{\mathrm{lon},(m)}_x, \label{eq:Yx}
\end{align}

where $\mathbf Z^{\mathrm{lon},(m)}_{\mathrm{sheet}}$ is diagonal with entries $Z_{s,x}^{(m)}/w_k$ for active strips and zero for lossless wires. To isolate ground-return and seam effects, all comparisons in Sections~III and~IV model the signal wires as perfect electric conductors ($\mathbf R_w^{\mathrm{lon}}=\mathbf0$).

\subsubsection{Span admittance}
To join spans at shared nodal voltages, we express the currents entering both ends of span $m$ in terms of its end voltages. Suppressing the span index on $\mathbf Z^{\mathrm{lon}}_x$ and $\mathbf Y^{\mathrm{lon}}_x$, we solve $\mathbf V''=\mathbf Z^{\mathrm{lon}}_x\mathbf Y^{\mathrm{lon}}_x\mathbf V$ via the modal decomposition $\mathbf Z^{\mathrm{lon}}_x\mathbf Y^{\mathrm{lon}}_x=\mathbf T\operatorname{diag}(\gamma_i^2)\mathbf T^{-1}$ with $\Re\gamma_i\ge0$. For a complete modal basis $\mathbf T$ and nonsingular series matrix, away from half-wavelength poles $\gamma_i\ell_m=jn\pi$ ($n$ a nonzero integer), the two-port span admittance has equal diagonal blocks $\mathbf A_m$ and equal off-diagonal blocks $\mathbf B_m$:
[OCR p.3]
\begin{align}
    \mathbf{A}_m &= \bigl(\mathbf{Z}^{\mathrm{lon},(m)}_x\bigr)^{-1}\mathbf{T}\mathbf{D}_A\mathbf{T}^{-1}, \label{eq:Am}\\
    \mathbf{B}_m &= -\bigl(\mathbf{Z}^{\mathrm{lon},(m)}_x\bigr)^{-1}\mathbf{T}\mathbf{D}_B\mathbf{T}^{-1}, \label{eq:Bm}
\end{align}

where $u_i=\exp(-\gamma_i\ell_m)$, $\mathbf D_A=\operatorname{diag}[\gamma_i(1+u_i^2)/(1-u_i^2)]$, and $\mathbf D_B=\operatorname{diag}[2\gamma_i u_i/(1-u_i^2)]$. We evaluate the denominators with \texttt{expm1} and use fourth-order Taylor expansions for $|\gamma_i\ell_m|<10^{-4}$. Assembling all span blocks gives the longitudinal nodal admittance $\mathbf Y_{x,n}$. Table~I summarizes these upgrades relative to conventional cylinder-based DG-MTL~[1].

\begin{table}[t]
\centering
\caption{Longitudinal Line Models for Cylinders and Coplanar Strips\label{tab:dg_upgrade}}
\renewcommand{\arraystretch}{1.08}
\setlength{\tabcolsep}{4.0pt}
\footnotesize
\begin{tabular*}{\columnwidth}{@{\extracolsep{\fill}}lll@{}}
\toprule
\textbf{Element} & \textbf{DG-MTL~[1]} & \textbf{TC-DG-MTL} \\
\midrule
Ground geometry & Cylinders, $z=-t_g/2$ & Coplanar strips, $z=0$ \\
External inductance & Cylinders~(3)--(4) & Strip GMD~(6) \\
Internal impedance & Cylinder~(5) & Sheet~(9) \\
Propagation & Single uniform line & Nodal spans~(12)--(13) \\
\bottomrule
\end{tabular*}\\[2pt]
\parbox{\columnwidth}{\scriptsize GMD: geometric mean distance; DG-MTL: discrete-ground multiconductor transmission line; TC-DG-MTL: transverse-coupled DG-MTL.}
\end{table}

For a 52-conductor CFRP section, we compared~(12)--(13) with a state-transition matrix exponential at eight frequencies from 1\,Hz to 300\,MHz and lengths of 2, 12, and 99\,mm. The largest relative Frobenius-norm difference was $9.76\times10^{-14}$.

\subsection{Transverse Current Between Strips}

\subsubsection{Magnetic coupling and charge continuity}
The sheet carries surface current $\mathbf J_s=J_x\hat{\mathbf x}+J_y\hat{\mathbf y}$. With the principal material axes aligned with $x$ and $y$, $\overline{\overline{\mathbf Z}}_s=\operatorname{diag}(Z_{s,x},Z_{s,y})$. The tangential vector potential $\mathbf A_t$ and scalar potential $\Phi$ give
[OCR p.3]
\begin{equation}
    \mathbf{E}_t(\mathbf{r}) = -j\omega\mathbf{A}_t(\mathbf{r}) - \nabla_s\Phi(\mathbf{r}) = \overline{\overline{\mathbf{Z}}}_s(\omega)\cdot\mathbf{J}_s(\mathbf{r}).
    \label{eq:mpie}
\end{equation}

Consider unit-current pulses $\hat{\mathbf x}/w_i$ and $-\hat{\mathbf y}/\Delta x_j$ on longitudinal and transverse patches $S_{x,i}$ and $S_{y,j}$. Under the magnetoquasistatic scalar kernel $1/|\mathbf r-\mathbf r'|$, $\hat{\mathbf x}\cdot(-\hat{\mathbf y})=0$ everywhere, so their mutual partial inductance vanishes identically,
[OCR p.3]
\begin{equation}
    L_{xy,ij} = \frac{\mu_0}{4\pi w_i \Delta x_j}\iint_{S_{x,i}}\!\iint_{S_{y,j}} \frac{\hat{\mathbf{x}}\cdot(-\hat{\mathbf{y}})}{|\mathbf{r}-\mathbf{r}'|}\,\mathrm{d}S'\,\mathrm{d}S \equiv 0.
    \label{eq:orthog}
\end{equation}

The same orthogonality holds between vertical termination pins and the horizontal sheet. We separately neglect magnetic coupling between the short $y$-directed terminal arms and the sheet.

The two current components share the surface charge density $\rho_s$. With normal dielectric leakage density $j_{d,n}$ leaving the sheet, charge continuity requires
[OCR p.4]
\begin{equation}
    \frac{\partial J_x}{\partial x} + \frac{\partial J_y}{\partial y} + j_{d,n} + j\omega\rho_s = 0.
    \label{eq:continuity}
\end{equation}

Integrating over a strip cell away from external terminals gives $\Delta I_x+\Delta I_y+I_d+j\omega Q=0$, where $\Delta I_x$ and $\Delta I_y$ are the net outward longitudinal and transverse currents, $I_d$ is dielectric leakage, and $Q$ is the cell charge. Because the longitudinal spans already account for $I_d$ and $Q$ through $\mathbf G_x^{\mathrm{lon}}$ and $\mathbf C_x^{\mathrm{lon}}$, we omit duplicate shunt capacitance from the transverse branches.

We approximate the scalar potential and longitudinal inductance using local 2-D cross sections. This quasi-transverse-electromagnetic localization is an approximation independent of the exact geometric orthogonality in~(15). We further assume electrically small transverse dimensions and neglect phase retardation in the transverse partial inductance. Section~III quantifies each of these approximations against a nonretarded 3-D surface PEEC baseline.

\begin{figure*}[t]
    \centering
    \includegraphics[width=0.97\textwidth]{figures/fig2_tc_dg_circuit.pdf}
    \caption{TC-DG-MTL equivalent circuit across an aluminum (Al) and carbon-fiber-reinforced polymer (CFRP) seam for one wire pair. Longitudinal multiconductor transmission-line (MTL) spans (blue) share strip node voltages with transverse branches (green), while only bridged strips conduct across seam gap $g^{(q)}$. Purple arcs denote self and mutual transverse partial inductances $L_{y,pp'}$, and the bottom bar summarizes the five return-network variants. Each wire pair terminates through its own center tap $N_\nu$ and vertical riser pin $L_{\mathrm{gnd}}$, giving four taps across the two wire pairs.\label{fig:circuit}}
\end{figure*}

\subsubsection{Transverse branches}
At each station $x_m$ in Fig.~2, a transverse branch connects every pair of neighboring strip centers. Its tributary patch extends halfway to each adjacent station on the same panel. Let $d_{l,m}$ and $d_{r,m}$ be the distances to these same-panel neighbors on the left and right, with a missing neighbor contributing zero ($d_{l,m}=0$ at $x_0$ and $x_{sR}^{(q)}$; $d_{r,m}=0$ at $x_{M-1}$ and $x_{sL}^{(q)}$). The patch spans $[x_{m,\mathrm{lo}},x_{m,\mathrm{hi}}]=[x_m-d_{l,m}/2,\,x_m+d_{r,m}/2]$, with axial width and centroid
[OCR p.4]
\begin{align}
    \Delta x_m &= x_{m,\mathrm{hi}} - x_{m,\mathrm{lo}}=(d_{l,m}+d_{r,m})/2, \nonumber\\
    x_{c,m} &= \frac{x_{m,\mathrm{lo}} + x_{m,\mathrm{hi}}}{2}
             = x_m + \frac{d_{r,m}-d_{l,m}}{4}.
    \label{eq:tributary}
\end{align}

These tributary intervals partition each panel without overlap, giving $\sum_m\Delta x_m=L_{\mathrm{tot}}-\sum_q g^{(q)}$.

Branch $p=(m,k)$ runs from strip $k+1$ to strip $k$ over $S_p=[x_{m,\mathrm{lo}},x_{m,\mathrm{hi}}]\times[y_k,y_{k+1}]$, with length $s_p=y_{k+1}-y_k$. Let $\mathbf V$ collect all $N_{\mathrm{tot}}$ nodal voltages. The transverse incidence matrix $\mathbf K_y$ has $N_y=M(N_g-1)$ rows, with $(\mathbf K_y\mathbf V)_p=V_{m,k+1}-V_{m,k}=\Delta V_{y,p}$ (in the global node vector, $\mathbf K_y$ acts on the ground-strip entries and has zeros on wire and tap nodes). Testing~(14) with the transverse pulses and nodal potentials gives
[OCR p.4]
\begin{equation}
    \Delta V_{y,p} = Z_{y,\mathrm{int},p}(\omega)\,I_{y,p} + j\omega\sum_{p'=1}^{N_y} L_{y,pp'}\,I_{y,p'},
    \label{eq:branch_vi}
\end{equation}

where $Z_{y,\mathrm{int},p}=Z_{s,y}^{(m)}s_p/\Delta x_m$ is the transverse sheet impedance times the number of squares. The partial inductance between transverse patches $S_p$ and $S_{p'}$~[18, 19] is
[OCR p.4]
\begin{equation}
    L_{y,pp'} = \frac{\mu_0}{4\pi}\,s_p s_{p'}\,\overline{\left(\frac{1}{R}\right)}_{S_p\times S_{p'}},
    \label{eq:Ly}
\end{equation}

where the overbar denotes the double area average of $1/|\mathbf r-\mathbf r'|$ over $S_p\times S_{p'}$. We precompute the real symmetric matrix $\mathbf L_y$ for each patch grid via $1/R=(2/\sqrt{\pi})\int_0^\infty\exp(-u^2R^2)\,\mathrm du$, using ten Gauss--Legendre points per decade of $u$ and integrating the singular self-patch tail analytically.

Collecting all transverse branch currents $\mathbf I_y$ gives $\mathbf K_y\mathbf V=\mathbf Z_y\mathbf I_y$, where
[OCR p.4]
\begin{equation}
    \mathbf{Z}_y(\omega) = \mathbf{Z}_{y,\mathrm{int}}(\omega) + j\omega\mathbf{L}_y.
    \label{eq:Zy_mat}
\end{equation}

The net transverse currents leaving the strip nodes are $\mathbf K_y^T\mathbf I_y$. Eliminating $\mathbf I_y$ yields the transverse nodal admittance
[OCR p.4]
\begin{equation}
    \mathbf{Y}_{y,n}(\omega) = \mathbf{K}_y^T\mathbf{Z}_y(\omega)^{-1}\mathbf{K}_y.
    \label{eq:Yperp}
\end{equation}

To isolate each modeling ingredient, we compare five return-network variants on the same strip grid: Seg-DG ($\mathbf Y_{y,n}=\mathbf0$ with end stars), Sheet impedance only ($\mathbf L_y=\mathbf0$), Self-inductance only (diagonal $\mathbf L_y$), Intra-station coupling (block-diagonal $\mathbf L_y$ within each station $x_m$), and Full TC-DG-MTL (dense $\mathbf L_y$ across all stations).

\subsection{Assembly and Port Quantities}
\subsubsection{Bridges and current balance}
Fastener $f$ spans strips $\mathcal B_f$ of total width $w_f=\sum_{k\in\mathcal B_f}w_k$. We distribute its contact impedance $Z_{c,f}=R_{c,f}+j\omega L_{c,f}$ across seam $q$ by adding $\Delta Z^{\mathrm{lon}}_{c,k}=(Z_{c,f}/g^{(q)})(w_f/w_k)$ to the corresponding diagonal entries in~(10). These parallel strip contributions recover $Z_{c,f}$ when the potential is uniform across each end of the bridge, an approximation that omits local current crowding around bolt holes.

At an interior strip node $(m,k)$ away from wire terminals, Kirchhoff's current law (KCL) enforces
[OCR p.4]
\begin{equation*}
I_{R,k}^{(m-1)}+I_{L,k}^{(m)}+I_{y,(m,k-1)}-I_{y,(m,k)}=0,
\end{equation*}

where $I_L$ and $I_R$ denote inward longitudinal span currents at the left and right span ends. At the left bank of a seam, an unbridged strip has no outgoing seam-span term $I_{L,k}^{(m)}$, so the incident longitudinal current diverts entirely into the adjacent transverse branches. A bridged strip retains its seam-span current. The same balance holds at the right bank with left and right interchanged.

\subsubsection{Four-wire benchmark and surface PEEC baseline}
At each end of a wire pair in the four-wire benchmark, both wires connect to a common center tap through individual loads $R_L$ and short horizontal arms of inductance $L_{\mathrm{arm}}=\frac{\mu_0 d_w}{4\pi}[\ln(d_w/r_a)-1]$, where $d_w$ is the intra-pair wire spacing and $r_a=0.055$\,mm is the riser radius. A vertical riser pin of inductance $L_{\mathrm{gnd}}=\frac{\mu_0h}{2\pi}[\ln(2h/r_a)-1]$ connects each tap to strips within a 5-mm tap window $w_t$, giving strip $k$ an admittance $(w_k/w_t)/(j\omega L_{\mathrm{gnd}})$. Assembling all terminal admittances into $\mathbf Y_{\mathrm{term}}$ and Norton sources into $\mathbf I_{\mathrm{src}}$ gives
[OCR p.4]
\begin{align}
    \mathbf{Y}_{\mathrm{TC\text{-}DG}}(\omega)\mathbf{V}(\omega) &= \mathbf{I}_{\mathrm{src}}(\omega), \label{eq:Yglob}\\
    \mathbf{Y}_{\mathrm{TC\text{-}DG}}(\omega) &= \mathbf{Y}_{x,n}(\omega) + \mathbf{Y}_{y,n}(\omega) + \mathbf{Y}_{\mathrm{term}}(\omega). \label{eq:Ysum}
\end{align}

After diagonal equilibration and LU factorization, we recover $\mathbf I_y=\mathbf Z_y^{-1}\mathbf K_y\mathbf V$. The span-averaged longitudinal surface current density $J_{x,k}^{(m)}=(I_{L,k}^{(m)}-I_{R,k}^{(m)})/(2w_k)$ accounts for the inward sign of $I_{R,k}^{(m)}$, and $J_{y,p}=-I_{y,p}/\Delta x_m$ reflects the $-y$ branch orientation.

Ports 1--2 and 3--4 are the near and far ends of the aggressor pair, and ports 5--6 and 7--8 are the corresponding victim ports. We drive ports 1--2 with $\mathbf e_{\mathrm{CM}}=[0.5,0.5]^T$ for CM excitation or $\mathbf e_{\mathrm{DM}}=[-0.5,0.5]^T$ for differential-mode (DM) excitation, with all other source voltages set to zero. At port $\nu$ with wire voltage $V_{w,\nu}$ and tap voltage $V_{N_\nu}$, the port current is $i_\nu=(e_\nu+V_{N_\nu}-V_{w,\nu})/(R_L+j\omega L_{\mathrm{arm}})$ and the port gap voltage is $v_\nu=e_\nu-R_L i_\nu$, which includes the arm inductive drop. To isolate longitudinal MTL localization from full-plate integral coupling without changing discretization or port definitions, we also implemented an in-house nonretarded 3-D surface PEEC baseline (denoted Surface PEEC) on the identical nodal grid, replacing the analytical longitudinal spans with 3-D longitudinal partial inductances $\mathbf L_x$ and a full surface potential matrix $\mathbf P$ while sharing $\mathbf L_y$, $Z_{s,\alpha}$, $\mathbf Y_{\mathrm{term}}$, and $v_\nu$.

For ordered pair voltages $(v_1,v_2)$, let $v_c=(v_1+v_2)/2$ and $v_d=v_2-v_1$. We normalize the near- or far-end victim modal voltage ($\tau\in\{\mathrm{NE},\mathrm{FE}\}$) by the loaded aggressor drive voltage~[1, 29]:
[OCR p.5]
\begin{align}
    \mathrm{XT}_{\mathrm{CM}}^{(\tau)} &= \frac{v_{\tau,c}}{v_{\mathrm{drv},c}}, \label{eq:xt_cm}\\
    \mathrm{XT}_{\mathrm{DM}}^{(\tau)} &= \frac{v_{\tau,d}}{v_{\mathrm{drv},d}}. \label{eq:xt_dm}
\end{align}

In mixed-mode S-parameter notation~[30], for single-mode excitation and matched loads $Z_{\mathrm{CM}}=R_L/2$ and $Z_{\mathrm{DM}}=2R_L$, these ratios equal $S_{cc,\tau 1}/(1+S_{cc11})$ and $S_{dd,\tau 1}/(1+S_{dd11})$, respectively. For unequal loads, we also report the open-circuit voltage transfer ratio $H_{\mathrm{oc}}^{(\tau)}=v_{\tau,c}/V_{\mathrm{oc}}$.

\begin{proposition}[Reciprocity, Per-Frequency Passivity, and Virtual-Seam Consistency]
\label{prop:passivity}
Assume a nonsingular assembled system, finite span admittances away from modal poles, reciprocal per-unit-length matrices with positive-definite $\mathbf L_x^{\mathrm{lon}}$, nonnegative series resistance and dielectric conductivity ($\sigma_{d,\mathrm{eff}}\ge0$), real symmetric $\mathbf L_y$, positive sheet conductivities and terminal resistances, and $\Re Z_{c,f}\ge0$. Then at each real $\omega>0$, the source-free nodal admittance $\mathbf Y_{\mathrm{TC\text{-}DG}}(\omega)$ is complex symmetric and satisfies $\Re(\mathbf V^H\mathbf Y_{\mathrm{TC\text{-}DG}}\mathbf V)\ge0$ for all $\mathbf V$. Moreover, on a homogeneous panel, inserting a zero-width virtual seam ($g^{(q)}\to0$, $Z_{c,f}=0$, all strips bridged) and merging the split tributary widths across the interface recovers the continuous-panel nodal admittance on the same stations.
\end{proposition}
\begin{proof}
For any two solutions of a reciprocal MTL span, $\frac{\mathrm d}{\mathrm dx}(\mathbf v_1^T\mathbf i_2-\mathbf i_1^T\mathbf v_2)=0$ by the telegrapher equations, so inward end currents yield a complex-symmetric two-port span admittance. Because $\mathbf L_x^{\mathrm{lon}}$ is real symmetric positive definite and $\sigma_{d,\mathrm{eff}}\ge0$, $\mathbf G_x^{\mathrm{lon}}=\mu_0\sigma_{d,\mathrm{eff}}(\mathbf L_x^{\mathrm{lon}})^{-1}$ is positive semidefinite. The real power entering span $m$ equals
[OCR p.5]
\begin{equation*}
\tfrac12\int_0^{\ell_m}\!\bigl(\mathbf i^H\Re\mathbf Z_x^{\mathrm{lon}}\mathbf i+
\mathbf v^H\mathbf G_x^{\mathrm{lon}}\mathbf v\bigr)\,\mathrm dx\ge0,
\end{equation*}

since for skin depth $\delta_\alpha=\sqrt{2/(\omega\mu_0\sigma_\alpha)}$ and $\xi=t_g/\delta_\alpha>0$, sheet impedance~(9) gives $\Re Z_{s,\alpha}=[\sinh(2\xi)+\sin(2\xi)]/\{\sigma_\alpha\delta_\alpha[\cosh(2\xi)-\cos(2\xi)]\}>0$. In~(21), $\mathbf Z_y$ is complex symmetric, so $\mathbf Y_{y,n}$ is complex symmetric; letting $\mathbf u=\mathbf Z_y^{-1}\mathbf K_y\mathbf V$ gives $\Re(\mathbf V^H\mathbf Y_{y,n}\mathbf V)=\mathbf u^H\Re(\mathbf Z_{y,\mathrm{int}})\mathbf u\ge0$. Adding reciprocal passive terminations $\mathbf Y_{\mathrm{term}}$ preserves symmetry and nonnegativity. Finally, when $g^{(q)}\to0$ with $Z_{c,f}=0$ and all strips bridged on a uniform panel, the zero-length seam span reduces to node identification while restoring the merged tributary patch width $\Delta x_{m_L}+\Delta x_{m_R}$ reproduces the continuous-plate $\mathbf Z_y$ and $\mathbf Y_{x,n}$.
\end{proof}

\begin{table}[t]
\centering
\caption{Comparison of Longitudinal and Return-Path Formulations\label{tab:operators}}
\renewcommand{\arraystretch}{1.08}
\setlength{\tabcolsep}{2.2pt}
\footnotesize
\begin{tabular*}{\columnwidth}{@{\extracolsep{\fill}}lll@{}}
\toprule
\textbf{Method} & \textbf{Along the line} & \textbf{Return network} \\
\midrule
Seg-DG (from~[1]) & Analytical MTL & End ties only \\
Surface PEEC~[12, 20] & 3-D partial inductances & 2-D surface currents \\
PEEC--TL~[22, 23] & Uniform TL spans & Regional PEEC blocks \\
GMTL--MPIE~[24, 25] & Generalized MTL & Surface MPIE \\
\textbf{Full TC-DG-MTL} & Analytical MTL & Same-plate $\mathbf L_y$ \\
\bottomrule
\end{tabular*}\\[2pt]
\parbox{\columnwidth}{\scriptsize MTL: multiconductor transmission line; PEEC: partial element equivalent circuit; TL: transmission line; GMTL--MPIE: generalized MTL with mixed-potential integral equation.}
\end{table}

Table~II contrasts this direction-based decomposition on a single plate with the region-based decomposition in PEEC--TL hybrids~[22, 23]. Dense elimination of transverse currents and global nodal solution scale as $O(N_y^3+N_{\mathrm{tot}}^3)$, while Intra-station coupling reduces the elimination step to $O(MN_g^3)$. Section~III also evaluates restricting transverse branches to local seam windows on longer panels.

\section{Four-Wire Numerical Benchmarks}
\label{sec:num}
We now evaluate whether local transverse paths resolve the seam crosstalk error of Seg-DG and how much accuracy depends on transverse mutual inductance across stations. The four lossless wires in Table~III run in air from $x=20$ to $220$\,mm at $y=\{-11.1,-8.9,8.9,11.1\}$\,mm: the aggressor pair (ports 1--4) is centered at $y=-10$\,mm and the victim pair (ports 5--8) at $y=+10$\,mm, each above a 5-mm tap centered at $y=\pm10$\,mm. All numerical seams in this section have a 2-mm gap and use no fitted parameters.

The single Al--CFRP seam at $x=120$\,mm has two edge bridges at $y=\pm40$\,mm (S1), one central bridge at $y=0$ (S2), or three asymmetric bridges at $y=-45,10,45$\,mm (S3). Case M1 shifts the S1 seam to $x=70$\,mm. In the double-seam Al--CFRP--Al cases, the first seam at $x=80$\,mm uses the S1 bridges, and the second seam at $x=160$\,mm places bridges at $y=\pm40$\,mm (M2), $0$ (M3), or $\pm10$\,mm (M4). A continuous Al--CFRP control retains all strips and transverse cells across a 2-mm transition whose longitudinal sheet impedance is the arithmetic mean of the two materials.

Altair FEKO 2020~[17] provides 274 case--frequency samples on Mesh-1 (226 heterogeneous samples through 300\,MHz summarized in Table~IV, 32 high-frequency extensions above 300\,MHz, and 16 homogeneous controls), nine samples on the finer Mesh-2, and 62 samples for the power-to-controller area network (CAN) harness in Section~\mbox  {III-C}. Six additional 100-MHz FEKO runs use explicit $50\,\Omega$ segment loads (\texttt{LZ}) for surface-current extraction. Both FEKO (\texttt{SK} mode~3) and TC-DG-MTL apply the scalar thin-sheet impedance~(9). Near the seam, FEKO issues \mbox{\texttt{WARNING 2757}} where the 1.5-mm sheet thickness is comparable to a 1.12-mm triangle edge; consequently, these numerical benchmarks test agreement within the shared thin-sheet model rather than 3-D finite-thickness joint effects.

\begin{table}[t]
\centering
\caption{Four-Wire Numerical Benchmark Parameters\label{tab:geom}}
\renewcommand{\arraystretch}{1.08}
\setlength{\tabcolsep}{3.5pt}
\footnotesize
\begin{tabular*}{\columnwidth}{@{\extracolsep{\fill}}lll@{}}
\toprule
\textbf{Item} & \textbf{Baseline} & \textbf{Variation} \\
\midrule
Plate & $240\times120\times1.5$\,mm$^3$ & 2-mm gap, 5-mm bridges \\
Wires & $r_w=0.55$\,mm, $h=4$\,mm & $h=8$\,mm \\
Ports & $50\,\Omega$, 5-mm taps & $200\,\Omega$ \\
Grid & $N_g=48$, $M=20$ (S1--S3) & $M=22$ (M1), $23$ (M2--M4) \\
Al / CFRP & $24$\,MS/m / $16.5$\,kS/m & CFRP $2$ or $40$\,kS/m \\
Bridge & 6061-T6 Al & $R_c=50$ and $500$\,m$\Omega$ (dc) \\
\bottomrule
\end{tabular*}\\[2pt]
\parbox{\columnwidth}{\scriptsize Al: aluminum; CFRP: carbon-fiber-reinforced polymer; dc: direct current.}
\end{table}

\subsection{Crosstalk, Discretization, and Computational Cost}
Fig.~3 compares frequency responses across representative single- and double-seam cases. At each matched frequency, we form the complex transfer ratio $\eta=H_{\mathrm{model}}/H_{\mathrm{ref}}$ for the same case, mode, and port. Table~IV averages $|20\log_{10}|\eta||$ and $|\arg\eta|$ with equal weight per sample and phase wrapped to $[-180^\circ,180^\circ]$.

\begin{figure*}[t]
    \centering
    \includegraphics[width=0.94\textwidth]{figures/fig10p_master_validation.pdf}
    \caption{Crosstalk for Seg-DG, Sheet impedance only, Self-inductance only, and Full TC-DG-MTL compared with FEKO~[17] method-of-moments (MoM) Mesh-1 results. (a), (d) S1 common-mode (CM) near-end crosstalk (NEXT) magnitude and phase, including both intermediate transverse variants for clarity. (b) S2 CM NEXT magnitude. (c), (f) M3 CM NEXT magnitude and phase through 500\,MHz, with shading marking frequencies above 300\,MHz. (e) M1 differential-mode (DM) NEXT magnitude. Full TC-DG-MTL tracks FEKO closely through 300\,MHz, whereas magnitude and phase errors grow above 300\,MHz.\label{fig:master}}
\end{figure*}

\begin{table*}[t]
\centering
\caption{Mean Absolute Magnitude and Phase Errors Relative to FEKO~[17] Mesh-1 Through 300\,MHz\label{tab:acc}}
\renewcommand{\arraystretch}{1.06}
\setlength{\tabcolsep}{4.0pt}
\footnotesize
\begin{tabular*}{0.98\textwidth}{@{\extracolsep{\fill}}llcccc@{}}
\toprule
\textbf{Case and sample count} & \textbf{Model} & \textbf{NEXT (dB)} & \textbf{FEXT (dB)} & \textbf{Peak (dB)} & \textbf{NEXT phase (deg)} \\
\midrule
\multirow{6}{*}{S1 (22, CM)}
 & Seg-DG ($\mathbf{Y}_{y,n}=\mathbf{0}$) & 12.95 & 12.89 & 20.10 & $22.7$ \\
 & Sheet impedance only & 4.71 & 4.21 & 7.94 & $5.5$ \\
 & Self-inductance only & 2.15 & 1.96 & 3.34 & $2.7$ \\
 & Intra-station coupling$^*$ & 0.38 & 0.31 & 0.78 & $1.1$ \\
 & Surface PEEC & 0.90 & 0.86 & 1.05 & $1.0$ \\
 & Full TC-DG-MTL & 0.39 & 0.31 & 0.96 & $0.8$ \\
\midrule
S1, S2, M1--M3 (110, CM) & Seg-DG / Full TC-DG-MTL & 14.55 / 0.73 & 14.65 / 0.60 & 45.18 / 2.69 & $26.6$ / $1.6$ \\
S1, S2, M1--M3 (110, DM) & Seg-DG / Full TC-DG-MTL & 6.63 / 0.37 & 8.65 / 0.78 & 13.27 / 1.40 & $5.5$ / $2.2$ \\
S2 (22, CM) & Seg-DG / Full TC-DG-MTL & 16.51 / 1.22 & 16.22 / 1.02 & 23.57 / 2.69 & $24.6$ / $2.3$ \\
Continuous (10, CM) & Seg-DG / Full TC-DG-MTL & 1.53 / 0.16 & 1.20 / 0.04 & 2.53 / 0.36 & $5.5$ / $1.4$ \\
\midrule
Variations (95, CM)$^\dagger$ & Seg-DG / Full TC-DG-MTL & 12.81 / 0.32 & 13.22 / 0.35 & 22.22 / 1.45 & $22.6$ / $0.8$ \\
Variations (95, DM)$^\dagger$ & Seg-DG / Full TC-DG-MTL & 5.52 / 0.44 & 7.09 / 0.99 & 12.26 / 1.95 & $5.6$ / $1.9$ \\
\midrule
M2 / M4 (11 each, CM)$^\ddagger$ & Seg-DG / Full TC-DG-MTL & 8.17--24.09 / 0.63--0.70 & 9.06--23.72 / 0.53--0.57 & 47.76 / 1.40 & 1.4--2.0 \\
Power-to-CAN $H_{\mathrm{oc}}$ (62) & Seg-DG / Full TC-DG-MTL & 9.67--12.03 / 0.41--0.52 & 9.41--11.80 / 0.31--0.41 & 16.36 / 1.95 & 0.9--1.2 \\
Power-to-CAN loaded XT (62) & Seg-DG / Full TC-DG-MTL & 8.80--9.90 / 0.39--0.50 & 8.53--9.66 / 0.29--0.39 & 15.00 / 1.94 & 1.1--1.4 \\
\bottomrule
\end{tabular*}\\[2pt]
\parbox{0.98\textwidth}{\scriptsize CM: common mode; DM: differential mode; NEXT: near-end crosstalk; FEXT: far-end crosstalk; PEEC: partial element equivalent circuit; CAN: controller area network; $H_{\mathrm{oc}}$: open-circuit voltage transfer ratio; XT: loaded crosstalk ratio~(24)--(25). Peak is the largest magnitude error at either end. In the last three rows, ranges span two case means and phase values are for Full TC-DG-MTL only. $^*$Intra-station coupling retains $1/M$ of $\mathbf L_y$ entries. $^\dagger$Seven variations cover two $R_c$ values, S3, $h$, $R_L$, and two CFRP conductivities (Table~III). $^\ddagger$M2 shares 11 frequencies with the 110-sample main group, and M4 adds 11 samples, totaling 226 heterogeneous Mesh-1 samples through 300\,MHz.}
\end{table*}

\subsubsection{Transverse paths and mutual inductance}
On S1 and S2, Seg-DG gives mean CM NEXT magnitude errors of 12.95 and 16.51\,dB, respectively. Adding the full transverse network while retaining both end stars ($1$\,m$\Omega$ per arm) lowers these errors to 0.41 and 1.21\,dB, and removing the stars yields 0.39 and 1.22\,dB. Thus, providing local transverse conduction paths accounts for the dominant error reduction.

Holding transverse connectivity fixed on S1, Sheet impedance only gives a 4.71\,dB mean error, and Self-inductance only reduces it to 2.15\,dB. At $M=20$ stations, Intra-station coupling and Full TC-DG-MTL give nearly identical mean errors of 0.38 and 0.39\,dB (phase errors of $1.1^\circ$ and $0.8^\circ$). To explain this similarity, we use the Full TC-DG-MTL currents at 100\,MHz to evaluate the normalized magnetic energy quadratic forms $\mathbf I_y^H\mathbf L_y^{(\cdot)}\mathbf I_y/|i_1+i_2|^2$ for each partitioned block $\mathbf L_y^{(\cdot)}$ of $\mathbf L_y$. The self and intra-station mutual blocks contribute 2.728 and 3.168\,nH, whereas the same-bank and opposite-bank inter-station blocks contribute 3.234 and $-3.765$\,nH, largely canceling on this 20-station grid.

\subsubsection{Frequency range}
Across S1, S2, and M1--M3 (22 frequencies each from 0.3 to 300\,MHz), mean CM NEXT and far-end crosstalk (FEXT) magnitude errors drop from 14.55 and 14.65\,dB with Seg-DG to 0.73 and 0.60\,dB with Full TC-DG-MTL, while mean phase errors drop from $26.6^\circ$ and $23.9^\circ$ to $1.6^\circ$ and $0.7^\circ$. Over the 40 samples above 100\,MHz, Full TC-DG-MTL mean CM NEXT errors rise to 1.01\,dB and $2.9^\circ$, peaking at 2.69\,dB and $12.5^\circ$ on S2 at 300\,MHz.

We set 300\,MHz as the upper benchmark frequency for these 240-mm panels ($L_{\mathrm{tot}}\simeq0.24\lambda$). Above 300\,MHz on M3, CM NEXT phase error grows from $9.4^\circ$ at 300\,MHz to $21.2^\circ$ at 350\,MHz, $49.4^\circ$ at 400\,MHz, and $177.1^\circ$ at 500\,MHz, where magnitude error reaches 6.41\,dB. On M1, DM NEXT magnitude error averages 0.34\,dB through 300\,MHz and reaches 3.10\,dB at 500\,MHz.

\subsubsection{Mesh and station spacing}
At 10, 100, and 300\,MHz on S1, S2, and M3, refining FEKO from Mesh-1 to Mesh-2 shifts CM NEXT by 0.22--0.65\,dB. Against Mesh-2, the mean absolute discrepancy of Full TC-DG-MTL decreases from 1.09 to 0.70\,dB and from $3.3^\circ$ to $3.0^\circ$, although phase discrepancies increase at three of the nine points and 300-MHz magnitude discrepancies remain 0.62, 2.05, and 1.76\,dB. Two MoM meshes do not establish asymptotic mesh convergence, and sub-decibel differences among Intra-station coupling (0.38\,dB), Full TC-DG-MTL (0.39\,dB), and Surface PEEC (0.90\,dB) in Table~IV lie within this reference discretization uncertainty.

Varying the TC-DG-MTL grid independently at $M=20$, doubling $N_g$ from 48 to 96 with fixed 5-mm bridge and tap widths changes CM NEXT by at most 0.094\,dB on S1 and 0.232\,dB on S2 across the same three frequencies. At $N_g=48$, increasing $M$ from 20 to 36 reduces S2 discrepancies against Mesh-2 from 0.49/0.54/2.05 to 0.09/0.20/1.62\,dB, while S1 discrepancies change from 0.02/0.06/0.62 to 0.29/0.13/0.41\,dB. Station spacing also affects Intra-station coupling: at 300\,MHz, the difference between Intra-station coupling and Full TC-DG-MTL shifts from $+0.18$ to $-0.93$\,dB on S1 and from $+0.06$ to $-0.23$\,dB on S2 as $M$ increases from 20 to 36, because narrower tributary patches transfer more magnetic coupling into inter-station terms.

\subsubsection{Implementation checks}
On S1 at 1, 10, 100, and 300\,MHz, the relative KCL residual stays below $4\times10^{-11}$, and the assembled admittance has a relative symmetry residual below $10^{-14}$ (the code symmetrizes each longitudinal span block before assembly while keeping the raw transverse block, so this check verifies global assembly rather than raw modal symmetry). The minimum eigenvalue of $\Re\mathbf Y_{\mathrm{TC\text{-}DG}}$ is $-3.31\times10^{-14}$\,S at 1\,MHz and positive at the higher frequencies. On homogeneous Al, clipping transverse tributary widths at a virtual 2-mm seam alters CM NEXT by less than $10^{-6}$\,dB, whereas exact algebraic equivalence in Proposition~1 holds when merged tributary widths are restored.

\begin{table}[t]
\centering
\caption{Solver Timings and Matrix Storage\label{tab:perf}}
\renewcommand{\arraystretch}{1.08}
\setlength{\tabcolsep}{1.6pt}
\scriptsize
\begin{tabular*}{\columnwidth}{@{\extracolsep{\fill}}lcccc@{}}
\toprule
\multicolumn{5}{@{}l}{\textbf{(a) 0.24-m S1 Panel at 100\,MHz ($N_g=48$)}} \\
\textbf{Solver} & \textbf{Nodes / Br.} & \textbf{Static / Nodal} & \textbf{Setup} & \textbf{Time / freq.} \\
\midrule
FEKO Mesh-1 & 7,092 unks. & --- & --- & 45.7\,s \\
FEKO Mesh-2 & 20,902 unks. & --- & --- & 1,676\,s \\
Surface PEEC & 1,036 / 1,876 & 21.6 / 16.4\,MiB & 9.00\,s & 0.885\,s \\
Full TC-DG-MTL & 1,036 / 940 & 6.7 / 16.4\,MiB & 3.20\,s & 0.305\,s (2.9$\times$) \\
Intra-station & 1,036 / 940 & 6.7 / 16.4\,MiB & --- & 0.162\,s (5.5$\times$) \\
\midrule
\multicolumn{5}{@{}l}{\textbf{(b) Seam-Windowed Scaling at 10\,MHz (Surface PEEC / Full TC-DG-MTL)$^*$}} \\
\textbf{Length} & \textbf{Nodes} & \textbf{Static (MiB)} & \textbf{Setup (s)} & \textbf{Time / freq. (s)} \\
\midrule
$0.24$\,m & 556 / 500 & 5.9 / 1.3 & 2.26 / 0.44 & 0.132 / 0.058 (2.3$\times$) \\
$0.48$\,m & 1,116 / 556 & 24.5 / 1.6 & 10.3 / 0.59 & 1.116 / 0.053 (21$\times$) \\
$0.96$\,m & 2,236 / 556 & 100.2 / 1.6 & 46.7 / 0.58 & 7.864 / 0.050 (156$\times$) \\
$1.44$\,m & 3,356 / 556 & 227.1 / 1.6 & 112 / 0.61 & 27.98 / 0.053 (525$\times$) \\
\bottomrule
\end{tabular*}\\[2pt]
\parbox{\columnwidth}{\scriptsize All runs executed on an AMD EPYC 9654 host. FEKO times are from separate batch jobs with different timing logs and are excluded from speedup ratios. Python times are medians of warm single-threaded runs (five runs in (a); three Surface PEEC and five Full TC-DG-MTL runs in (b)). Br.: branches before elimination; unks.: RWG unknowns. Intra-station reuses the Full TC-DG-MTL $\mathbf L_y$ setup. $^*$Part (b) uses $N_g=24$ and 10-mm bridges and taps; ratios compare per-frequency Python solve times relative to Surface PEEC.}
\end{table}

\subsubsection{Computational cost}
Table~V compares single-threaded Python implementations on the same AMD EPYC 9654 host. At 100\,MHz on the 0.24-m panel ($N_g=48$), both Surface PEEC and Full TC-DG-MTL factor a 1,036-node system; median per-frequency assembly and solve times are 0.885 and 0.305\,s (2.9$\times$ speedup, or 5.5$\times$ with Intra-station coupling). Static storage counts $\mathbf L_x$, $\mathbf L_y$, and $\mathbf P$ for Surface PEEC versus $\mathbf L_y$ alone for Full TC-DG-MTL, with peak Python memory allocations of 166.3 and 98.9\,MiB.

The length-scaling study at 10\,MHz [Table~V(b)] places transverse stations only within 99\,mm of each seam bank and at the wire and panel ends, capping each neighbor distance $d_{l,m}$ or $d_{r,m}$ in~(17) at 60\,mm before halving. On the 1.44-m panel, transverse patches cover 358 of 1,438\,mm of sheet while analytical MTL spans cover the entire length, so the 525$\times$ speedup reflects both analytical span propagation and fewer global nodes (3,356 Surface PEEC nodes versus 556 Full TC-DG-MTL nodes). Varying the seam-window half-width from 60 to 240\,mm shifts CM NEXT by at most 0.045\,dB and $0.045^\circ$, and subdividing the outer wire runs into 10, 20, or 40 stations changes CM NEXT by less than 0.0064\,dB and $0.004^\circ$, while agreeing with full-panel Surface PEEC within 0.24/0.25\,dB and $0.19^\circ/0.13^\circ$ for NEXT/FEXT (no 1.44-m MoM reference was run).

\subsubsection{Reduction of the Surface PEEC model}
Table~VI separates operator-reduction differences relative to Surface PEEC (R0) from discrepancies relative to FEKO Mesh-1. Stage R1 replaces R0's 3-D potential matrix $\mathbf P$ with local cross-sectional span capacitances, and R2 additionally localizes longitudinal partial inductances $\mathbf L_x$, shifting CM NEXT relative to R1 by 0.63 and 0.53\,dB on average for S1 and S2. Notice that on S1, moving from R1 to R2 increases the difference from R0 (0.15 to 0.50\,dB) while reducing the discrepancy against FEKO Mesh-1 from 1.06 to 0.42\,dB. Thus, Full TC-DG-MTL's slightly smaller Mesh-1 error than Surface PEEC in Table~IV reflects partial cancellation between longitudinal localization and thin-sheet discretization differences rather than higher physical fidelity. Replacing the localized lumped spans of R2 with exact analytical MTL spans (R3) alters NEXT and FEXT by less than 0.024\,dB and matches our main Full TC-DG-MTL code within $2\times10^{-9}$ relative complex difference.

\begin{table}[t]
\centering
\caption{Surface PEEC Operator-Reduction Tests on S1 / S2 at 1, 10, 30, 100, 200, and 300\,MHz\label{tab:topdown}}
\renewcommand{\arraystretch}{1.08}
\setlength{\tabcolsep}{1.6pt}
\scriptsize
\begin{tabular*}{\columnwidth}{@{\extracolsep{\fill}}lcccc@{}}
\toprule
\textbf{Stage (S1 / S2)} & \textbf{vs. R0 (dB)} & \textbf{Max R0} & \textbf{vs. R0 (deg)} & \textbf{vs. MoM} \\
\midrule
R0, Surface PEEC & 0.00 / 0.00 & 0.00 / 0.00 & $0.00$ / $0.00$ & 0.92 / 1.52 \\
R1$_{\mathrm{gap}}$, interbank $\mathbf C$ cut & 0.06 / 0.18 & 0.25 / 0.82 & $0.10$ / $0.54$ & 0.98 / 1.69 \\
R1, local $\mathbf C$ & 0.15 / 0.35 & 0.60 / 1.53 & $0.64$ / $1.89$ & 1.06 / 1.86 \\
R2, local $\mathbf C,\mathbf L_x$ & 0.50 / 0.48 & 0.79 / 0.86 & $0.84$ / $1.57$ & 0.42 / 1.33 \\
R3, analytical MTL & 0.50 / 0.48 & 0.79 / 0.84 & $0.84$ / $1.57$ & 0.42 / 1.32 \\
\midrule
R4a, same-bank $\mathbf L_y$ & 1.76 / 0.34 & 2.37 / 0.57 & $2.17$ / $0.64$ & 0.90 / 1.80 \\
R4b, intra-station $\mathbf L_y$ & 0.11 / 0.04 & 0.35 / 0.10 & $0.44$ / $0.11$ & 1.02 / 1.48 \\
R4c, diagonal $\mathbf L_y$ & 2.30 / 0.12 & 3.07 / 0.24 & $2.89$ / $0.71$ & 3.22 / 1.57 \\
\bottomrule
\end{tabular*}\\[2pt]
\parbox{\columnwidth}{\scriptsize Columns 2, 3, and 5 are in decibels; Columns 2, 4, and 5 report mean absolute common-mode (CM) near-end crosstalk (NEXT) differences relative to R0 (Surface PEEC) or FEKO Mesh-1 method of moments (MoM). Column 3 gives the maximum magnitude difference from R0 over NEXT and far-end crosstalk (FEXT). Stages R1$_{\mathrm{gap}}$ and R4a--c each perturb R0 alone.}
\end{table}

Stages R4a--c perturb only $\mathbf L_y$ inside R0 while keeping full 3-D $\mathbf L_x$ and $\mathbf P$. Retaining only same-bank mutual inductances in $\mathbf L_y$ (zeroing opposite-bank cross-seam terms, R4a) changes CM NEXT by 1.76\,dB on S1 and 0.34\,dB on S2, whereas keeping only intra-station blocks (R4b) changes R0 by just 0.11 and 0.04\,dB. Reducing $\mathbf L_y$ to its diagonal self-inductances (R4c) raises the S1 difference from R0 to 2.30\,dB (3.22\,dB against MoM), whereas S2 changes by only 0.12\,dB because its single central bridge already aligns the return path beneath the wires without long lateral detours.

Stage R1$_{\mathrm{gap}}$ removes all 230,400 interbank mutual capacitances in R0 by adding each off-diagonal $C_{ij}$ to both corresponding diagonals before zeroing $C_{ij}=C_{ji}=0$. At 300\,MHz, CM NEXT shifts by 0.25/0.82\,dB on S1/S2; restricting this cut to the two strip rows bordering the seam (2,304 pairs) yields only 0.047/0.078\,dB and $0.08^\circ/0.27^\circ$. Lumped across-gap sheet capacitance therefore alters CM NEXT by less than 0.08\,dB through 300\,MHz.

\begin{figure*}[t]
    \centering
    \includegraphics[width=0.86\textwidth]{figures/fig10p_currents_2x2.pdf}
    \caption{Surface current density $|\mathbf J_s|$ across aluminum (Al) and carbon-fiber-reinforced polymer (CFRP) panels under common-mode (CM) excitation at 100\,MHz. Panels (a), (b) compare FEKO~[17] method of moments (MoM) and Full TC-DG-MTL on S1, and (c), (d) compare them on M3 on a shared logarithmic magnitude scale. White dark-edged arrows show phase-aligned direction where $|\mathbf J_s|$ is at least 1.5\% of each panel's peak, with lengths scaled monotonically in $|\mathbf J_s|^{0.35}$. Full TC-DG-MTL captures global return-current diversion toward the bridges, while local near-seam current gradients remain smoother than in MoM.\label{fig:currents}}
\end{figure*}

\subsection{Return Currents, Bridge Position, and Material Properties}
To verify that port-level accuracy stems from physically consistent return-current redistribution and captures design-trend sensitivity to fastener placement and joint properties, we inspect surface currents, fixed-area bridge relocation, and material sweeps. Fig.~4 compares cell-averaged FEKO currents with Full TC-DG-MTL under CM excitation with eight $50\,\Omega$ loads at 100\,MHz. The relative complex error $|I_{\mathrm{TC}}-I_{\mathrm{FEKO}}|/|I_{\mathrm{FEKO}}|$ in total return current is 0.44\% on S1 at $x=60$\,mm and 1.39\% on M3 at $x=50$\,mm. Across the two S1 bridges, FEKO gives 3.772 and 2.340\,mA versus 3.790 and 2.291\,mA from Full TC-DG-MTL (complex errors of 0.63\% and 2.13\% on S1, and 1.52\%, 1.40\%, and 1.08\% on the three M3 bridges). Local current-density errors are larger: transverse profiles integrated over 10-mm seam banks exhibit relative $L_2$ errors of 10.5\%--21.9\%, and on S3 the weak bridge at $y=+45$\,mm carries 0.413\,mA in Full TC-DG-MTL versus 0.522\,mA in FEKO (20.9\% complex error, compared with $\le3.36\%$ on the bridges at $-45$ and $+10$\,mm). Agreement in total bridge current therefore does not guarantee accurate local edge current density.

\begin{figure*}[t]
    \centering
    \includegraphics[width=0.96\textwidth]{figures/fig10p_causal_m2m4.pdf}
    \caption{Effect of moving the second-seam bridge pair inward from $y=\pm40$\,mm (M2) to $y=\pm10$\,mm (M4) at fixed bridge area. (a) Common-mode (CM) near-end crosstalk (NEXT) magnitude compared with FEKO~[17] method of moments (MoM). (b) CM NEXT change in decibels (M4 minus M2). (c) Bridge-current magnitudes $|I_b|$ at 100\,MHz grouped by case and by first seam (S1) and second seam (S2). Full TC-DG-MTL reproduces the FEKO coupling reduction, whereas Seg-DG predicts an increase.\label{fig:causal}}
\end{figure*}

Fig.~5 tests fixed-area bridge relocation by moving only the two second-seam bridges from $y=\pm40$\,mm (M2) to $y=\pm10$\,mm (M4). At 100\,MHz, the inward move reduces CM NEXT by 3.23\,dB in FEKO and 3.24\,dB in Full TC-DG-MTL, whereas Seg-DG predicts a 4.99\,dB increase. Across the eight matched frequencies from 10 to 300\,MHz, FEKO gives a 3.23--5.55\,dB reduction and Seg-DG predicts a 4.99--11.26\,dB increase; Full TC-DG-MTL predicts the reduction within 0.193\,dB across those eight points (0.230\,dB over all 11 samples from 0.3 to 300\,MHz). At 100\,MHz, the second-seam bridge on the aggressor side ($y<0$) carries 62\% of the sum of the two second-seam FEKO bridge-current magnitudes in M2 and 84\% in M4, where Full TC-DG-MTL gives 5.316 and 0.887\,mA versus 5.207 and 0.993\,mA in FEKO (complex errors of 2.10\% and 10.7\%).

\begin{figure*}[t]
    \centering
    \includegraphics[width=0.88\textwidth]{figures/fig5_anisotropy_zc.pdf}
    \caption{S1 common-mode (CM) near-end crosstalk (NEXT) sensitivity to (a) unidirectional (UD) versus isotropic carbon-fiber-reinforced polymer (CFRP) conductivities and (b) aluminum (Al) or resistive bridge contact impedance ($R_c$ and $L_c$). Open markers (from 0.3\,MHz) show FEKO~[17] results for isotropic sheets and resistive sheet bridges of specified direct-current (dc) resistance $R_c$; UD anisotropic and lumped-inductance curves are Full TC-DG-MTL predictions. Resistive bridges elevate low-frequency CM NEXT, whereas conductivity anisotropy shifts coupling primarily below 30\,MHz.\label{fig:aniso}}
\end{figure*}

Because unidirectional CFRP conductivity depends strongly on fiber orientation~[31], Fig.~6(a) compares FEKO and Full TC-DG-MTL for isotropic sheets of 2, 16.5, and 40\,kS/m and plots Full TC-DG-MTL predictions for $(\sigma_x,\sigma_y)=(40,2)$ and $(2,40)$\,kS/m. The two anisotropic curves cross near 5.35\,MHz: below this frequency, longitudinal sheet resistance dominates return-path drop so higher $\sigma_x$ reduces CM NEXT, whereas above 5.35\,MHz inductive detour crowding toward the $y=\pm40$\,mm bridges makes transverse conductance $\sigma_y$ slightly more effective (these anisotropic cases lack an MoM reference). In Fig.~6(b), setting bridge conductivity $\sigma_B=g/(R_c w_f t_g)$ yields a resistive sheet bridge with dc resistance $R_c$. Relative to Al bridges, $R_c=500$\,m$\Omega$ raises 300-kHz CM NEXT by 14.23\,dB in FEKO and 14.61\,dB in Full TC-DG-MTL, while its effect falls below 0.20\,dB above 30\,MHz; adding a predicted $L_c=2$\,nH contact inductance raises high-band CM NEXT by 0.75--1.00\,dB.

\begin{figure*}[t]
    \centering
    \includegraphics[width=0.94\textwidth]{figures/fig10p_power_app.pdf}
    \caption{High-voltage (HV) power-to-controller area network (CAN) harness example across an aluminum (Al) and carbon-fiber-reinforced polymer (CFRP) seam. (a) Cross-sectional geometry, aggressor (aggr.) and victim (vict.) differential-mode (DM) and common-mode (CM) terminations, and tap nodes $N_\nu$. (b) Near-end CM open-circuit voltage transfer ratio $H_{\mathrm{oc}}$ across 25 shaded odd harmonics. (c) Periodic time-domain victim waveform reconstructed for a 400-V CM trapezoid with a 15-ns rise time, where the inset compares intact and open Seg-DG dotted waveforms in volts versus nanoseconds. Full TC-DG-MTL tracks the FEKO~[17] fault-induced peak voltage increase within 5\%.\label{fig:power_app}}
\end{figure*}

\subsection{Power-to-CAN Coupling With Unequal Loads}
\label{sec:power}
To test whether Full TC-DG-MTL extends beyond symmetric wires and matched loads to predict multi-harmonic time-domain victim transients under a fastener-open fault, Fig.~7(a) routes an unshielded power pair and a CAN signal pair across four 50-m$\Omega$ (dc) bridges at $y=\{-45,-15,15,45\}$\,mm. We compare the intact four-bridge state against an open fault on the $y=-15$\,mm bridge nearest the power pair. The power wires at $y=-18,-12$\,mm ($r_w=1.5$\,mm, $h_i=6$\,mm, $r_a=0.15$\,mm) use $50\,\Omega$ sources and $10\,\Omega$ far-end loads; the CAN wires at $y=14,16$\,mm ($r_w=0.4$\,mm, $h_i=4$\,mm, $r_a=0.055$\,mm) terminate at both ends through $60\,\Omega$ per wire to local chassis taps ($120\,\Omega$ DM, $30\,\Omega$ CM).

Terminating the eight-port FEKO admittance matrix at 31 frequencies per state (25 odd harmonics from 2.5 to 122.5\,MHz plus 0.15, 0.3, 0.6, 1, 200, and 300\,MHz), Full TC-DG-MTL achieves mean near-end $H_{\mathrm{oc}}$ errors of 0.41 and 0.52\,dB in magnitude and $1.2^\circ$ and $0.9^\circ$ in phase for the intact and faulted states, respectively (300-MHz phase errors reach $15.7^\circ$ and $11.3^\circ$). Reconstructing a periodic 2.5-MHz, 50\%-duty-cycle, 400-V CM trapezoid (15-ns rise time) from the 25 odd harmonics yields root-mean-square waveform differences of 0.012 and 0.019\,V over one 400-ns period (relative $L_2$ errors of 3.9\% and 4.7\%). Opening the $y=-15$\,mm bridge raises peak CM victim voltage from 1.244 to 1.654\,V in FEKO and from 1.199 to 1.576\,V in Full TC-DG-MTL. Increasing the Full TC-DG-MTL synthesis from 25 to 60 odd harmonics alters the peak voltages by 0.70\% and 0.39\% over 0--120\,ns.

\section{Two-Wire Measurements}
\label{sec:exp}
To test the five return-network variants on physical bolted joints, we measured single-ended four-port S-parameters across a monolithic Al plate and two bolted Al--CFRP strap assemblies. Below, we describe the coupon geometry (Fig.~8), calibration and repeatability checks, low-frequency strap-resistance estimation, and high-frequency crosstalk comparisons (Fig.~9 and Table~VII).

\subsection{Coupon and Port Definitions}
Figs.~8(a)--(c) show the measurement bench and the two bolted strap arrangements on a single seam. Two 1.0-mm-diameter enameled copper wires run 200\,mm between flange-mounted SMA jacks at $x=20$ and $220$\,mm, with wire centers at $y=\pm10$\,mm above nominal $240\times120\times1.5$\,mm plates. Preliminary C1 comparisons using the 6.0-mm nominal design height showed a systematic coupling offset and prompted a physical check of the assembled fixture, yielding the measured wire-center height $h=4.0$\,mm and seam gap $g=0.5$\,mm. We froze these measured dimensions across all models for C1, C2, and C3; C1 therefore serves as a fixture consistency check rather than an independent blind validation.

\begin{figure*}[t]
    \centering
    \includegraphics[width=0.96\textwidth]{figures/fig10p_exp_setup_thru.pdf}
    \caption{Two-wire experimental setup and through transmission across aluminum (Al) and carbon-fiber-reinforced polymer (CFRP) plates. (a) Vector network analyzer (VNA) bench with C2 supported on expanded-polystyrene (EPS) foam, with the dashed box marking the coupon region shown in (b). (b) Perspective-corrected C2 detail showing edge straps at $y=\pm40$\,mm coated with conductive silver (Ag) paste. (c) C3 with center straps at $y=0,+10$\,mm and single-ended SubMiniature version A (SMA) ports P1--P4 (arrows mark straps). (d) Four snap-on nickel--zinc (NiZn) ferrite cores per coaxial cable. (e) Measured (open symbols) and Full TC-DG-MTL (lines) through transmission $|S_{21}|$ for C1, C2, and C3, plotted with the C2/C3-session VNA calibration thru check.\label{fig:exp_setup}}
\end{figure*}

\begin{figure*}[t]
    \centering
    \includegraphics[width=0.98\textwidth]{figures/fig10p_exp_validation.pdf}
    \caption{Measured and modeled two-wire near-end crosstalk (NEXT, $S_{31}$, top) and far-end crosstalk (FEXT, $S_{41}$, bottom) across monolithic aluminum (Al, C1) and bolted Al--CFRP assemblies (C2 and C3). (a), (d) Magnitude comparing measurements (open symbols every 25th point) with Full TC-DG-MTL (lines). (b), (e) Phase for C2 and C3 against Full TC-DG-MTL (FEXT phase wrapped to $0^\circ$--$360^\circ$). (c), (f) Edge-minus-center magnitude difference in decibels (C2 minus C3, where positive values indicate stronger coupling in C2) comparing measurements with Self-inductance only and Full TC-DG-MTL using the same through-estimated strap resistance per assembly. Both transverse models capture the frequency crossover, while Self-inductance only lies closer to the high-frequency difference plateau.\label{fig:exp_val}}
\end{figure*}

\begin{table*}[t]
\centering
\caption{Mean Absolute Errors Relative to Two-Wire Measurements Across 134 Frequencies From 30 to 300\,MHz\label{tab:exp}}
\renewcommand{\arraystretch}{1.10}
\setlength{\tabcolsep}{5.0pt}
\footnotesize
\begin{tabular*}{0.98\textwidth}{@{\extracolsep{\fill}}lrrrrrrrrrr@{}}
\toprule
& \multicolumn{4}{c}{C2 (edge straps)} & \multicolumn{4}{c}{C3 (center straps)} & \multicolumn{2}{c}{C2 minus C3}\\
\cmidrule(lr){2-5}\cmidrule(lr){6-9}\cmidrule(l){10-11}
& \multicolumn{2}{c}{NEXT} & \multicolumn{2}{c}{FEXT} & \multicolumn{2}{c}{NEXT} & \multicolumn{2}{c}{FEXT} & $\Delta$NEXT & $\Delta$FEXT\\
Model & dB & deg & dB & deg & dB & deg & dB & deg & dB & dB\\
\midrule
Seg-DG & 16.60 & 27.01 & 17.21 & 20.88 & 13.47 & 14.32 & 13.66 & 6.02 & 3.13 & 3.55 \\
Sheet impedance only & 4.15 & 8.68 & 3.56 & 4.15 & 0.63 & 4.84 & 0.45 & 3.34 & 3.54 & 3.12 \\
Self-inductance only & 0.64 & 9.21 & 0.22 & 7.18 & 0.24 & 5.35 & 0.11 & 5.09 & 0.57 & 0.20 \\
Intra-station coupling & 1.70 & 9.04 & 2.12 & 9.34 & 0.14 & 6.28 & 0.07 & 6.41 & 1.67 & 2.06 \\
Full TC-DG-MTL & 0.91 & 8.39 & 1.34 & 7.95 & 0.16 & 5.95 & 0.08 & 5.76 & 1.02 & 1.41 \\
\bottomrule
\end{tabular*}\\[2pt]
\parbox{0.98\textwidth}{\scriptsize NEXT: near-end crosstalk ($S_{31}$); FEXT: far-end crosstalk ($S_{41}$). All models use the forward through estimates $R_{c,\mathrm{C2}}=0.434\,\Omega$ and $R_{c,\mathrm{C3}}=0.827\,\Omega$ per strap with $L_c=0$. The last two columns report mean absolute errors in the decibel magnitude difference $|H_{\mathrm{C2}}|/|H_{\mathrm{C3}}|$ evaluated at each frequency before averaging.}
\end{table*}

Assembly C1 uses a continuous 5052 Al plate. Assemblies C2 and C3 join 5052 Al to 3K T300 CFRP using two nominal $14\times5\times1.5$\,mm Al straps and M3 bolts, placed near the panel edges at $y=\pm40$\,mm in C2 and near the center at $y=0$ and $+10$\,mm in C3. Because surface preparation strongly affects CFRP contact resistance~[32], we abraded the mating pads to expose carbon fibers and applied conductive silver paste beneath the bolted straps and CFRP-side SMA flanges.

All five models use $N_g=48$ strips, $M=20$ stations, lossless wires, 5-mm-wide bridges spanning $x\in[119.75,120.25]$\,mm for C2 and C3, and each SMA launch modeled by a 5-mm equipotential flange tap with a 1.227-nH series pin inductance (pin radius 0.635\,mm). We set $\sigma=20$\,MS/m for the 5052 Al plates (versus 24\,MS/m for 6061-T6 Al in Section~III) and retain the nominal isotropic value $\sigma=16.5$\,kS/m from Section~III as a literature-representative woven-laminate estimate~[3, 4]; the 3K T300 coupon conductivity was not measured separately.

A Ceyear 3656D two-port vector network analyzer (VNA) drove port P1 in Fig.~8(c) while the receiver port stepped across P2, P3, and P4 with $50\,\Omega$ terminations on the two unused ports~[33]. The recorded two-port $S_{21}$ thus yields the single-ended four-port parameters $S_{21}$ (through), $S_{31}$ (NEXT), and $S_{41}$ (FEXT), whereas Section~III reported modal loaded voltage ratios~(24)--(25).

\subsection{Measurement Conditions and Repeatability}
We swept 401 logarithmically spaced frequencies from 0.3 to 300\,MHz at 0\,dBm with a 100-Hz intermediate-frequency bandwidth. To suppress outer-shield return currents, four snap-on NiZn ferrite cores (part 2436-1330, 13-mm bore) were clamped near the SMA plug on each test cable [Fig.~8(d)]. Because ferrite impedance varies with frequency~[34] and residual cable-shield current was not monitored, outer-shield bypass is not independently quantified.

We recorded C1 and C2/C3 in two same-day sessions separated by roughly 6\,h, each preceded by a two-port short--open--load--thru calibration with thru-adapter delay compensation and no isolation step. Start-of-session calibration thru checks [Fig.~8(e)] remained within 0.024\,dB of unity, and the two-port reciprocity ratio $S_{21}/S_{12}$ stayed within 0.26\,dB and $0.39^\circ$ of unity from 10 to 300\,MHz across all sweeps. Repeat sweeps on undisturbed C2 and C3 assemblies agreed within 0.05--0.11\,dB and $0.17^\circ$--$0.30^\circ$ mean absolute difference for NEXT and FEXT; however, reassembly variability (bolt torque, silver-paste spread) and multi-coupon spread were not tested.

\subsection{Aluminum Reference and Effective Strap Resistance}
In Figs.~9(a) and~(d), C1 crosstalk falls below $-80$\,dB below 1\,MHz. Over 1--300\,MHz (331 points), Full TC-DG-MTL matches C1 with mean absolute magnitude errors of 0.03\,dB for $S_{21}$ [Fig.~8(e)] and 0.16\,dB for $S_{11}$, alongside 1.04\,dB and $1.67^\circ$ for NEXT and 1.20\,dB and $3.06^\circ$ for FEXT.

For each split assembly $i\in\{\mathrm{C2},\mathrm{C3}\}$, we estimate one effective series resistance $R_{c,i}$ per strap solely from low-frequency through transmission. Let $T_i=20\log_{10}|S_{21,i}|$ and $\Delta T_i=T_i-T_{\mathrm{C1}}$, with superscript $0$ denoting Full TC-DG-MTL at zero added contact impedance. Over the 110 points $\mathcal F_L$ from 0.3 to 2\,MHz, we compute
[OCR p.12]
\begin{align}
\Delta L_i &= \underset{f\in\mathcal F_L}{\operatorname{median}}
   \big[\Delta T_i^0(f)-\Delta T_i^{\mathrm{meas}}(f)\big], \label{eq:excess}\\
R_{c,i} &= 4Z_0\big(10^{\Delta L_i/20}-1\big),\quad Z_0=50\,\Omega. \label{eq:estimated}
\end{align}

Equation~(27) models the two equal straps as a parallel pair ($R_{c,i}/2$) in series with a matched $50\,\Omega$ line, giving through transmission $[1+R_{c,i}/(4Z_0)]^{-1}$. The median excess losses $\Delta L_i$ of 0.01882 and 0.03584\,dB yield $R_{c,\mathrm{C2}}=0.434\,\Omega$ and $R_{c,\mathrm{C3}}=0.827\,\Omega$ per strap, which we apply with $L_c=0$ across all five models without using NEXT or FEXT data.

Because $\Delta L_i$ is comparable to the 0.024-dB calibration-thru residual and the $+0.0080$-dB median inter-session calibration drift over $\mathcal F_L$, this indirect estimate carries substantial relative uncertainty: substituting reverse transmission $S_{12}$ for $S_{21}$ shifts the estimates to 0.567 and 0.799\,$\Omega$ per strap (a 31\% change on C2). Furthermore, $R_{c,i}$ lumps current spreading in the CFRP~[35], unmeasured laminate conductivity offset, SMA flange resistance, and residual shield bypass; four-wire dc Kelvin measurements and dedicated joint fixtures~[5] were not performed to isolate true interface resistance.

\subsection{Crosstalk in the Two Assemblies}
Table~VII compares all five return-network variants from 30 to 300\,MHz, above both the estimation band $\mathcal F_L$ and the C2/C3 magnitude crossover. Adding transverse return paths reduces mean NEXT magnitude errors on C2 and C3 from 16.60 and 13.47\,dB with Seg-DG to 0.91 and 0.16\,dB with Full TC-DG-MTL (and from 16.61 and 13.48\,dB to 0.85 and 0.20\,dB when $R_c=0$ in both assemblies). Across the full 0.3--300\,MHz sweep (401 points), where low-frequency resistive division governs coupling, applying the forward $R_{c,i}$ estimates in Full TC-DG-MTL lowers C2 NEXT errors from 4.04\,dB and $23.12^\circ$ to 0.54\,dB and $4.07^\circ$, and C3 NEXT errors from 8.17\,dB and $29.47^\circ$ to 0.14\,dB and $2.61^\circ$ (reverse $S_{12}$ estimates yield 1.33\,dB and $3.76^\circ$ on C2 and 0.23\,dB and $3.00^\circ$ on C3).

Figs.~9(c) and~(f) plot the edge-minus-center decibel difference $\Delta H=20\log_{10}|H_{\mathrm{C2}}/H_{\mathrm{C3}}|$ for $H\in\{S_{31},S_{41}\}$. Because $R_{c,\mathrm{C3}}>R_{c,\mathrm{C2}}$, C2 exhibits weaker coupling at low frequencies where strap resistance dominates, but stronger coupling above the resistive--inductive crossover where edge detours enlarge the return loop. Log-frequency interpolation places the measured crossovers at 7.71\,MHz for NEXT and 9.78\,MHz for FEXT, compared with 7.05 and 7.41\,MHz for Full TC-DG-MTL, 9.15 and 9.70\,MHz for Self-inductance only, and 0.61\,MHz for Seg-DG. Over 30--300\,MHz, the measured mean differences are $+5.46$\,dB for NEXT ($+5.40$\,dB on the repeat sweep) and $+4.99$\,dB for FEXT. On this single-seam geometry, Seg-DG predicts the same positive sign above 30\,MHz ($+8.59$\,dB for NEXT and $+8.54$\,dB for FEXT) but overestimates the difference by 3.13 and 3.55\,dB while missing each individual assembly by 13.5--17.2\,dB. Full TC-DG-MTL predicts $+6.48$ and $+6.40$\,dB, overestimating both differences across the entire 30--300\,MHz band (mean absolute errors of 1.02 and 1.41\,dB).

Notably, Self-inductance only predicts mean 30--300\,MHz differences of $+4.92$\,dB for NEXT and $+4.79$\,dB for FEXT, yielding smaller magnitude errors on C2 (0.64\,dB NEXT, 0.22\,dB FEXT) and on C2 minus C3 (0.57 and 0.20\,dB) than both Full TC-DG-MTL and Intra-station coupling, even though C2 NEXT phase error at 300\,MHz increases from $19.93^\circ$ (Full TC-DG-MTL) to $23.50^\circ$ (Self-inductance only; Full TC-DG-MTL reaches $20.73^\circ$ on C3). Several unmodeled physical features of the bolted coupon can offset omitted transverse mutual inductance in the diagonal approximation: each $14\times5\times1.5$\,mm raised strap overlaps both panels with M3 hardware and silver-paste fillets rather than forming a coplanar 0.5-mm sheet bridge with $L_c=0$, the 1.5-mm plate thickness exceeds the 0.5-mm gap, and lumped 5-mm SMA flange taps and residual cable-shield currents perturb high-frequency return inductance and phase. Moreover, because $R_{c,\mathrm{C2}}$ and $R_{c,\mathrm{C3}}$ differ, the C2--C3 comparison reflects combined position and contact differences rather than strap position alone.

\section{Conclusion}
\label{sec:conc}
We formulated TC-DG-MTL to allow ground-return current on a segmented metal--CFRP panel to divert across coplanar strips near discrete fastener bridges while preserving analytical MTL propagation along uniform spans. Across four-wire thin-sheet MoM benchmarks through 300\,MHz, introducing local transverse conduction paths accounted for most of the 13.8-dB reduction in mean CM NEXT error over the end-tied Seg-DG baseline and reproduced the coupling reduction under fixed-area inward bridge relocation where Seg-DG predicted an increase. On bolted two-wire Al--CFRP assemblies, adding transverse paths reduced individual-assembly NEXT errors from 13.5--16.6\,dB to below 1\,dB, while Full TC-DG-MTL overestimated the 30--300\,MHz edge-minus-center NEXT difference by 1.02\,dB, Self-inductance only came closer in magnitude ($+4.92$ versus $+5.46$\,dB measured), and 300-MHz NEXT phase errors reached $19.9^\circ$--$20.7^\circ$.

This study is bounded by several limitations: the one-sided scalar thin-sheet impedance omits finite-thickness 3-D bolt and strap overlap effects, quasi-static localization restricts accuracy to roughly $L_{\mathrm{tot}}\lesssim0.24\lambda$ (300\,MHz here), two-level MoM checks leave sub-decibel solver rankings within reference uncertainty, and single-coupon VNA tests relied on indirect through-loss strap-resistance estimates without four-wire dc Kelvin measurements, reassembly trials, or separate laminate conductivity characterization. Despite these encouraging results, there is further space for improvement. Future work will couple local 3-D volumetric fastener-overlap submodels into the nodal TC-DG-MTL interface and perform multi-coupon measurements with independent four-wire dc contact characterization and direct current-probe diagnostics to isolate inter-station transverse magnetic coupling on bolted composite joints.


## References · p.14

[1] J. Lansink Rotgerink, R. Serra, and F. Leferink, “Multiconductor trans-
mission line modeling of crosstalk between cables in the presence of
composite ground planes,” IEEE Trans. Electromagn. Compat., vol. 63,
no. 4, pp. 1231–1239, Aug. 2021.
[2] I. M. De Rosa, F. Sarasini, M. S. Sarto, and A. Tamburrano, “EMC
impact of advanced carbon fiber/carbon nanotube reinforced composites
for next-generation aerospace applications,” IEEE Trans. Electromagn.
Compat., vol. 50, no. 3, pp. 556–563, Aug. 2008.
[3] C. L. Holloway, M. S. Sarto, and M. N. Johansson, “Analyzing carbon-
fiber composite materials with equivalent-layer models,” IEEE Trans.
Electromagn. Compat., vol. 47, no. 4, pp. 833–844, Nov. 2005.
[4] G. Al Achkar, L. Pichon, L. Daniel, and N. Benjelloun, “Effective
electromagnetic properties of woven fiber composites for shielding
applications,” IEEE Trans. Electromagn. Compat., vol. 62, no. 4, pp.
1082–1089, Aug. 2020.
[5] B. Plaza, D. L´opez, and D. Poyatos, “Characterization of joints be-
tween carbon fiber composite parts using a microstrip transmission line
method,” Sensors, vol. 21, no. 4, Feb. 2021, art. no. 1142.
[6] A. A. M. Laudani, E. C. Senis, P. L. Lewin, I. O. Golosnoy, J. Kremer,
H. Klein, and O. T. Thomsen, “Estimation of contact resistivity in
lightning protection equipotential bonding joints of wind turbine blades,”
IEEE Trans. Electromagn. Compat., vol. 63, no. 4, pp. 1163–1178, Aug.
2021.
[7] P. Monferran, C. Guiffaut, A. Reineix, F. Fustin, and F. Tristant,
“Lightning currents on fastening assemblies of an aircraft fuel tank—
part II: FDTD modeling merged with a circuit model supplemented by
a statistical model,” IEEE Trans. Electromagn. Compat., vol. 62, no. 3,
pp. 818–828, Jun. 2020.
[8] J. Lansink Rotgerink, G. Erotas, N. Moonen, and F. Leferink, “Com-
paring various measurement and simulation techniques for estimating
crosstalk,” in Proc. Int. Symp. Electromagn. Compat. (EMC EUROPE),
Rome, Italy, Sep. 2020, pp. 1–6.
[9] H.-J. Liaw and H. Merkelo, “Signal integrity issues at split ground and
power planes,” in Proc. 46th IEEE Electron. Compon. Technol. Conf.
(ECTC), May 1996, pp. 752–755.
[10] T.-L. Wu, F. Buesink, and F. Canavero, “Overview of signal integrity and
EMC design technologies on PCB: Fundamentals and latest progress,”
IEEE Trans. Electromagn. Compat., vol. 55, no. 4, pp. 624–638, Aug.
2013.
[11] J. Kim, H. Lee, and J. Kim, “Effects on signal integrity and radiated
emission by split reference plane on high-speed multilayer printed circuit
boards,” IEEE Trans. Adv. Packag., vol. 28, no. 4, pp. 724–735, Nov.
2005.
[12] L. Ye, X. Sun, T. Huang, Y. Sun, S. Jin, B. Chen, and J. Fan, “Modeling
stripline with slotted ground plane in multilayered circuit board using
PEEC formulation,” IEEE Trans. Electromagn. Compat., vol. 62, no. 1,
pp. 280–284, Feb. 2020.
[13] C. R. Paul, Analysis of Multiconductor Transmission Lines, 2nd ed.
Hoboken, NJ, USA: Wiley-IEEE Press, 2008.
[14] F. M. Tesche, M. Ianoz, and T. Karlsson, EMC Analysis Methods and
Computational Models.
New York, NY, USA: John Wiley & Sons,
1996.
[15] S. M. Rao, D. R. Wilton, and A. W. Glisson, “Electromagnetic scattering
by surfaces of arbitrary shape,” IEEE Trans. Antennas Propag., vol. 30,
no. 3, pp. 409–418, May 1982.
[16] T. B. A. Senior and J. L. Volakis, Approximate Boundary Conditions
in Electromagnetics.
London, U.K.: Institution of Engineering and
Technology (IET), 1995.
[17] Altair FEKO 2020 User Manual, Altair Engineering, Inc., Troy, MI,
USA, 2020.
[18] A. E. Ruehli, “Inductance calculations in a complex integrated circuit
environment,” IBM J. Res. Dev., vol. 16, no. 5, pp. 470–481, Sep. 1972.
[19] A. E. Ruehli, G. Antonini, and L. J. Jiang, Circuit Oriented Electro-
magnetic Modeling Using the PEEC Techniques.
Hoboken, NJ, USA:
Wiley-IEEE Press, 2017.
[20] M. Bandinelli, A. Mori, G. Galgani, D. Romano, G. Antonini, A.-L. G.
Dieudonn´e, and M. Dunand, “A surface PEEC formulation for high-
fidelity analysis of the current return networks in composite aircrafts,”
IEEE Trans. Electromagn. Compat., vol. 57, no. 5, pp. 1027–1036, Oct.
2015.
[21] Z. Yang, Q. Zhang, Z. Sui, and X. Shi, “Impedance analysis of current
return networks in composite aircraft based on partial element equivalent
circuit,” Electron. Lett., vol. 57, no. 22, pp. 842–844, Oct. 2021.
[22] G. Wollenberg and A. G¨orisch, “Coupling of PEEC models with
transmission line models for simulation of wiring structures,” in Proc.
IEEE Int. Symp. Electromagn. Compat. (EMC), Seattle, WA, USA, Aug.
1999, pp. 848–853.
[23] Z. Du, Y. Ding, Y. Du, X. Zhao, and R. Qi, “Performance assessment of
grounding system for large-scale grid-connected-photovoltaic system us-
ing the PEEC–MTL hybrid model,” IEEE Trans. Electromagn. Compat.,
vol. 67, no. 2, pp. 658–666, Apr. 2025.
[24] Y. Wang, D. Liu, Y. S. Cao, R. W. Kautz, N. Altunyurt, S. Chandra,
and J. Fan, “Evaluating field interactions between multiple wires and the
nearby surface enabled by a generalized MTL approach,” IEEE Trans.
Electromagn. Compat., vol. 60, no. 4, pp. 971–980, Aug. 2018.
[25] Y. Wang, Y. S. Cao, D. Liu, R. W. Kautz, N. Altunyurt, and J. Fan,
“A generalized multiple-scattering method for modeling a cable harness
with ground connections to a nearby metal surface,” IEEE Trans.
Electromagn. Compat., vol. 61, no. 1, pp. 261–270, Feb. 2019.
[26] M. Ouyang, X. Wang, N. Altunyurt, V. Sanphuang, N. Parsa, and J. Fan,
“Cable harness modeling using MTL parameters derived from integral
equations,” in Proc. IEEE Int. Conf. Comput. Electromagn. (ICCEM),
Aug. 2020, pp. 66–68.
[27] E. B. Rosa, “The self and mutual inductances of linear conductors,”
Bull. Bur. Stand., vol. 4, no. 2, pp. 301–344, Jan. 1908.
[28] S. A. Schelkunoff, “The electromagnetic theory of coaxial transmission
lines and cylindrical shields,” Bell Syst. Tech. J., vol. 13, no. 4, pp.
532–579, Oct. 1934.
[29] J. Lansink Rotgerink, H. Schippers, and F. Leferink, “Low-frequency
analysis of multiconductor transmission lines for crosstalk design rules,”
IEEE Trans. Electromagn. Compat., vol. 61, no. 5, pp. 1612–1620, Oct.
2019.
[30] D. E. Bockelman and W. R. Eisenstadt, “Combined differential and
common-mode scattering parameters: Theory and simulation,” IEEE
Trans. Microw. Theory Techn., vol. 43, no. 7, pp. 1530–1539, Jul. 1995.
[31] J. B. Khan, A. C. Smith, P. M. Tuohy, M. Gresil, C. Soutis, and
A. Lambourne, “Experimental electrical characterisation of carbon fibre
composites for use in future aircraft applications,” IET Sci. Meas.
Technol., vol. 13, no. 8, pp. 1131–1138, Oct. 2019.
[32] P. Scholle, S. R¨uther, and M. Sinapius, “Comparison of electrical
contacting techniques to carbon fiber reinforced plastics for self-strain-
sensing applications,” C—J. Carbon Res., vol. 7, no. 4, Nov. 2021, art.
no. 81.
[33] Y. Ren, J. Tian, Y. Jia, J. Zuo, X. Xie, Y. Liu, Z. Xu, and P. Zhang, “Re-
search on crosstalk calculation methods of installed cables,” Electronics,
vol. 14, no. 23, Nov. 2025, art. no. 4640.
[34] J. Urabe, K. Fujii, Y. Dowaki, Y. Jito, Y. Matsumoto, and A. Sugiura, “A
method for measuring the characteristics of an EMI suppression ferrite
core,” IEEE Trans. Electromagn. Compat., vol. 48, no. 4, pp. 774–780,
Nov. 2006.
[35] S. A. Malik, M. Jalalvand, M. D. Wadge, J. D. Acosta, and R. M. Felfel,
“Robust electrical contact with low interface resistance using embedded
co-cured electrodes in carbon fibre composites,” Appl. Compos. Mater.,
vol. 32, no. 6, pp. 2625–2652, Dec. 2025.


## 图中与推导有关的标注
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
