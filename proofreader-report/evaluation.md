# Evaluation · Modeling Crosstalk Across Metal–CFRP Fastener Seams With Transverse-Coupled Discrete-Ground Transmission Lines

Mode \`adversarial\` · confidence \`high\`（公式读取）/ \`medium\`（解释）· extraction \`pdf_text_with_ocr\` · domain packs \`none\`

## 1. Overview

论文以解析纵向传输线与横向部分电感网络共享节点，讨论拼缝改变回流路径与串扰的机制。关键形式结论是跨段导纳、横向消元、命题 1 以及后处理定义。数值和实验观察只核对与推理直接相关的量，不作为定理。

图 7(c) 的百分比口径需澄清，区分绝对增量与相对增幅。p.8 最后一句涉及的 0.08 dB 只能按两排局部删项及其已检查频点解读。表 VI 单行相较 R0 的平均值不可直接相减以获得两行逐点平均差。表 VII 的误差为逐频绝对值后平均，与均值差可不同。

## 2. System model and notation

见 [model-map.md](model-map.md) 和 [paper-context.md](paper-context.md)。没有单独编号的定义、引理、推论或被重述的外部定理。(1)–(11)、(14) 中的标准构成式与几何近似按模型前提处理。篇中没有声称测试能证明对所有几何收敛。

## 3. Formal results

编号为本次索引，proposition-1 除外。以下引用以编译源保留数学式。
### claim-2-1 · 辅助参考导体的远场极限与 100 m 判断

II.B.1 · p.2 · L112–112 · dependencies & assumptions (3)–(4), (6)–(8) · moderate · **uncertain** · partial · mixed

核查思路与依据　对固定截面，参考距离变化导致的两项可分离。在零净电流子空间，电压变化沿全一向量。把共向与差向分块后，若差向块可逆，增长的公共对数项使逆矩阵的共向分量按对数倒数趋零。

初筛　“is negligible at ... 100 m across our frequency range” 没有指明可忽略的量和阈值。对零净电流的串联投影不控制有限距离时的并联残余，更不直接控制串扰误差。

原陈述及所给论证

~~~tex
The same relations apply to the cylinder model with $\mathbf L^{\mathrm{lon}}_{\mathrm{DG}}$. Changing the auxiliary reference adds a matrix of the form $\mathbf a\mathbf1^T+\mathbf1\mathbf a^T+c\mathbf1\mathbf1^T$ to $\mathbf L^{\mathrm{lon}}_x$. For zero net current ($\mathbf1^T\mathbf I=0$), this shifts only the common series voltage offset. Because $\mathbf C^{\mathrm{lon}}_x$ and $\mathbf G^{\mathrm{lon}}_x$ invert $\mathbf L^{\mathrm{lon}}_x$ directly, residual shunt coupling to the auxiliary reference vanishes asymptotically as $D_{i0}\to\infty$ and is negligible at $D_{i0}=100$\,m across our frequency range.
~~~


转录见 [§5](#transcriptions) 和单项审计。

### claim-2-2 · 接触附加项能否恢复整桥阻抗

II.D.1 · p.4 · L223–223 · dependencies & assumptions (10)–(13), (22)–(23)；对照 (27) · moderate · **uncertain** · partial · mixed

核查思路与依据　附加项乘缝长得 $Z_c w_f/w_k$，其倒数求和为 $1/Z_c$。零接触取连续极限。(27) 另有等阻、匹配、集中串联的明示假设。

初筛　“These parallel strip contributions recover” 若仅指附加串联项，宽度权重归一化严格成立。若指端面等势就能恢复整段输入增量，沿程并联电流和其他串联压降没有消失。

原陈述及所给论证

~~~tex
Fastener $f$ spans strips $\mathcal B_f$ of total width $w_f=\sum_{k\in\mathcal B_f}w_k$. We distribute its contact impedance $Z_{c,f}=R_{c,f}+j\omega L_{c,f}$ across seam $q$ by adding $\Delta Z^{\mathrm{lon}}_{c,k}=(Z_{c,f}/g^{(q)})(w_f/w_k)$ to the corresponding diagonal entries in~\eqref{eq:Zx}. These parallel strip contributions recover $Z_{c,f}$ when the potential is uniform across each end of the bridge, an approximation that omits local current crowding around bolt holes.
~~~


转录见 [§5](#transcriptions) 和单项审计。

### claim-2-3 · 纵向面电流的跨段平均

II.D.2 · pp.4–5 · L237–237 · dependencies & assumptions (1)–(2), (10)–(13), (22)–(23)，图 4 · serious · **likely_flawed** · partial · mixed

核查思路与依据　右端向内电流取负，故两端同向电流平均的符号正确。将 $V^\prime=-ZI$ 在均匀段积分，严格平均为 $Z^{-1}(V_L-V_R)/(\ell w_k)$ 的第 k 个电流分量，需先进行矩阵求解。

初筛　“The span-averaged longitudinal surface current density” 给出的端点算术平均没有积分权重。若按严格空间平均理解，解析 MTL 的沿程变化使两者通常不等。错误若存在仅直接落在电流重建层。

原陈述及所给论证

~~~tex
After diagonal equilibration and LU factorization, we recover $\mathbf I_y=\mathbf Z_y^{-1}\mathbf K_y\mathbf V$. The span-averaged longitudinal surface current density $J_{x,k}^{(m)}=(I_{L,k}^{(m)}-I_{R,k}^{(m)})/(2w_k)$ accounts for the inward sign of $I_{R,k}^{(m)}$, and $J_{y,p}=-I_{y,p}/\Delta x_m$ reflects the $-y$ branch orientation.
~~~


转录见 [§5](#transcriptions) 和单项审计。

### proposition-1 · 互易性、逐频无源性与虚拟拼缝一致性

II.D · pp.5–6 · L248–259 · dependencies & assumptions (7)–(13), (17)–(23)，pp.5–6 · minor · **likely_correct** · full · mixed

核查思路与依据　互易双线性量导数为零。纵向实功率由非负电阻和电导构成，片阻分子因 sinh(t)>t≥|sin(t)| 为正，横向实部正定保证可逆，实对称互感不消耗实功率。全桥零接触时传输矩阵趋于单位阵，识别同位节点并重建支撑后所有元件与连续板相同。

初筛　“reduces to node identification” 需按约束后的节点空间理解。跨缝两端的原始导纳块含 $1/g$，零长度本身没有逐元素有限极限。合并面元须按并集重建互感。

原陈述及所给论证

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


转录见 [§5](#transcriptions) 和单项审计。

### claim-3-1 · 表 VI 是否分离了横向延迟误差

II.C.1 p.4 · III.A.6 pp.8–9 · L179–179 · dependencies & assumptions (15),(19)，R0–R4c，表 VI，结论 p.14 · moderate · **uncertain** · partial · mixed

核查思路与依据　R0、R1、R2、R3 是有条件的顺序比较。R4a–c 对 R0 的横向互感范围做删项。R1gap 删跨岸电容保持行和。既有比较能回答各自的算子改动问题。

初筛　“Section III quantifies each of these approximations” 紧接“neglect phase retardation”。R0 与横向算子删项试验均没有只切换传播延迟的对照。MoM 总差异可能含多种来源。

原陈述及所给论证

~~~tex
We approximate the scalar potential and longitudinal inductance using local 2-D cross sections. This quasi-transverse-electromagnetic localization is an approximation independent of the exact geometric orthogonality in~\eqref{eq:orthog}. We further assume electrically small transverse dimensions and neglect phase retardation in the transverse partial inductance. Section~\ref{sec:num} quantifies each of these approximations against a nonretarded 3-D surface PEEC baseline.
Table~\ref{tab:topdown} separates operator-reduction differences relative to Surface PEEC (R0) from discrepancies relative to FEKO Mesh-1. Stage R1 replaces R0's 3-D potential matrix $\mathbf P$ with local cross-sectional span capacitances, and R2 additionally localizes longitudinal partial inductances $\mathbf L_x$, shifting CM NEXT relative to R1 by 0.63 and 0.53\,dB on average for S1 and S2. Notice that on S1, moving from R1 to R2 increases the difference from R0 (0.15 to 0.50\,dB) while reducing the discrepancy against FEKO Mesh-1 from 1.06 to 0.42\,dB. Thus, Full TC-DG-MTL's slightly smaller Mesh-1 error than Surface PEEC in Table~\ref{tab:acc} reflects partial cancellation between longitudinal localization and thin-sheet discretization differences rather than higher physical fidelity. Replacing the localized lumped spans of R2 with exact analytical MTL spans (R3) alters NEXT and FEXT by less than 0.024\,dB and matches our main Full TC-DG-MTL code within $2\times10^{-9}$ relative complex difference.
Stages R4a--c perturb only $\mathbf L_y$ inside R0 while keeping full 3-D $\mathbf L_x$ and $\mathbf P$. Retaining only same-bank mutual inductances in $\mathbf L_y$ (zeroing opposite-bank cross-seam terms, R4a) changes CM NEXT by 1.76\,dB on S1 and 0.34\,dB on S2, whereas keeping only intra-station blocks (R4b) changes R0 by just 0.11 and 0.04\,dB. Reducing $\mathbf L_y$ to its diagonal self-inductances (R4c) raises the S1 difference from R0 to 2.30\,dB (3.22\,dB against MoM), whereas S2 changes by only 0.12\,dB because its single central bridge already aligns the return path beneath the wires without long lateral detours.
~~~


转录见 [§5](#transcriptions) 和单项审计。

### claim-2-4 · 浮星消元和基线端部约束

II.A p.2 · L75–75 · assumptions & dependencies 每臂同阻，无外注入 · none · **correct** · full for the stated model/identity · mixed

消去星心平均电位即得给定投影矩阵，公共电位不产生电流。

所核对的陈述与推导

~~~tex
Conventional DG-MTL~\cite{rotgerink2021} represents an unbroken isotropic plate of conductivity $\sigma_g$ by $N_g$ touching cylinders of diameter $d_g=t_g$ centered at $z=-t_g/2$. In our implementation, a floating star connects them at each plate end, $x=0$ and $x=L_{\mathrm{tot}}$, with admittance $\mathbf Y_{\hat g}=R_g^{-1}(\mathbf I_{N_g}-\mathbf1\mathbf1^T/N_g)$, where $R_g=1$\,m$\Omega$ and $\mathbf1$ is the vector of ones. The cylinders can carry different longitudinal currents but have no conducting paths between them inside the plate.
~~~

### claim-2-5 · 跨段电压电流关系

II.B.3 p.3 · L129–134 · assumptions & dependencies (1)–(2), (10)–(11)，均匀跨段、完备模态、串联可逆、无极点 · none · **correct** · full for the stated model/identity · mixed

对两端给定值解各模态二阶方程，左端负导数、右端正导数同左乘串联逆矩阵，得正 coth 与负 csch；零模取极限。

所核对的陈述与推导

~~~tex
To join spans at shared nodal voltages, we express the currents entering both ends of span $m$ in terms of its end voltages. Suppressing the span index on $\mathbf Z^{\mathrm{lon}}_x$ and $\mathbf Y^{\mathrm{lon}}_x$, we solve $\mathbf V''=\mathbf Z^{\mathrm{lon}}_x\mathbf Y^{\mathrm{lon}}_x\mathbf V$ via the modal decomposition $\mathbf Z^{\mathrm{lon}}_x\mathbf Y^{\mathrm{lon}}_x=\mathbf T\operatorname{diag}(\gamma_i^2)\mathbf T^{-1}$ with $\Re\gamma_i\ge0$. For a complete modal basis $\mathbf T$ and nonsingular series matrix, away from half-wavelength poles $\gamma_i\ell_m=jn\pi$ ($n$ a nonzero integer), the two-port span admittance has equal diagonal blocks $\mathbf A_m$ and equal off-diagonal blocks $\mathbf B_m$:
\begin{align}
    \mathbf{A}_m &= \bigl(\mathbf{Z}^{\mathrm{lon},(m)}_x\bigr)^{-1}\mathbf{T}\mathbf{D}_A\mathbf{T}^{-1}, \label{eq:Am}\\
    \mathbf{B}_m &= -\bigl(\mathbf{Z}^{\mathrm{lon},(m)}_x\bigr)^{-1}\mathbf{T}\mathbf{D}_B\mathbf{T}^{-1}, \label{eq:Bm}
\end{align}
where $u_i=\exp(-\gamma_i\ell_m)$, $\mathbf D_A=\operatorname{diag}[\gamma_i(1+u_i^2)/(1-u_i^2)]$, and $\mathbf D_B=\operatorname{diag}[2\gamma_i u_i/(1-u_i^2)]$. We evaluate the denominators with \texttt{expm1} and use fourth-order Taylor expansions for $|\gamma_i\ell_m|<10^{-4}$. Assembling all span blocks gives the longitudinal nodal admittance $\mathbf Y_{x,n}$. Table~\ref{tab:dg_upgrade} summarizes these upgrades relative to conventional cylinder-based DG-MTL~\cite{rotgerink2021}.
~~~

### claim-2-6 · 几何正交及电荷连续

II.C.1 pp.3–4 · L160–177 · assumptions & dependencies (14)–(16)，标量核和正交脉冲 · none · **correct** · full for the stated model/identity · mixed

点积在非重合处恒为零，重合奇点局部可积。积分连续性保留外流、漏流和电荷项。分流电荷由纵向近似承担是建模选择。

所核对的陈述与推导

~~~tex
The sheet carries surface current $\mathbf J_s=J_x\hat{\mathbf x}+J_y\hat{\mathbf y}$. With the principal material axes aligned with $x$ and $y$, $\overline{\overline{\mathbf Z}}_s=\operatorname{diag}(Z_{s,x},Z_{s,y})$. The tangential vector potential $\mathbf A_t$ and scalar potential $\Phi$ give
\begin{equation}
    \mathbf{E}_t(\mathbf{r}) = -j\omega\mathbf{A}_t(\mathbf{r}) - \nabla_s\Phi(\mathbf{r}) = \overline{\overline{\mathbf{Z}}}_s(\omega)\cdot\mathbf{J}_s(\mathbf{r}).
    \label{eq:mpie}
\end{equation}
Consider unit-current pulses $\hat{\mathbf x}/w_i$ and $-\hat{\mathbf y}/\Delta x_j$ on longitudinal and transverse patches $S_{x,i}$ and $S_{y,j}$. Under the magnetoquasistatic scalar kernel $1/|\mathbf r-\mathbf r'|$, $\hat{\mathbf x}\cdot(-\hat{\mathbf y})=0$ everywhere, so their mutual partial inductance vanishes identically,
\begin{equation}
    L_{xy,ij} = \frac{\mu_0}{4\pi w_i \Delta x_j}\iint_{S_{x,i}}\!\iint_{S_{y,j}} \frac{\hat{\mathbf{x}}\cdot(-\hat{\mathbf{y}})}{|\mathbf{r}-\mathbf{r}'|}\,\mathrm{d}S'\,\mathrm{d}S \equiv 0.
    \label{eq:orthog}
\end{equation}
The same orthogonality holds between vertical termination pins and the horizontal sheet. We separately neglect magnetic coupling between the short $y$-directed terminal arms and the sheet.

The two current components share the surface charge density $\rho_s$. With normal dielectric leakage density $j_{d,n}$ leaving the sheet, charge continuity requires
\begin{equation}
    \frac{\partial J_x}{\partial x} + \frac{\partial J_y}{\partial y} + j_{d,n} + j\omega\rho_s = 0.
    \label{eq:continuity}
\end{equation}
Integrating over a strip cell away from external terminals gives $\Delta I_x+\Delta I_y+I_d+j\omega Q=0$, where $\Delta I_x$ and $\Delta I_y$ are the net outward longitudinal and transverse currents, $I_d$ is dielectric leakage, and $Q$ is the cell charge. Because the longitudinal spans already account for $I_d$ and $Q$ through $\mathbf G_x^{\mathrm{lon}}$ and $\mathbf C_x^{\mathrm{lon}}$, we omit duplicate shunt capacitance from the transverse branches.
~~~

### claim-2-7 · 面元分区、支路归一和横向消元

II.C.2 p.4 · L188–219 · assumptions & dependencies (14),(17)–(21)，完整网格，正宽、正片阻 · none · **correct** · full for the stated model/identity · mixed

相邻站各取半距，求和各跨恰计一次。测试和源脉冲的两个宽度被面积约去，剩余两支路长度。消元给出 K 转置、Z 逆和 K 的乘积。

所核对的陈述与推导

~~~tex
At each station $x_m$ in Fig.~\ref{fig:circuit}, a transverse branch connects every pair of neighboring strip centers. Its tributary patch extends halfway to each adjacent station on the same panel. Let $d_{l,m}$ and $d_{r,m}$ be the distances to these same-panel neighbors on the left and right, with a missing neighbor contributing zero ($d_{l,m}=0$ at $x_0$ and $x_{sR}^{(q)}$; $d_{r,m}=0$ at $x_{M-1}$ and $x_{sL}^{(q)}$). The patch spans $[x_{m,\mathrm{lo}},x_{m,\mathrm{hi}}]=[x_m-d_{l,m}/2,\,x_m+d_{r,m}/2]$, with axial width and centroid
\begin{align}
    \Delta x_m &= x_{m,\mathrm{hi}} - x_{m,\mathrm{lo}}=(d_{l,m}+d_{r,m})/2, \nonumber\\
    x_{c,m} &= \frac{x_{m,\mathrm{lo}} + x_{m,\mathrm{hi}}}{2}
             = x_m + \frac{d_{r,m}-d_{l,m}}{4}.
    \label{eq:tributary}
\end{align}
These tributary intervals partition each panel without overlap, giving $\sum_m\Delta x_m=L_{\mathrm{tot}}-\sum_q g^{(q)}$.

Branch $p=(m,k)$ runs from strip $k+1$ to strip $k$ over $S_p=[x_{m,\mathrm{lo}},x_{m,\mathrm{hi}}]\times[y_k,y_{k+1}]$, with length $s_p=y_{k+1}-y_k$. Let $\mathbf V$ collect all $N_{\mathrm{tot}}$ nodal voltages. The transverse incidence matrix $\mathbf K_y$ has $N_y=M(N_g-1)$ rows, with $(\mathbf K_y\mathbf V)_p=V_{m,k+1}-V_{m,k}=\Delta V_{y,p}$ (in the global node vector, $\mathbf K_y$ acts on the ground-strip entries and has zeros on wire and tap nodes). Testing~\eqref{eq:mpie} with the transverse pulses and nodal potentials gives
\begin{equation}
    \Delta V_{y,p} = Z_{y,\mathrm{int},p}(\omega)\,I_{y,p} + j\omega\sum_{p'=1}^{N_y} L_{y,pp'}\,I_{y,p'},
    \label{eq:branch_vi}
\end{equation}
where $Z_{y,\mathrm{int},p}=Z_{s,y}^{(m)}s_p/\Delta x_m$ is the transverse sheet impedance times the number of squares. The partial inductance between transverse patches $S_p$ and $S_{p'}$~\cite{ruehli1972peec,ruehli2017book} is
\begin{equation}
    L_{y,pp'} = \frac{\mu_0}{4\pi}\,s_p s_{p'}\,\overline{\left(\frac{1}{R}\right)}_{S_p\times S_{p'}},
    \label{eq:Ly}
\end{equation}
where the overbar denotes the double area average of $1/|\mathbf r-\mathbf r'|$ over $S_p\times S_{p'}$. We precompute the real symmetric matrix $\mathbf L_y$ for each patch grid via $1/R=(2/\sqrt{\pi})\int_0^\infty\exp(-u^2R^2)\,\mathrm du$, using ten Gauss--Legendre points per decade of $u$ and integrating the singular self-patch tail analytically.

Collecting all transverse branch currents $\mathbf I_y$ gives $\mathbf K_y\mathbf V=\mathbf Z_y\mathbf I_y$, where
\begin{equation}
    \mathbf{Z}_y(\omega) = \mathbf{Z}_{y,\mathrm{int}}(\omega) + j\omega\mathbf{L}_y.
    \label{eq:Zy_mat}
\end{equation}
The net transverse currents leaving the strip nodes are $\mathbf K_y^T\mathbf I_y$. Eliminating $\mathbf I_y$ yields the transverse nodal admittance
\begin{equation}
    \mathbf{Y}_{y,n}(\omega) = \mathbf{K}_y^T\mathbf{Z}_y(\omega)^{-1}\mathbf{K}_y.
    \label{eq:Yperp}
\end{equation}
To isolate each modeling ingredient, we compare five return-network variants on the same strip grid: Seg-DG ($\mathbf Y_{y,n}=\mathbf0$ with end stars), Sheet impedance only ($\mathbf L_y=\mathbf0$), Self-inductance only (diagonal $\mathbf L_y$), Intra-station coupling (block-diagonal $\mathbf L_y$ within each station $x_m$), and Full TC-DG-MTL (dense $\mathbf L_y$ across all stations).
~~~

### claim-2-8 · 节点电流平衡及横向电流方向

II.D pp.4–5 · L225–229 · assumptions & dependencies (18)–(23)，内点无外接端 · none · **correct** · full for the stated model/identity · mixed

带条 k 对 k−1 支路是起点，对 k 支路是终点。未桥接的跨缝项不存在，横向向量指向负 y。

所核对的陈述与推导

~~~tex
At an interior strip node $(m,k)$ away from wire terminals, Kirchhoff's current law (KCL) enforces
\begin{equation*}
I_{R,k}^{(m-1)}+I_{L,k}^{(m)}+I_{y,(m,k-1)}-I_{y,(m,k)}=0,
\end{equation*}
where $I_L$ and $I_R$ denote inward longitudinal span currents at the left and right span ends. At the left bank of a seam, an unbridged strip has no outgoing seam-span term $I_{L,k}^{(m)}$, so the incident longitudinal current diverts entirely into the adjacent transverse branches. A bridged strip retains its seam-span current. The same balance holds at the right bank with left and right interchanged.
~~~

### claim-2-9 · 已加载电压比与同模散射参数

II.D p.5 · L239–246 · assumptions & dependencies (24)–(25)，纯模、等参考阻抗、匹配、分母非零 · none · **correct** · full for the stated model/identity · mixed

输出仅有出射波，输入为入射加反射。同一模式下端口归一化因子抵消。单端测试与非等载不套用该恒等式。

所核对的陈述与推导

~~~tex
Ports 1--2 and 3--4 are the near and far ends of the aggressor pair, and ports 5--6 and 7--8 are the corresponding victim ports. We drive ports 1--2 with $\mathbf e_{\mathrm{CM}}=[0.5,0.5]^T$ for CM excitation or $\mathbf e_{\mathrm{DM}}=[-0.5,0.5]^T$ for differential-mode (DM) excitation, with all other source voltages set to zero. At port $\nu$ with wire voltage $V_{w,\nu}$ and tap voltage $V_{N_\nu}$, the port current is $i_\nu=(e_\nu+V_{N_\nu}-V_{w,\nu})/(R_L+j\omega L_{\mathrm{arm}})$ and the port gap voltage is $v_\nu=e_\nu-R_L i_\nu$, which includes the arm inductive drop. To isolate longitudinal MTL localization from full-plate integral coupling without changing discretization or port definitions, we also implemented an in-house nonretarded 3-D surface PEEC baseline (denoted Surface PEEC) on the identical nodal grid, replacing the analytical longitudinal spans with 3-D longitudinal partial inductances $\mathbf L_x$ and a full surface potential matrix $\mathbf P$ while sharing $\mathbf L_y$, $Z_{s,\alpha}$, $\mathbf Y_{\mathrm{term}}$, and $v_\nu$.

For ordered pair voltages $(v_1,v_2)$, let $v_c=(v_1+v_2)/2$ and $v_d=v_2-v_1$. We normalize the near- or far-end victim modal voltage ($\tau\in\{\mathrm{NE},\mathrm{FE}\}$) by the loaded aggressor drive voltage~\cite{rotgerink2021,rotgerink2019rules}:
\begin{align}
    \mathrm{XT}_{\mathrm{CM}}^{(\tau)} &= \frac{v_{\tau,c}}{v_{\mathrm{drv},c}}, \label{eq:xt_cm}\\
    \mathrm{XT}_{\mathrm{DM}}^{(\tau)} &= \frac{v_{\tau,d}}{v_{\mathrm{drv},d}}. \label{eq:xt_dm}
\end{align}
In mixed-mode S-parameter notation~\cite{bockelman1995mixed}, for single-mode excitation and matched loads $Z_{\mathrm{CM}}=R_L/2$ and $Z_{\mathrm{DM}}=2R_L$, these ratios equal $S_{cc,\tau 1}/(1+S_{cc11})$ and $S_{dd,\tau 1}/(1+S_{dd11})$, respectively. For unequal loads, we also report the open-circuit voltage transfer ratio $H_{\mathrm{oc}}^{(\tau)}=v_{\tau,c}/V_{\mathrm{oc}}$.
~~~

### claim-2-10 · 稠密消元代价

II.D p.6 · L281–281 · assumptions & dependencies (21)–(23)，稠密直接法 · none · **correct** · full for the stated model/identity · mixed

全横支路和节点各做一次三次阶分解。站内时有 M 个 N_g−1 阶独立块。仅对应消元，非总耗时。

所核对的陈述与推导

~~~tex
Table~\ref{tab:operators} contrasts this direction-based decomposition on a single plate with the region-based decomposition in PEEC--TL hybrids~\cite{wollenberg1999,du2025}. Dense elimination of transverse currents and global nodal solution scale as $O(N_y^3+N_{\mathrm{tot}}^3)$, while Intra-station coupling reduces the elimination step to $O(MN_g^3)$. Section~\ref{sec:num} also evaluates restricting transverse branches to local seam windows on longer panels.
~~~

### claim-3-2 · 电容对移除时的对角补偿

III.A.6 pp.8–9 · L436–436 · assumptions & dependencies 对称 Maxwell 电容系数，i≠j · none · **correct** · full for the stated model/identity · mixed

两行都加回原非对角系数，行和保持；48²=2304，(10×48)²=230400。代数不蕴含连续频带误差界。

所核对的陈述与推导

~~~tex
Stage R1$_{\mathrm{gap}}$ removes all 230,400 interbank mutual capacitances in R0 by adding each off-diagonal $C_{ij}$ to both corresponding diagonals before zeroing $C_{ij}=C_{ji}=0$. At 300\,MHz, CM NEXT shifts by 0.25/0.82\,dB on S1/S2; restricting this cut to the two strip rows bordering the seam (2,304 pairs) yields only 0.047/0.078\,dB and $0.08^\circ/0.27^\circ$. Lumped across-gap sheet capacitance therefore alters CM NEXT by less than 0.08\,dB through 300\,MHz.
~~~

### claim-3-3 · 给定直流电阻的等效桥电导率

III.B p.9 · L461–461 · assumptions & dependencies (9)，均匀矩形截面、正 R_c · none · **correct** · full for the stated model/identity · mixed

片阻直流极限为 1/(σt)，乘长宽比后反解，恰为给定关系。

所核对的陈述与推导

~~~tex
Because unidirectional CFRP conductivity depends strongly on fiber orientation~\cite{khan2019conductivity}, Fig.~\ref{fig:aniso}(a) compares FEKO and Full TC-DG-MTL for isotropic sheets of 2, 16.5, and 40\,kS/m and plots Full TC-DG-MTL predictions for $(\sigma_x,\sigma_y)=(40,2)$ and $(2,40)$\,kS/m. The two anisotropic curves cross near 5.35\,MHz: below this frequency, longitudinal sheet resistance dominates return-path drop so higher $\sigma_x$ reduces CM NEXT, whereas above 5.35\,MHz inductive detour crowding toward the $y=\pm40$\,mm bridges makes transverse conductance $\sigma_y$ slightly more effective (these anisotropic cases lack an MoM reference). In Fig.~\ref{fig:aniso}(b), setting bridge conductivity $\sigma_B=g/(R_c w_f t_g)$ yields a resistive sheet bridge with dc resistance $R_c$. Relative to Al bridges, $R_c=500$\,m$\Omega$ raises 300-kHz CM NEXT by 14.23\,dB in FEKO and 14.61\,dB in Full TC-DG-MTL, while its effect falls below 0.20\,dB above 30\,MHz; adding a predicted $L_c=2$\,nH contact inductance raises high-band CM NEXT by 0.75--1.00\,dB.
~~~

### claim-4-1 · 由额外插损估计每条搭接带电阻

IV.C pp.12–13 · L533–541 · assumptions & dependencies (26)–(27)，两条等阻并联、匹配直通 · none · **correct** · full for the stated model/identity · mixed

串联 R/2 时传输系数为 2Z0/(2Z0+R/2)，求逆恰得式 (27)，负额外损耗时该模型不能给出正阻。实际给定损耗均正。

所核对的陈述与推导

~~~tex
For each split assembly $i\in\{\mathrm{C2},\mathrm{C3}\}$, we estimate one effective series resistance $R_{c,i}$ per strap solely from low-frequency through transmission. Let $T_i=20\log_{10}|S_{21,i}|$ and $\Delta T_i=T_i-T_{\mathrm{C1}}$, with superscript $0$ denoting Full TC-DG-MTL at zero added contact impedance. Over the 110 points $\mathcal F_L$ from 0.3 to 2\,MHz, we compute
\begin{align}
\Delta L_i &= \underset{f\in\mathcal F_L}{\operatorname{median}}
   \big[\Delta T_i^0(f)-\Delta T_i^{\mathrm{meas}}(f)\big], \label{eq:excess}\\
R_{c,i} &= 4Z_0\big(10^{\Delta L_i/20}-1\big),\quad Z_0=50\,\Omega. \label{eq:estimated}
\end{align}
Equation~\eqref{eq:estimated} models the two equal straps as a parallel pair ($R_{c,i}/2$) in series with a matched $50\,\Omega$ line, giving through transmission $[1+R_{c,i}/(4Z_0)]^{-1}$. The median excess losses $\Delta L_i$ of 0.01882 and 0.03584\,dB yield $R_{c,\mathrm{C2}}=0.434\,\Omega$ and $R_{c,\mathrm{C3}}=0.827\,\Omega$ per strap, which we apply with $L_c=0$ across all five models without using NEXT or FEXT data.

Because $\Delta L_i$ is comparable to the 0.024-dB calibration-thru residual and the $+0.0080$-dB median inter-session calibration drift over $\mathcal F_L$, this indirect estimate carries substantial relative uncertainty: substituting reverse transmission $S_{12}$ for $S_{21}$ shifts the estimates to 0.567 and 0.799\,$\Omega$ per strap (a 31\% change on C2). Furthermore, $R_{c,i}$ lumps current spreading in the CFRP~\cite{malik2025contact}, unmeasured laminate conductivity offset, SMA flange resistance, and residual shield bypass; four-wire dc Kelvin measurements and dedicated joint fixtures~\cite{plaza2021} were not performed to isolate true interface resistance.
~~~


## 4. Recommended next steps

- claim-2-1　分开检验距离极限、有限距离的残余和端口量。给出扩展参考距离后的最大幅相变化，或限定该句的对象。
- claim-2-2　写明只对孤立的接触贡献做归一化。若要声称端口增量相同，补充分布段的计算条件。
- claim-2-3　标为梯形近似，或直接用电压差积分式，再核对依赖该量的图表。
- proposition-1　将虚缝操作写成同位节点约束与按联合面元重新组装。无需把非零宽度的检查当作恒等证明。
- claim-3-1　明确列出已隔离的近似。若坚持量化延迟，增加其余算子固定、仅改变传播核的受控比较。将 0.24λ 保留为本组算例的上限。

<a id="transcriptions"></a>

## 5. OCR transcriptions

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
