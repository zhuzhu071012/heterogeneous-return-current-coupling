# 横向耦合离散地多导体传输线模型（TC-DG-MTL）：面向金属–CFRP 紧固件拼缝的快速串扰预测

> **定位**：IEEE Transactions on Electromagnetic Compatibility (IEEE T-EMC) 基础论文初稿（含完整理论推导、数学性质证明、已验证实验数据与投稿实验矩阵规划）。  
> **英文拟题**：*Transverse-Coupled Discrete-Ground Multiconductor Transmission Line (TC-DG-MTL) Model for Fast Crosstalk Prediction Across Metal–CFRP Fastener Seams*

---

## 摘要（Abstract）

随着航空航天与新能源载具中碳纤维增强复合材料（CFRP）与金属蒙皮混合结构的大规模应用，线束不可避免地跨越由有限紧固件搭接而成的异质材料拼缝。传统面向连续参考面的离散地多导体传输线（Discrete Ground MTL, DG-MTL）方法假设地平面仅存在一维纵向回流且仅在板端进行等电位短接，因此无法刻画拼缝处剧烈的二维横向回流绕流与局部电流拥挤效应；实验与全波对比表明，这会导致共模（CM）串扰产生高达 `12–22 dB` 的系统性低估。另一方面，全波三维矩量法（MoM）或体积分方程（VIE）虽能处理拼缝与薄板趋肤效应，但在微米级趋肤深度与高频宽带扫描下计算开销巨大，难以满足线束布局优化与蒙特卡洛容差分析的快速仿真需求。

本文在经典 DG-MTL 框架基础上，提出一种**零经验拟合参数**的**横向耦合离散地多导体传输线模型（Transverse-Coupled Discrete Ground MTL, TC-DG-MTL）**。该方法将异质有限宽参考板离散为若干（均匀或非均匀）共面扁平条带：沿线缆纵向采用基于精确扁平条带几何平均距离（GMD）与双面一维趋肤薄片表面阻抗 $Z_{s,x}(\omega)$ 的精确多导体传输线二端口导纳矩阵；在各截面节点处，利用正交电流分量磁互感严格为零（$\hat{\mathbf{x}}\cdot\hat{\mathbf{y}}=0$）的物理特性，引入包含各向异性横向片阻抗 $Z_{s,y}(\omega)$ 与全耦合二维矩形片局部电感矩阵 $\mathbf{L}_y$ 的横向回流网络，并在拼缝间隙处直接嵌入离散紧固件搭接拓扑与真实接触阻抗 $Z_c(\omega)=R_c+j\omega L_c$。本文从理论上严格证明了该全局导纳矩阵的**互易性**、**严格无源性**及**连续板虚切一致性**。

在 `1–300 MHz` 频段内，针对 Al–Al、CFRP–CFRP 及 Al–CFRP 混合板与多种紧固件拓扑（双边缘紧固件、单中心紧固件、非对称三紧固件）、不同接触阻抗（`50 mΩ`、`500 mΩ`）、线高（`4/8 mm`）、端接负载（`50/200 Ω`）及 CFRP 电导率边界（`2–40 kS/m`）开展了与全波 FEKO MoM 的系统对照及 7 组未见留出盲测。结果表明：
1. 在拼缝基准算例（`10–300 MHz`）上，`TC-DG-MTL` 将共模近端/远端串扰（NEXT/FEXT）平均误差由传统分段 DG 的 `12.70 / 12.35 dB` 压低至 `0.90 / 0.70 dB`（平均相位误差 `2.0°`），并在 7 组盲测留出算例上达到 `0.47 / 0.45 dB`（最大 `1.18 dB`，平均相位 `1.4°`）；
2. 消融实验证明，忽略横向局部电感 $\mathbf{L}_y$ 将使共模误差反弹至 `5.93 / 5.01 dB`，证实了横向绕流磁通存储是拼缝串扰的核心物理机理；
3. 单频点求解仅需 `0.23 s`（均匀 48 条带）至 `0.74 s`（非均匀 64 条带加密），较 FEKO M1（`~97 s/点`）提速 **130×–420×**，较网格加密参考 M2（`~1470 s/点`）提速 **2000×–6400×**；
4. 基于该模型进一步揭示了 20:1 各向异性单向 CFRP 拼缝板在 `~6 MHz` 处的共模串扰交叉翻转现象（低频由纵向电阻主导、中高频由横向绕流电阻主导）。

---

## I. 引言与研究动机（Introduction）

### 1.1 工程背景：混合机身拼缝中的回流瓶颈
现代民用客机（如 B787、A350）与复合材料飞行器的机身主承力结构大量采用铝合金（$\sigma \approx 3.5\times 10^7\,\text{S/m}$）与碳纤维增强复合材料（CFRP，典型等效电导率 $\sigma \approx 10^3\text{–}4\times 10^4\,\text{S/m}$，且具有显著面内各向异性）拼装而成。为了满足装配公差、热膨胀隔离或电偶腐蚀防护要求，金属与 CFRP 面板之间常存在毫米级拼缝间隙，并通过离散金属紧固件（螺栓、铆钉或搭接片）实现机械与电气连接。当多芯线束或差分双绞线平铺跨越此类异质拼缝时，线缆下方原本紧贴导体的高频回流被迫在拼缝处发生剧烈的**二维横向绕流（Transverse Return-Current Detour）**与**紧固件局部电流拥挤（Current Crowding）**。这种大面积回流环路扩张与接触压降使地参考面呈现显著的等效转移阻抗，直接导致邻近受害线对的共模（CM）乃至差模（DM）串扰急剧恶化（实测与全波仿真显示可达 `+8` 至 `+15 dB` 的增量）。

### 1.2 现有建模方法的两难困境
目前针对有限宽非理想参考面上线缆串扰的建模主要存在两类路线，但面对“异质材料 + 离散紧固件拼缝”时均面临根本瓶颈：

1. **经典离散地多导体传输线（DG-MTL）与广义镜像法（GI）**：  
   Rotgerink 等人（*IEEE T-EMC*, 2021）提出的离散地（Discrete Ground, DG）方法将有限宽参考板横向切分为若干并行长条带，将其视为与线缆并行的附加传输线导体，结合远端等电位短接，成功在毫秒至秒级内高效预测了均匀连续有损面板（含低电导率 CFRP）上的宽带串扰。然而，当面板存在异质材料界面与离散紧固件拼缝时，简单将两段 DG-MTL 级联（本文记为 `Legacy_DG`）存在两大结构性缺陷：
   - **缺乏面内横向传导通道**：经典 DG 在板内部各条带之间完全断路，仅在板的最左/最右外端进行虚拟星形短接。一旦拼缝处部分条带断开，回流无法在拼缝附近就地横向绕行至紧固件，而被迫退回几十厘米外的板端才能换道，严重扭曲高频环路电感与电流分布；
   - **缺乏横向磁通储能（$\mathbf{L}_y$）与精确扁平条带 GMD**：即使仅补入横向电阻网络，若忽略横向绕流 $J_y$ 自身激发的磁场储能，在铝板及中高频 CFRP 板上仍会产生 `5–9 dB` 的系统性误差；同时，将扁平薄板条带近似为埋入式等效圆柱导体也会在低线高处引入 `~1.5–2 dB` 的固有几何偏置。

2. **全波数值方法（MoM / FEM / 3D VIE）**：  
   商业全波工具（如 FEKO 表面矩量法结合薄片表面阻抗 `SK` 卡）能够准确求解拼缝绕流，但每频点需数千至数万个未知量（单频点耗时数十秒至数十分钟），且在低频（$\le 1\,\text{MHz}$）面临电场积分方程（EFIE）病态问题，在窄拼缝三角形处亦常触发薄片近似尺度警告。若进一步采用三维体积分方程（VIE）对薄板厚度进行实体剖分，则铝板在 `100 MHz` 处仅 `~1.4 μm` 的趋肤深度与 CFRP `~100 μm` 的趋肤深度将导致体网格自由度爆炸，彻底丧失传输线方法用于工程参数扫频、最坏情况搜索与线束布线优化的效率优势。

### 1.3 本文主要贡献
为在不牺牲传输线级别计算速度的前提下精确捕捉异质拼缝的二维回流绕流机理，本文提出 **TC-DG-MTL** 方法，核心贡献如下：
1. **物理自洽的二维正交耦合传输线架构**：基于精确的非均匀共面扁平条带 GMD 解析公式与双面一维趋肤薄片阻抗 $Z_s(\omega)$，保留纵向 MTL 的解析行波精度；利用正交电流无磁互感（$\hat{\mathbf{x}}\cdot\hat{\mathbf{y}}=0$）原理，在各截面严格耦合包含各向异性横向片阻抗与全矩阵二维矩形片局部电感 $\mathbf{L}_y$ 的横向回流网络。全模型**无任何经验修正因子或拟合系数**。
2. **离散紧固件拓扑、真实接触阻抗与 CFRP 各向异性统一建模**：将拼缝间隙自然处理为仅含紧固件桥接条带的局部 MTL 节段，支持任意非对称紧固件排布、紧固件串联接触阻抗 $Z_c(\omega)=R_c+j\omega L_c$ 及正交各向异性 CFRP 电导率张量 $(\sigma_x, \sigma_y)$。
3. **严格的数学性质保证与网格收敛分离**：从矩阵代数层面证明全局导纳矩阵满足**精确互易性**、**严格无源性**与**虚切一致性**；通过均匀 48 条带与非均匀 64 条带局部加密对比，清晰量化离散误差与准 TEM/局部缩颈物理边界。
4. **全波基准验证、盲测外推与物理机理揭示**：完成 86 组 FEKO M1/M2 全波基准对照（含 7 组未见参数盲测、宽带至 `500 MHz` 连续共振扫频、偏心拼缝及三板双拼缝/交错双拼缝泛化验证）与二维板面回流矢量重构，实现 `130×–6400×` 加速比与亚 dB 级平均共模精度，并首次定量阐明各向异性 CFRP 拼缝板的共模串扰频率交叉翻转规律。

```mermaid
flowchart LR
    A["异质金属-CFRP拼缝几何<br/>与紧固件/材料/负载参数"] --> B["横向非均匀/均匀条带剖分<br/>(精确扁平条带 GMD -> L_x, C_x)"]
    A --> C["纵向分层节段网格<br/>(悬伸段 + 活跃段 + 拼缝搭接段)"]
    B --> D["纵向多导体传输线导纳<br/>Y_span (含双面趋肤 Z_s,x)"]
    C --> D
    C --> E["二维矩形片局部电感 L_y<br/>(高斯变换精确积分, 频率无关)"]
    E --> F["横向片网络导纳<br/>Delta Y_perp = A_y^T Z_y^-1 A_y<br/>(含 Z_s,y 与 L_y)"]
    D --> G["全局稀疏节点导纳矩阵 Y_glob<br/>+ 紧固件 Z_c + 端接负载/引线电感"]
    F --> G
    G --> H["频域快速求解 (0.23-0.74 s/点)<br/>CM/DM NEXT, FEXT 与 2D 板面回流场 J(x,y)"]
```

---

## II. TC-DG-MTL 理论推导与数学性质证明（Theoretical Formulation）

考虑如图 1 所示的有限宽异质参考板与上方多导体线束系统：参考板位于 $z=0$ 平面，总长 $L_{\text{tot}}$（$x\in[0, L_{\text{tot}}]$），宽 $W$（$y\in[-W/2, W/2]$），厚 $t_g$；左右两块异质面板（如左铝右 CFRP）在 $x\in[x_{sL}, x_{sR}]$ 处存在宽 $g = x_{sR}-x_{sL}$ 的拼缝间隙，并由集合 $\mathcal{B}$ 对应的若干离散紧固件跨越搭接。上方共 $N_w$ 根圆截面导线（本文算例为两对差分线，$N_w=4$，半径 $r_w$，高度 $z=h$）沿 $x\in[x_{wL}, x_{wR}]$ 平行敷设，两端经负载臂与垂直接地引线回接至参考板。

### 2.1 非均匀共面扁平条带精确 GMD 与单位长参数 $(\mathbf{L}_x, \mathbf{C}_x)$

将参考板沿横向 $y$ 划分为 $N_g$ 条互不重叠的共面扁平条带，第 $k$ 条带中心为 $y_k$、宽度为 $w_k$（满足 $\sum_{k=1}^{N_g} w_k = W$，允许在导线正下方及紧固件处局部加密）。引入远场虚拟参考导体（位于 $(y_0, z_0) = (0, z_{\text{dummy}})$，取 $z_{\text{dummy}}=-100\,\text{m}$，半径 $r_0=r_w$），利用对数势精确均值（Geometric Mean Distance, GMD）构建 $N = N_w + N_g$ 阶单位长外电感矩阵 $\mathbf{L}_x$：

$$
L_{x,ij} = \frac{\mu_0}{2\pi}\left(\ln D_{i0} + \ln D_{j0} - \overline{\ln R}_{ij} - \ln r_0\right), \quad i,j \in \{1,\dots,N\}
$$

其中 $D_{i0} = \sqrt{y_i^2 + (z_i - z_{\text{dummy}})^2}$ 为第 $i$ 导体到远场虚拟参考的距离。不同类型导体对之间的精确平均对数距离 $\overline{\ln R}_{ij}$ 均具有解析闭式表达（彻底消除等效圆导线近似带来的几何偏置）：

1. **圆导线—圆导线（$i,j \le N_w$）**：
   $$
   \overline{\ln R}_{ij} = \begin{cases} \ln r_w, & i=j, \\ \ln |y_i - y_j|, & i\neq j. \end{cases}
   $$

2. **圆导线 $i$（位于 $(y_{w,i}, h)$）—扁平条带 $k$（中心 $y_k$、宽 $w_k$，位于 $z=0$）**：
   $$
   \overline{\ln R}_{ik} = \frac{1}{w_k}\int_{u_1}^{u_2} \frac{1}{2}\ln(u^2 + h^2)\,\mathrm{d}u = \frac{\Phi_h(u_2) - \Phi_h(u_1)}{w_k}
   $$
   其中 $u_1 = (y_k - w_k/2) - y_{w,i}$，$u_2 = (y_k + w_k/2) - y_{w,i}$，原函数为：
   $$
   \Phi_h(u) = \frac{1}{2}u\ln(u^2 + h^2) - u + h\arctan\!\left(\frac{u}{h}\right).
   $$

3. **任意宽度共面扁平条带 $k$（宽 $w_k$）—条带 $m$（宽 $w_m$），中心距 $d = |y_k - y_m|$**：  
   定义辅助函数 $F(x) = \frac{1}{2}x^2\left(\ln|x| - \frac{3}{2}\right)$（且 $F(0)=0$），通过二重解析积分可得适用于**非均匀条带宽度**的精确闭式 GMD：
   $$
   \overline{\ln R}_{km} = \frac{1}{w_k w_m}\int_{-w_k/2}^{w_k/2}\int_{-w_m/2}^{w_m/2} \ln|d + \eta - \xi|\,\mathrm{d}\xi\,\mathrm{d}\eta
   $$
   $$
   = \frac{F\!\left(d+\frac{w_k+w_m}{2}\right) - F\!\left(d+\frac{w_k-w_m}{2}\right) - F\!\left(d-\frac{w_k-w_m}{2}\right) + F\!\left(d-\frac{w_k+w_m}{2}\right)}{w_k w_m}.
   $$
   当 $w_k=w_m=w$ 时，上式自动退化为均匀条带公式 $\frac{F(d+w)-2F(d)+F(d-w)}{w^2}$；当 $k=m$（$d=0$）时，自动给出精确自平均对数距离 $\ln w - \frac{3}{2}$。

在自由空间（均匀介质 $\varepsilon_0,\mu_0$）中，由准 TEM 互逆关系直接得到单位长电容矩阵：
$$
\mathbf{C}_x = \mu_0 \varepsilon_0 \mathbf{L}_x^{-1}.
$$
显然 $\mathbf{L}_x = \mathbf{L}_x^T \succ 0$ 且 $\mathbf{C}_x = \mathbf{C}_x^T \succ 0$。对于板两端无线缆悬伸区（仅含 $N_g$ 条带）与拼缝紧固件桥接区（含 $N_w$ 根导线 + 集合 $\mathcal{B}$ 中 $N_b$ 条紧固件条带），只需取对应导体子集按同式构造局部 $(\mathbf{L}_{\text{gnd}}, \mathbf{C}_{\text{gnd}})$ 与 $(\mathbf{L}_b, \mathbf{C}_b)$ 即可。

---

### 2.2 双面一维趋肤表面阻抗与正交各向异性扩展

有限厚度 $t_g$ 导电薄板处于外部双侧电磁场激励下时，内部电流沿厚度 $z$ 方向满足一维扩散方程。设面板沿主轴 $\alpha \in \{x, y\}$ 的电导率为 $\sigma_\alpha$（对各向同性材料 $\sigma_x=\sigma_y=\sigma$；对单向 CFRP 层合板 $\sigma_x\neq \sigma_y$），传播常数为 $\gamma_\alpha(\omega) = \sqrt{j\omega\mu_0\sigma_\alpha}$（取 $\Re(\gamma_\alpha)>0$）。双面受激薄板的精确等效片表面阻抗（单位：$\Omega/\square$）为：

$$
Z_{s,\alpha}(\omega) = \frac{\gamma_\alpha}{2\sigma_\alpha}\coth\!\left(\frac{\gamma_\alpha t_g}{2}\right) = \frac{\gamma_\alpha}{2\sigma_\alpha}\cdot\frac{1 + e^{-\gamma_\alpha t_g}}{1 - e^{-\gamma_\alpha t_g}}.
$$

该解析式具有两个关键优势：
1. **全频段无缝过渡**：在低频极限（趋肤深度 $\delta_\alpha = \sqrt{2/(\omega\mu_0\sigma_\alpha)} \gg t_g$）时，$Z_{s,\alpha} \to \frac{1}{\sigma_\alpha t_g} + j\omega\frac{\mu_0 t_g}{12}$，精确还原直流体电阻与薄板内电感；在高频极限（$\delta_\alpha \ll t_g$）时，$Z_{s,\alpha} \to \frac{1+j}{2\sigma_\alpha\delta_\alpha}$，精确对应薄板上下双表面并联的趋肤阻抗。由此无需任何三维厚度网格即可精确覆盖铝板（转折点 `~20 kHz`）与 CFRP（转折点 `~9 MHz`）的完整趋肤过渡区。
2. **与全波参考严格一致**：该公式与 FEKO 双面导电薄片表面阻抗模型（`SK` 卡模式 3）完全一致，确保对比误差纯源于准 TEM 与三维全波模型差异而非材料定义偏差。

---

### 2.3 纵向多导体传输线节段导纳（无溢出模态公式）

沿 $x$ 方向将参考板划分为 $M-1$ 个节段 $[x_m, x_{m+1}]$（长 $\ell_m = x_{m+1}-x_m$），其中在拼缝两侧 $x_{sL}, x_{sR}$ 及线缆端接点 $x_{wL}, x_{wR}$ 处强制布置截面节点，并在活跃段向拼缝方向采用切比雪夫/幂律加密。在第 $m$ 个节段上，单位长串行阻抗与并联导纳矩阵为：

$$
\mathbf{Z}^{(m)}(\omega) = j\omega \mathbf{L}_x^{(m)} + \operatorname{diag}\!\left(\mathbf{0}_{N_w},\; \frac{Z_{s,x}^{(m)}(\omega)}{w_1}, \dots, \frac{Z_{s,x}^{(m)}(\omega)}{w_{N_g}}\right), \qquad \mathbf{Y}^{(m)}(\omega) = j\omega \mathbf{C}_x^{(m)}.
$$

对 $\mathbf{Z}^{(m)}\mathbf{Y}^{(m)}$ 做特征分解 $\mathbf{Z}^{(m)}\mathbf{Y}^{(m)} = \mathbf{S}\operatorname{diag}(\gamma_i^2)\mathbf{S}^{-1}$（选定 $\Re(\gamma_i) \ge 0$），可得该节段关于两端电压电流 $\begin{bmatrix}\mathbf{I}_L \\ \mathbf{I}_R\end{bmatrix} = \mathbf{Y}_{\text{span}}^{(m)}\begin{bmatrix}\mathbf{V}_L \\ \mathbf{V}_R\end{bmatrix}$ 的精确二端口导纳矩阵：

$$
\mathbf{Y}_{\text{span}}^{(m)} = \begin{bmatrix} \mathbf{A}_m & \mathbf{B}_m \\ \mathbf{B}_m & \mathbf{A}_m \end{bmatrix}
$$

为避免高频长节段或高损耗 CFRP 下的双曲函数数值溢出，采用纯衰减指数因子 $e_i = e^{-\gamma_i \ell_m}$ 表达：

$$
\mathbf{A}_m = \left(\mathbf{Z}^{(m)}\right)^{-1}\mathbf{S}\operatorname{diag}\!\left(\gamma_i\frac{1+e_i^2}{1-e_i^2}\right)\mathbf{S}^{-1}, \qquad
\mathbf{B}_m = -\left(\mathbf{Z}^{(m)}\right)^{-1}\mathbf{S}\operatorname{diag}\!\left(\frac{2\gamma_i e_i}{1-e_i^2}\right)\mathbf{S}^{-1}.
$$

---

### 2.4 正交解耦横向回流网络与二维矩形片局部电感 $\mathbf{L}_y$

在参考板 $z=0$ 平面上，面电流密度分解为纵向与横向两正交分量：$\mathbf{J}_s(x,y) = J_x(x,y)\hat{\mathbf{x}} + J_y(x,y)\hat{\mathbf{y}}$。根据矢量磁位互感积分：

$$
M_{xy} = \frac{\mu_0}{4\pi}\iint\!\!\iint \frac{(\hat{\mathbf{x}}\cdot\hat{\mathbf{y}})}{|\mathbf{r}-\mathbf{r}'|}\,\mathrm{d}S\,\mathrm{d}S' \equiv 0,
$$

**纵向电流 $J_x$ 与横向电流 $J_y$ 之间不存在直接磁互感**，二者仅通过电荷守恒（每个截面节点处的基尔霍夫电流定律 KCL：$\nabla_s\cdot\mathbf{J}_s + j\omega\rho_s = 0$）实现强电耦合。正是这一严格的物理正交性，使我们能够在不破坏纵向 MTL 结构的前提下，在各截面节点 $x_m$ 处精确挂载横向回流网络。

对每个截面节点 $x_m$，定义其不跨过拼缝开槽的纵向从属宽度 $\Delta x_m$：
$$
\Delta x_m = \frac{1}{2}\left(\ell_{m-1}\cdot\mathbf{1}_{m\neq m_{sR}} + \ell_m\cdot\mathbf{1}_{m\neq m_{sL}}\right),
$$
易见左面板与右面板所有节点从属宽度之和精确等于各自面板的物理长度。在节点 $x_m$ 上，相邻两纵向条带 $k$ 与 $k+1$ 之间形成一条横向电流支路 $p=(m,k)$，其几何区域为位于 $(x_{c,m}, y_{c,k})$、尺寸为 $\Delta x_m \times s_k$ 的矩形片，其中 $s_k = y_{k+1}-y_k$ 为相邻条带中心距，$y_{c,k} = \frac{1}{2}(y_k+y_{k+1})$。全板共 $N_y = M(N_g-1)$ 条横向支路。

1. **横向内部片阻抗（对角阵）**：
   $$
   Z_{\perp,\text{int},p}(\omega) = Z_{s,y}^{(m)}(\omega)\cdot\frac{s_k}{\Delta x_m}.
   $$

2. **全局耦合横向局部电感矩阵 $\mathbf{L}_y \in \mathbb{R}^{N_y\times N_y}$**：  
   任意两条共面 $y$ 向矩形电流片 $p,q$ 之间的精确局部互感为：
   $$
   L_{y,pq} = \frac{\mu_0}{4\pi}\cdot\frac{1}{\Delta x_p \Delta x_q}\iint_{S_p}\!\!\iint_{S_q}\frac{1}{\sqrt{(x-x')^2+(y-y')^2}}\,\mathrm{d}x\,\mathrm{d}y\,\mathrm{d}x'\,\mathrm{d}y' = \frac{\mu_0}{4\pi}\,s_p s_q\,\overline{\left(\frac{1}{R}\right)}_{S_p\times S_q}.
   $$
   为实现机器精度且高频无奇异快速装配，利用库仑核的拉普拉斯–高斯积分恒等式：
   $$
   \frac{1}{R} = \frac{2}{\sqrt{\pi}}\int_0^{\infty} e^{-s^2[(x-x')^2+(y-y')^2]}\,\mathrm{d}s,
   $$
   将四重面积分严格分离为两个一维区间高斯积分之积 $\mathcal{I}_x(s)\mathcal{I}_y(s)$，其中一维区间均值 $\mathcal{I}(s; d, a, b)$ 可用误差函数 $\operatorname{erfcx}(\cdot)$ 解析给出，高频尾部 $s\in[s_{\max},\infty)$ 的自项奇异性由解析渐近尾积分严格闭合。由于 $\mathbf{L}_y$ **完全与频率、材料和拼缝紧固件配置无关**，对固定板网格仅需在预处理阶段计算一次（$N_g=48, M=16$ 时仅耗时 `1.37 s`）。

3. **横向导纳矩阵装配**：  
   设支路—节点关联矩阵 $\mathbf{A}_y \in \mathbb{R}^{N_y \times N_{\text{tot}}}$，第 $p=(m,k)$ 行仅在节点 $(m,k)$ 处为 $-1$、在 $(m,k+1)$ 处为 $+1$。横向支路总阻抗矩阵为：
   $$
   \mathbf{Z}_y(\omega) = \operatorname{diag}\!\left(\mathbf{Z}_{\perp,\text{int}}(\omega)\right) + j\omega\mathbf{L}_y.
   $$
   由支路电流 $\mathbf{I}_y = \mathbf{Z}_y^{-1}\mathbf{A}_y\mathbf{V}$ 与节点注入电流 $\Delta\mathbf{I}_\perp = \mathbf{A}_y^T\mathbf{I}_y$，得到对全局导纳矩阵的横向耦合贡献：
   $$
   \Delta\mathbf{Y}_\perp(\omega) = \mathbf{A}_y^T \mathbf{Z}_y(\omega)^{-1} \mathbf{A}_y.
   $$

---

### 2.5 拼缝紧固件拓扑、接触阻抗 $Z_c$ 与端接引线电感

- **拼缝间隙与离散紧固件**：在拼缝节段 $[x_{sL}, x_{sR}]$ 上，非紧固件条带完全断开；仅在紧固件集合 $\mathcal{B}$ 对应的条带上装配宽度为 $g$ 的局部 MTL 节段 $\mathbf{Y}_{\text{span}}^{(\text{seam})}$。
- **紧固件接触阻抗 $Z_c(\omega) = R_c + j\omega L_c$**：实际航空紧固件存在界面氧化膜接触电阻 $R_c$ 及螺栓局部搭接电感 $L_c$。设某独立紧固件 $f$ 跨越 $n_f$ 条细分条带（条带总宽 $w_f = \sum_{k\in\mathcal{B}_f} w_k$），则分配至每条带单位长的附加串联阻抗为 $\Delta Z_{\text{pul},k} = \frac{Z_{c,f}(\omega)}{g}\cdot\frac{w_f}{w_k}$（保证各并联条带总并联阻抗严格等于 $Z_{c,f}(\omega)$），直接叠加于拼缝节段阻抗矩阵对角元上。
- **端接负载臂与垂直接地引线**：线对两端通过长 $s/2$ 的水平负载臂（含电阻 $R_L$ 与解析自感 $L_{\text{arm}} = \frac{\mu_0 (s/2)}{2\pi}\left[\ln\frac{s}{r_a}-1\right]$）汇至中心抽头节点 $N$，再经长 $h$ 的垂直接地引线（解析自感 $L_{\text{gnd}} = \frac{\mu_0 h}{2\pi}\left[\ln\frac{2h}{r_a}-1\right]$）对称接入下方相邻参考条带。将上述所有支路导纳叠加，即得全局节点方程：
  $$
  \mathbf{Y}_{\text{glob}}(\omega)\mathbf{V}(\omega) = \mathbf{I}_{\text{src}}(\omega).
  $$

---

### 2.6 核心数学性质严格证明（Reciprocity, Passivity & Consistency）

**定理 1（精确互易性）**：对任意频率 $\omega > 0$、任意异质各向异性材料分布及任意非对称紧固件拓扑，全局导纳矩阵满足复对称性 $\mathbf{Y}_{\text{glob}}(\omega)^T = \mathbf{Y}_{\text{glob}}(\omega)$，因而多端口网络散射/导纳参数严格互易。

*证明*：  
(1) 纵向节段中 $\mathbf{L}_x, \mathbf{C}_x$ 均为实对称矩阵，片阻抗为对角阵，故 $\mathbf{Z}^{(m)}, \mathbf{Y}^{(m)}$ 均复对称。对任意解析函数 $f(z)$，由 $(\mathbf{Z}\mathbf{Y})^T = \mathbf{Y}\mathbf{Z} = \mathbf{Z}^{-1}(\mathbf{Z}\mathbf{Y})\mathbf{Z}$ 可得 $\mathbf{Z}^{-1}f(\mathbf{Z}\mathbf{Y})$ 复对称，故 $\mathbf{A}_m^T=\mathbf{A}_m, \mathbf{B}_m^T=\mathbf{B}_m$，进而 $\mathbf{Y}_{\text{span}}^{(m)}$ 复对称；  
(2) 横向阻抗矩阵中 $\mathbf{L}_y = \mathbf{L}_y^T$ 且 $\operatorname{diag}(\mathbf{Z}_{\perp,\text{int}})$ 对角，故 $\mathbf{Z}_y^T = \mathbf{Z}_y \implies (\mathbf{Z}_y^{-1})^T = \mathbf{Z}_y^{-1}$，经合同变换 $\Delta\mathbf{Y}_\perp^T = (\mathbf{A}_y^T \mathbf{Z}_y^{-1}\mathbf{A}_y)^T = \Delta\mathbf{Y}_\perp$；  
(3) 端接臂、接地引线与紧固件阻抗均为二端无源标量支路，其印章矩阵天然对称。综上 $\mathbf{Y}_{\text{glob}}^T = \mathbf{Y}_{\text{glob}}$。$\blacksquare$

**定理 2（严格无源性）**：对任意 $\omega > 0$、$\sigma_x, \sigma_y > 0$ 及 $\Re(Z_c)\ge 0$，任意非零复节点电压向量 $\mathbf{V}\in\mathbb{C}^{N_{\text{tot}}}$ 对应的有功耗散功率严格非负：
$$
P_{\text{diss}}(\omega) = \frac{1}{2}\Re\!\left(\mathbf{V}^H \mathbf{Y}_{\text{glob}}(\omega)\mathbf{V}\right) \ge 0.
$$

*证明*：  
(1) 先证片阻抗实部严格为正：设 $u = \frac{1}{2}\gamma_\alpha t_g = (1+j)\xi$（$\xi = \frac{t_g}{2\delta_\alpha} > 0$），直接计算得
$$
\Re\!\left(Z_{s,\alpha}(\omega)\right) = \frac{1}{2\sigma_\alpha\delta_\alpha}\cdot\frac{\sinh(2\xi) + \sin(2\xi)}{\cosh(2\xi) - \cos(2\xi)} > 0 \quad (\forall\,\xi > 0).
$$
(2) 横向部分：因 $\mathbf{L}_y$ 源于正定核 $1/R$ 的伽辽金离散，故 $\mathbf{L}_y \succ 0$；结合 $\Re(Z_{s,y})>0$，埃尔米特部分 $\frac{1}{2}(\mathbf{Z}_y + \mathbf{Z}_y^H) = \operatorname{diag}(\Re(\mathbf{Z}_{\perp,\text{int}})) \succ 0$。令 $\mathbf{u} = \mathbf{Z}_y^{-1}\mathbf{A}_y\mathbf{V}$，则
$$
\Re\!\left(\mathbf{V}^H \Delta\mathbf{Y}_\perp \mathbf{V}\right) = \Re\!\left(\mathbf{u}^H \mathbf{Z}_y^H \mathbf{u}\right) = \mathbf{u}^H \frac{\mathbf{Z}_y + \mathbf{Z}_y^H}{2}\mathbf{u} \ge 0.
$$
(3) 纵向 MTL 节段：因 $\frac{1}{2}(\mathbf{Z}^{(m)} + \mathbf{Z}^{(m)H}) = \operatorname{diag}(\mathbf{0}, \Re(Z_{s,x})/w_k) \succeq 0$ 且 $\frac{1}{2}(\mathbf{Y}^{(m)} + \mathbf{Y}^{(m)H}) = \mathbf{0}$，由有损均匀多导体传输线能量守恒定理，对任意终端电压均有 $\Re(\mathbf{V}_{\text{span}}^H \mathbf{Y}_{\text{span}}^{(m)}\mathbf{V}_{\text{span}}) \ge 0$；  
(4) 端接电阻 $R_L > 0$ 与紧固件 $R_c \ge 0$ 贡献严格半正定实部。各项相加即得全局无源性。$\blacksquare$

**定理 3（规范不变性与连续板虚切一致性）**：  
(1) 关联矩阵 $\mathbf{A}_y$ 的每一行满足行和为零（$\mathbf{A}_y\mathbf{1}_g = \mathbf{0}$），因此纯共模整体电位平移在横向网络中不产生任何寄生电流；  
(2) 当 $\mathcal{B} = \{1,\dots,N_g\}$（全宽连续无拼缝）且 $Z_c = 0$ 时，拼缝节段退化为标准纵向节段，双面同质板在任意虚切位置 $x_s$ 下的解严格退化为无切分连续参考板（且关于左右对换 `AC` $\leftrightarrow$ `CA` 满足镜像对称 FEXT 恒等）。$\blacksquare$

---

## III. 数值验证方案与 IEEE T-EMC 实验矩阵设计（Verification & Experimental Matrix）

为确保方法验证的严谨性与外推可信度，本研究建立与全波 FEKO 2020 MoM（表面三角网格 + 双面薄片阻抗 `SK` 卡模式 3）的严格同几何、同材料、同端口定义对照体系。参考板统一基准尺寸为 $240\,\text{mm}\times 120\,\text{mm}\times 1.3\,\text{mm}$，两对平行差分线位于 $h=4\,\text{mm}$、$x\in[20,220]\,\text{mm}$、$y=\{-11.1,-8.9,+8.9,+11.1\}\,\text{mm}$（$r_w=0.55\,\text{mm}, r_a=0.055\,\text{mm}$），拼缝宽 $2\,\text{mm}$（$x\in[119,121]\,\text{mm}$），紧固件宽 $5\,\text{mm}$。

### 表 I：IEEE T-EMC 完整实验验证矩阵（已完成项 vs 终稿扩充项）

| 实验组 | 研究目标 | 参数配置与工况 | 全波参考 / 验证方式 | 状态 |
| :--- | :--- | :--- | :--- | :--- |
| **E0：全波网格收敛与物理自检** | 确认 FEKO 基准自身收敛精度，验证 TC-DG 互易/无源/纵向收敛/镜像对称 | `AC_edge2`：`M1` (7,092 未知量) vs `M2` (20,902 未知量) @ `10/100 MHz`；`TC-DG` $n_{\text{sub}}$ `6->12`、`AC/CA` 互换 | FEKO `M1/M2` 对比 + 代数残差检查 | **已完成** |
| **E1：异质面板与典型拼缝基准** | 验证模型在不同材质组合与紧固件拓扑下相对 `Legacy_DG` 的精度飞跃 | `AA/CC/AC` $\times$ `continuous/edge2` + `AC_center1`（共 7 工况 $\times$ 4 频点 = 28 组） | FEKO `M1`（28 组全波） | **已完成** |
| **E2：横向电感 $\mathbf{L}_y$ 消融实验** | 证明横向磁通储能 $\mathbf{L}_y$ 是拼缝串扰不可或缺的核心物理项 | `TC_DG_MTL`（完整）vs `TC_DG_noLy`（仅保留 $Z_{s,y}$）vs `Legacy_DG` | 同 E1 全波基准 | **已完成** |
| **E3：非均匀条带加密与残差归因** | 分离离散误差与准 TEM/局部缩颈建模边界 | `Unif48` ($w_g=2.5\,\text{mm}, M=16$) vs `NonUnif64` ($0.833\,\text{mm}$ 局部加密, $M=26$) | 同 E1 全波基准 | **已完成** |
| **E4：7 组未见参数留出盲测** | 零调参验证跨接触电阻、非对称紧固件、线高、负载与电导率的外推能力 | `Rc50m`, `Rc500m`, `asym3` ($y=-45,+10,+45\,\text{mm}$), `h8mm`, `R200`, `sig2k`, `sig40k`（28 组） | FEKO `M1`（28 组未见全波） | **已完成** |
| **E5：物理机理扫描与 2D 回流重构** | 揭示 20:1 各向异性 CFRP 频率翻转与 $Z_c=R_c+j\omega L_c$ 频段主导规律 | 45 频点对数扫频（`100 kHz–300 MHz`）$\times$ 14 组材料/阻抗配置；4 工况板面 $\mathbf{J}_s(x,y)$ 矢量场 | 边界点由 FEKO `sig2k/40k/Rc` 验证 | **已完成** |
| **E6：宽带高频扫频与多拼缝扩展** | 验证 `100 kHz–500 MHz` 连续共振曲线与偏心拼缝、三板双拼缝/交错双拼缝泛化 | 81 频点密集扫频（`0.1–500 MHz`）；`AC_edge2` + `AC_shift70_edge2` + `ACA_double_edge2` + `ACA_double_stagger` | FEKO `M1`（28 组新全波，总计 32 频点对照） | **已完成** |
| **E7：实物 VNA 暗室/台面实测** *(投稿终稿可选加分)* | 实测铝–CFRP 螺栓搭接试件的 $S_{21}/S_{31}/S_{41}$ 验证工程落地性 | 实测板尺寸与 E1 对齐，双端 SMA/Balun 或四端口 VNA 直接提取混合模式 $S_{cc}, S_{dd}$ | 4 端口 VNA 实测 + 接触电阻四线法标定 | *规划中* |

---

## IV. 验证结果、物理机理分析与讨论（Results & Discussion）

### 4.1 数值收敛性、代数性质与加速比

- **FEKO 参考网格收敛（E0）**：在 `AC_edge2` 上由 `M1`（`4,624` 三角形、`7,092` 未知量）加密至 `M2`（`20,902` 未知量），`10 MHz` 下 CM NEXT 变化 `-0.223 dB / -0.231°`、DM NEXT `-0.037 dB / -0.091°`；`100 MHz` 下 CM NEXT `-0.257 dB / -0.053°`、DM NEXT `-0.088 dB / -0.479°`，确认 `M1` 基准精度优于 `~0.26 dB / 0.5°`。
- **TC-DG-MTL 自身收敛与严格代数检验**：
  - 互易误差 $\max\|\mathbf{Y}_{\text{glob}}-\mathbf{Y}_{\text{glob}}^T\|_F/\|\mathbf{Y}_{\text{glob}}\|_F = 0.0$；
  - 线性求解最大相对残差 $1.86\times 10^{-10}$；
  - 所有工况端口有功输入功率严格为正（$\min P_{\text{in}} = 8.17\times 10^{-5}\,\text{W} > 0$）；
  - 纵向节段数加倍（$n_{\text{sub,half}}: 6\to 12$）引起的 CM/DM NEXT/FEXT 变化 $\le 0.18\,\text{dB} / 0.34^\circ$；
  - 左右镜像对称性检验（`AC` vs `CA` FEXT）相对误差 $\le 3.0\times 10^{-4}$。

### 表 II：计算效率对比（AMD EPYC 9654 平台，同一算例集）

| 求解方法 | 自由度 / 未知量 | 预处理耗时（一次性） | 单频点求解耗时 | 相对 FEKO M1 加速比 | 相对 FEKO M2 加速比 |
| :--- | :---: | :---: | :---: | :---: | :---: |
| FEKO MoM (`M2` 加密参考) | 20,902 | — | `~1470 s` | 0.066× | 1× |
| FEKO MoM (`M1` 标准参考) | 7,080–7,402 | — | `~97 s` | 1× | 15× |
| **TC-DG-MTL (`NonUnif64`)** | 1,664 节点 / 1,638 横向支路 | `6.63 s` | **`0.735 s`** | **132×** | **2,000×** |
| **TC-DG-MTL (`Unif48`)** | 728 节点 / 752 横向支路 | `1.37 s` | **`0.230 s`** | **422×** | **6,390×** |

---

### 4.2 拼缝基准验证与 $\mathbf{L}_y$ 消融分析（E1 & E2）

全波 FEKO 首先明确了拼缝绕流的工程严重性：在 `10–300 MHz` 范围内，相对于连续参考板，双边缘紧固件（`edge2`）使共模 NEXT/FEXT 剧增 **`+8.3` 至 `+11.2 dB`**；即使在两线对正中布置单颗紧固件（`center1`），共模串扰仍抬升 **`+3.8` 至 `+5.9 dB`**。

### 表 III：拼缝算例（`AA_edge2`, `CC_edge2`, `AC_edge2`, `AC_center1`，`10–300 MHz`）综合误差统计

| 模式 | 方法 | 平均 `|NEXT|` 误差 (dB) | 平均 `|FEXT|` 误差 (dB) | 最大幅度误差 (dB) | 平均相位误差 (°) |
| :---: | :--- | :---: | :---: | :---: | :---: |
| **CM** | `Legacy_DG`（无横向耦合） | 12.70 | 12.35 | 21.37 | 23.7 |
| **CM** | `TC_DG_noLy`（仅横向电阻，消融 $\mathbf{L}_y$） | 5.93 | 5.01 | 8.83 | 7.6 |
| **CM** | **`TC_DG_MTL` (`Unif48`，完整模型)** | **0.90** | **0.70** | **2.90** | **2.0** |
| **DM** | `Legacy_DG` | 7.54 | 10.38 | 12.45 | 14.3 |
| **DM** | **`TC_DG_MTL` (`Unif48`，完整模型)** | **0.54** | **1.31** | **2.44** | **3.6** |

图 1 与图 2 展示了各方法在 `AC_edge2`、`AC_center1` 及全部 7 个基准工况下的频率响应与误差分布：
- `Legacy_DG` 因缺失板内横向绕流路径，在共模与差模下均彻底失真（误差 `12–22 dB`）；
- `TC_DG_noLy` 仅引入横向片电阻后，在 `AA_edge2` 上仍存在 `-6.4` 至 `-8.8 dB` 的低估，证明在金属及高频 CFRP 拼缝上，**横向绕流激发的磁场电感 $\omega\mathbf{L}_y$ 远超横向片电阻，是决定拼缝转移阻抗的主导项**；
- 完整 `TC_DG_MTL` 无需任何经验修正即在 `edge2` 类拼缝上将 CM 误差压缩至 `0.1–0.8 dB`、`0.1–4.3°`。

![图 1：AC_edge2 与 AC_center1 拼缝工况下 FEKO M1/M2 与 Legacy_DG、TC_DG_noLy、TC_DG_MTL 的共模/差模频率响应对比](./pilot_seam_comparison.png)

![图 2：全部 7 组基准工况（连续板与拼缝板）在 1–300 MHz 下的误差全景对比](./pilot_seam_all_cases.png)

---

### 4.3 非均匀横向条带加密与残差物理归因（E3）

为检验 `Unif48` 在 `AC_center1` 共模（峰值 `-2.90 dB`）与差模 FEXT（`10 MHz` 处约 `-1.9` 至 `-2.4 dB`）上剩余的 `1–2 dB` 残差究竟源于网格离散还是准 TEM 模型物理边界，本文进一步构造了 `NonUnif64` 非均匀加密模型（线对下方与中心紧固件处条带由 `2.5 mm` 加密至 `0.833 mm`，边缘紧固件 `1.25 mm`，纵向向拼缝呈幂律加密至 26 截面）。结果汇总如表 IV：

### 表 IV：均匀 `Unif48` vs 非均匀加密 `NonUnif64` 对照（`1–300 MHz`，误差相对 FEKO M1）

| 评估子集 | 模式 | 模型 | 平均 `|NEXT|` (dB) | 平均 `|FEXT|` (dB) | 最大 `|dB|` | 平均相位 (°) |
| :--- | :---: | :--- | :---: | :---: | :---: | :---: |
| **全部拼缝 (`edge2+center1`)** | CM | `Unif48` (`0.23 s/pt`) | 0.89 | 0.74 | 2.90 | 1.8 |
| **全部拼缝 (`edge2+center1`)** | CM | `NonUnif64` (`0.74 s/pt`) | 0.91 | 0.74 | **2.60** | 1.8 |
| **仅 `AC_center1`** | CM | `Unif48` | 1.92 | 1.62 | 2.90 | 4.0 |
| **仅 `AC_center1`** | CM | `NonUnif64` | **1.64** | **1.36** | **2.60** | **3.8** |
| **全部拼缝 (`edge2+center1`)** | DM | `Unif48` | 0.47 | 1.12 | 2.44 | 3.5 |
| **全部拼缝 (`edge2+center1`)** | DM | `NonUnif64` | **0.47** | **0.97** | **2.21** | **3.2** |
| **仅 `AC_center1`** | DM | `Unif48` | 0.48 | 0.99 | 2.05 | 3.6 |
| **仅 `AC_center1`** | DM | `NonUnif64` | 0.50 | **0.79** | **1.71** | **3.3** |

该加密对照清晰分离了两类误差来源，为审稿人与工程使用者提供了透明的精度边界解释：
1. **网格收敛确认**：将条带加密 3 倍后，拼缝 DM FEXT 平均误差由 `1.12 dB` 压低至 **`0.97 dB`**（进入 `< 1 dB` 区间），`AC_center1` CM 误差在所有频点一致改善 `0.22–0.33 dB`（`100 MHz` 降至 `-1.02 dB`），`CC_edge2 / AC_edge2` 的 `1 MHz` CM 误差亦由 `-0.91 / -0.74 dB` 降至 `-0.56 / -0.42 dB`。整体而言，`Unif48` 距收敛极限仅差 `~0.2–0.3 dB`，已具备极佳性价比。
2. **剩余 `~1–1.5 dB` 残差的物理归因**：
   - **`AC_center1` CM 的 `-1.0` 至 `-1.6 dB` 残差**：中心紧固件长 `2 mm`、宽 `5 mm`，紧贴两线对之间（横向仅距 `10 mm`），回流在进入狭窄搭接颈口时存在显著的局部二维直角缩颈电感（Corner Constriction Inductance），而模型中 `2 mm` 搭接段采用了二维无限长 GMD 近似，未包含 `90°` 内折角的局部三维边缘效应（相比之下，`edge2` 需横向绕行 `30 mm`，大尺度绕流电感占绝对主导，故误差仅 `0.1–0.7 dB`）。
   - **DM FEXT 在 `10 MHz` 附近的 `-1.5` 至 `-2.2 dB` 残差**：差分对特征阻抗 $Z_{0,\text{DM}} \approx 158\,\Omega$，远端串扰受感性与容性耦合相消机制控制（$\text{FEXT} \propto L_m/R_L - C_m R_L$）。在 $R_L=50\,\Omega$ 下为感性主导相消，在盲测 $R_L=200\,\Omega$ 下翻转为容性主导相消（误差亦由 `-2.0 dB` 镜像翻转为 `+1.8 dB`），证实该残差并非拼缝本身引起，而是端接 $2.2\,\text{mm}$ 水平 $y$ 向负载臂与板面下方横向镜像回流之间微小互感被相消项放大所致。

---

### 4.4 七组未见参数留出盲测（E4）

在不修改模型任何代码与参数的条件下，针对 7 组全新未见工况（含真实紧固件接触电阻 `50 mΩ` 与 `500 mΩ`、非对称三紧固件 `asym3`、双倍线高 `h=8 mm`、高阻端接 `R_L=200 Ω` 及 CFRP 极端电导率边界 `2 kS/m` 与 `40 kS/m`，共 28 组 FEKO 全波求解）开展严格盲测。

### 表 V：7 组未见参数盲测误差统计（`1–300 MHz`，零调参）

| 盲测算例 | 检验维度 | CM `Legacy_DG` 最大误差 (dB) | CM `TC_DG_MTL` 平均/最大误差 (dB) | DM `TC_DG_MTL` 平均/最大误差 (dB) |
| :--- | :--- | :---: | :---: | :---: |
| `AC_edge2_Rc50m` | 接触电阻 `50 mΩ` | 18.48 | 0.41 / 0.71 | 0.74 / 2.04 |
| `AC_edge2_Rc500m` | 高接触电阻 `500 mΩ` | 17.66 | **0.33 / 0.77** | 0.74 / 2.05 |
| `AC_asym3` | 非对称 3 紧固件 ($-45,+10,+45\,\text{mm}$) | 15.38 | 0.64 / 1.06 | 0.81 / 2.33 |
| `AC_edge2_h8mm` | 线高翻倍 $h=8\,\text{mm}$ | 16.13 | **0.37 / 1.12** | **0.51 / 1.20** |
| `AC_edge2_R200` | 高阻负载 $R_L=200\,\Omega$ | 21.87 | 0.52 / 1.18 | 1.38 / 1.94 |
| `AC_edge2_sig2k` | 低电导率 CFRP (`2 kS/m`) | 16.89 | 0.55 / 0.84 | 0.61 / 1.69 |
| `AC_edge2_sig40k` | 高电导率 CFRP (`40 kS/m`) | 19.83 | 0.41 / 0.68 | 0.70 / 2.03 |
| **7 组盲测总计** | **28 组未见全波点** | **平均 12.78 / 12.93，最大 21.87** | **平均 `0.47 / 0.45`，最大 `1.18`（相位 `1.4°`）** | **平均 `0.57 / 1.03`，最大 `2.33`（相位 `3.1°`）** |

盲测精度甚至优于训练集平均水平，充分证明了模型的纯物理泛化能力（见图 3）。

![图 3：7 组未见留出盲测工况下 Legacy_DG 与 TC_DG_MTL 相对 FEKO M1 的共模与差模精度对比](./holdout_blind_validation.png)

---

### 4.5 二维回流绕流机理、接触阻抗与 CFRP 各向异性翻转（E5）

`TC-DG-MTL` 不仅给出端口串扰，还可直接由节点解重构全板二维面电流分布 $\mathbf{J}_s(x,y) = (J_x, J_y)$。图 4 清晰展示了 `10 MHz` 共模激励下四类结构的回流物理演化：
- **连续 Al–CFRP 板**：回流紧贴受激线对（$y=-10\,\text{mm}$）正下方直线返回，几乎无横向扩散；
- **双边缘紧固件（`AC_edge2`）**：回流抵达拼缝 $x=119\,\text{mm}$ 处被迫急剧向两侧 $y=\pm 40\,\text{mm}$ 偏转绕流，并在紧固件入口形成强烈电流拥挤热点，巨大的横向电流环路直接向受害线对（$y=+10\,\text{mm}$）注入磁通与横向压降；
- **单中心紧固件（`AC_center1`）**：回流集中涌向两线对中间的 $y=0$ 紧固件，虽然绕流距离短于 `edge2`，但高密度电流直接从受害线对旁穿过，形成强烈的近场耦合；
- **非对称三紧固件（`AC_asym3`）**：由于 $y=+10\,\text{mm}$ 紧固件恰位于受害线对正下方，回流沿最小阻抗路径跨过 $y=0$ 涌入该紧固件，呈现典型的非对称电流分流。

![图 4：10 MHz 共模激励下四种拼缝拓扑的参考板二维回流密度幅值与矢量流线图](./return_current_2d_vectors.png)

图 5 进一步展示了 `TC-DG-MTL` 宽带扫描（`100 kHz–300 MHz`）揭示的两项重要工程规律：
1. **紧固件接触阻抗 $Z_c = R_c + j\omega L_c$ 的频段主导规律**：当接触电阻由 `0` 增至 `500 mΩ` 时，`100 kHz` 处共模 NEXT 飙升 **`+14.7 dB`**（与 FEKO 在 `1 MHz` 与 `10 MHz` 处吻合至 `-0.13 dB` 和 `-0.44 dB`）；但在 `~30 MHz` 以上，由于横向绕流感抗 $\omega L_y$ 占据绝对主导，纯电阻 $R_c$ 的曲线汇合至理想紧固件基准线。相反，仅增加 `2 nH` 的紧固件搭接电感 $L_c$ 即会在 `30–300 MHz` 全高频段持续抬升共模串扰 **`+0.8` 至 `+1.0 dB`**。这为航空结构搭接设计指明了明确方向：**低频（`<10 MHz`）控接触电阻 $R_c$，高频（`>30 MHz`）控搭接几何电感 $L_c$ 与紧固件间距**。
2. **20:1 各向异性单向 CFRP 的频率交叉翻转现象**：将右半板设为 20:1 单向 CFRP（沿纤维方向 $\sigma_\parallel=40\,\text{kS/m}$，垂直纤维方向 $\sigma_\perp=2\,\text{kS/m}$），对比纤维沿线缆纵向铺设（`UD_0deg`: $\sigma_x=40\text{k}, \sigma_y=2\text{k}$）与横向铺设（`UD_90deg`: $\sigma_x=2\text{k}, \sigma_y=40\text{k}$）：
   - **低频段（`< 5 MHz`）**：`UD_90deg` 共模串扰比 `UD_0deg` 高出最高 **`+13.8 dB`**，因为此时沿 $200\,\text{mm}$ 线缆全长的纵向压降占主导，$\sigma_x$ 越低串扰越大；
   - **交叉点（`~6 MHz`）及中高频段（`6–150 MHz`）**：趋势发生翻转！`UD_0deg` 反超 `UD_90deg` 最高达 **`+1.0 dB`**（`36 MHz` 处），因为在拼缝高频绕流区，横向绕流阻力（由 $\sigma_y$ 决定）叠加于局部集肤阻抗之上，纤维横向铺设（高 $\sigma_y$）反而为拼缝横向绕流提供了低阻疏导通道！

![图 5：20:1 各向异性 CFRP 铺层方向引起的共模串扰频率交叉翻转（左）及紧固件接触阻抗 R_c/L_c 的宽带影响规律（右）](./anisotropy_and_zc_curves.png)

---

### 4.6 宽带高频共振（`0.1–500 MHz`）与偏心/多拼缝泛化验证（E6）

为验证模型向高频波段（跨越 $L>\lambda/4$ 共振区至 `500 MHz`）与复杂多板拼装结构（偏心拼缝与三板双拼缝）的通用性，实验 E6 将 `TC-DG-MTL` 推广至任意多拼缝拓扑，针对 4 种结构开展了 `100 kHz – 500 MHz` 81 频点连续扫频，并新增 28 组 FEKO M1 全波基准点（连同 E1 共 32 个频点对照）：
1. **`AC_edge2`（中心拼缝 $x_s=120\,\text{mm}$）**：补齐 `0.3–500 MHz` 共 10 频点；
2. **`AC_shift70_edge2`（偏心拼缝 $x_s=70\,\text{mm}$）**：打破纵向对称性，激发中高频 `NEXT` 与 `FEXT` 的显著分叉；
3. **`ACA_double_edge2`（Al–CFRP–Al 三板双拼缝，$x_{s1}=80\,\text{mm}, x_{s2}=160\,\text{mm}$，均采用双边缘紧固件）**：模拟复合材料机身舱板两端铆接于金属框的典型双拼缝叠加效应；
4. **`ACA_double_stagger`（交错双拼缝，$x_{s1}=80\,\text{mm}$ `edge2` + $x_{s2}=160\,\text{mm}$ `center1`）**：两道拼缝紧固件横向位置完全不重叠，迫使回流在中段 CFRP 板内形成剧烈的 S 形二维横向换道。

### 表 VI：实验 E6 宽带与多拼缝泛化误差统计（相对 FEKO M1，零拟合参数）

| 评估频段与子集 | 模式 | `Legacy_DG` 平均/最大误差 (dB) | **`TC-DG-MTL` 平均 NEXT/FEXT 误差 (dB)** | **`TC-DG-MTL` 最大误差 / 平均相位** |
| :--- | :---: | :---: | :---: | :---: |
| **`0.3–300 MHz`（全部 4 拓扑）** | **CM** | `13.73 / 13.95`（最大 `42.24`） | **`0.65 / 0.53`** | `2.08 dB` / **`1.5°`** |
| **`0.3–300 MHz`（全部 4 拓扑）** | **DM** | `6.80 / 8.74`（最大 `13.23`） | **`0.48 / 0.96`** | `2.12 dB` / **`3.1°`** |
| **`0.3–300 MHz`（3 组新偏心/双拼缝）** | **CM** | `13.49 / 13.85`（最大 `42.24`） | **`0.71 / 0.55`** | `2.08 dB` / **`1.7°`** |
| **`0.3–500 MHz`（含 $L>\lambda/4$ 全频段）** | **CM** | `13.59 / 14.16`（最大 `42.24`） | **`0.97 / 0.51`** | `6.47 dB`* / `5.5°` |
| **`0.3–500 MHz`（含 $L>\lambda/4$ 全频段）** | **DM** | `8.21 / 10.53`（最大 `24.79`） | **`0.97 / 1.25`** | `4.02 dB` / `5.1°` |

> *注：唯一大于 `2.4 dB` 的单点出现在 `ACA_double_stagger` 的 `500 MHz` CM NEXT 尖锐零点谷底附近（相位跳变 `-178.2°`，因准静态 $\mathbf{L}_y$ 在 $L>\lambda/4$ 时引起零点频率微小偏移）；同一频点下的 CM FEXT 误差仅 `+0.85 dB`。

如图 6 与图 7 所示：
- 在 **`ACA_double_stagger`** 中，由于两道拼缝无重合纵向条带，`Legacy_DG` 彻底断开回流回路而产生高达 **`+42.24 dB`** 的灾难性误差；而 `TC-DG-MTL` 在中段 CFRP 板内自然完成 S 形二维回流重构（图 7(b)），将 `1–300 MHz` CM FEXT 误差控制在 `-0.59` 至 `-1.54 dB`；
- 在 **`AC_shift70_edge2`** 中，`TC-DG-MTL` 精准复现了偏心拼缝在 `200–500 MHz` 引起的共模 `NEXT` 深谷与 `FEXT` 分离曲线（`≤300 MHz` 平均误差仅 **`0.39 dB`**，`≤500 MHz` 仅 **`0.51 dB`**）；
- 全频段 81 频点扫频在单拓扑上仅耗时 `~25 s`（`TC-DG-MTL` 单点 `~0.31 s`），而 FEKO M1 扫满 81 点需超过 2 小时，充分彰显了该模型在宽带谐振搜索与多拼缝优化中的工程优势。

![图 6：实验 E6 在 0.1–500 MHz 频段内对中心拼缝、偏心拼缝与两类三板双拼缝的共模宽带连续曲线验证](./e6_broadband_multiseam.png)

![图 7：实验 E6 偏心拼缝与交错双拼缝的 100 MHz 二维回流矢量重构（上）及 0.1–500 MHz 差模宽带验证（下）](./e6_multiseam_currents_and_dm.png)

---

### 4.7 模型适用边界与透明局限性说明

为保持学术严谨性，明确列出当前模型的物理适用边界与全波参考注意事项：
1. **准静态横向电感与高频上限**：横向局部电感 $\mathbf{L}_y$ 采用准静态核 $1/R$（未计入相位滞后 $e^{-jkR}/R$ 与横向位移电容），因此当板宽或线长超过约 $\lambda/4$（本算例 `>300–500 MHz`，对应辐射损耗与板腔谐振显著增强）时，相位与谐振峰误差将逐渐增大（如 `300 MHz` 处相位误差增至 `4–14°`）。后续可通过分段延时修正或与辐射电阻项耦合向 GHz 频段拓展。
2. **短颈紧固件局部三维缩颈效应**：当单颗极窄紧固件紧贴线对之间（如 `AC_center1`）时，二维无限长桥接 GMD 会低估局部折角缩颈电感约 `1–1.5 dB`；在工程需要更高精度时，可结合解析折角附加电感进一步修正。
3. **FEKO 参考算例的数值边界**：本文所有 FEKO `SK` 参考在 `2 mm` 窄拼缝边沿网格（`1 mm < t_g = 1.3 mm`）上均触发常规 `WARNING 2757`（但已通过 `M1->M2` 网格加密验证其收敛于 `0.26 dB` 以内）；且 `1 MHz` 处未开启低频稳定卡（`LE`），EFIE 条件数约 `2×10^{10}`，因此在综合统计中同时汇报了 `1–300 MHz` 全频段与 `10–300 MHz` 稳态频段数据。

---

## V. 结论（Conclusion）

本文针对金属–CFRP 异质面板与离散紧固件拼缝结构上的线束串扰预测难题，提出了零拟合参数的横向耦合离散地多导体传输线模型（`TC-DG-MTL`）。通过精确非均匀扁平条带 GMD、双面一维趋肤表面阻抗及正交解耦的二维横向局部电感网络，模型在严格保持互易性与无源性的同时，实现了较全波 MoM `130×–6400×` 的计算加速。在涵盖 86 组 FEKO 全波基准（含 7 组未见参数盲测、`0.1–500 MHz` 宽带扫频、偏心拼缝及三板交错双拼缝）的系统验证中，模型将传统分段 DG 高达 `12–42 dB` 的拼缝共模误差压降至亚 dB 级（盲测平均 `0.47/0.45 dB`，多拼缝 `≤300 MHz` 平均 `0.65/0.53 dB`），并成功揭示了紧固件接触电阻/电感频段分界与各向异性 CFRP 铺层串扰交叉翻转机理，为复合材料飞行器线束 EMC 快速布线评估与拼缝搭接优化提供了实用高效的理论与数值工具。

---

## 参考文献核心脉络（待排版为 IEEE 标准格式）
1. J. L. Rotgerink, H. Schippers, and F. Leferink, "Low-frequency crosstalk on finite-width composite ground planes using discrete ground and generalized image methods," *IEEE Trans. Electromagn. Compat.*, 2021.
2. C. R. Paul, *Analysis of Multiconductor Transmission Lines*, 2nd ed., Wiley-IEEE Press, 2008.
3. A. E. Ruehli, "Inductance calculations in a complex integrated circuit environment," *IBM J. Res. Develop.*, vol. 16, no. 5, pp. 470–481, 1972.
4. S. Schelkunoff, "The electromagnetic theory of coaxial transmission lines and cylindrical shields," *Bell Syst. Tech. J.*, 1934 (薄板双面转移/表面阻抗理论基础).
5. Altair FEKO 2020 User Manual, Thin Dielectric/Metallic Sheet (`SK` card) Skin-Effect Approximation.
