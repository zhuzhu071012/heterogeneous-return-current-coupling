# 第二章逐段中英文对照（有损介质推导、lon 上标版）

> 来源：同目录 `main.tex` 的第二章，整理日期：2026-12-02。首段已移入 A 节，采用保留介质损耗电导的推导；纵向单位长度参数统一用正体上标 $\mathrm{lon}$ 标记。英文从当前源码提取，中文逐段对应；含多组公式的长段按公式位置分块，公式中英文共用并保留原编号。新增两条电导关系沿用原稿的不编号格式。图题与表 II 集中列于文末；参考文献编号沿用完整论文。

[对应修改版 PDF](TC_DG_MTL_IEEE_TEMC_v2_1p5mm_sectionA_lossy_lon.pdf) · [英文 LaTeX 源码](main.tex)

## II. TC-DG-MTL Theoretical Formulation / 第二章 TC-DG-MTL 理论建模

### A. Conventional DG-MTL and Its Limitations / 常规 DG-MTL 及其局限性

**英文｜01**

Consider the wire–ground configuration illustrated in Fig. 1(a), where $N_w$ parallel cylindrical wires of radius $r_w$ are located at a height $h$ above a finite planar ground structure. The ground plate lies in the $z=0$ plane, with length $L_{\mathrm{tot}}$, width $W$, and thickness $t_g$. The wires extend along the longitudinal direction $x\in[x_{wL},x_{wR}]$. The ground structure consists of orthotropic panels with principal conductivities $(\sigma_x^{(p)},\sigma_y^{(p)})$, separated by one or more transverse seams of width $g^{(q)}=x_{sR}^{(q)}-x_{sL}^{(q)}$. Electrical conduction across each seam is provided by discrete metallic fasteners located within the corresponding regions $\mathcal{B}^{(q)}$.

**中文｜01**

考虑图 1(a) 所示的导线—接地结构，其中 $N_w$ 根半径为 $r_w$ 的平行圆柱形导线位于有限尺寸平面接地结构上方，高度为 $h$。接地板位于 $z=0$ 平面内，长度、宽度和厚度分别为 $L_{\mathrm{tot}}$、$W$ 和 $t_g$。导线沿纵向 $x\in[x_{wL},x_{wR}]$ 延伸。接地结构由主轴电导率为 $(\sigma_x^{(p)},\sigma_y^{(p)})$ 的正交各向异性板组成，各板之间由一个或多个横向接缝分隔，接缝宽度为 $g^{(q)}=x_{sR}^{(q)}-x_{sL}^{(q)}$。各接缝处的电气导通由位于相应区域 $\mathcal B^{(q)}$ 内的离散金属紧固件提供。

**英文｜02**

For modeling electromagnetic coupling between wires above a finite-conductivity ground plate, the discrete-ground multiconductor transmission line (DG-MTL) method [1] represents the ground plate as a set of equivalent longitudinal conductors. As illustrated in Fig. 1(b), a continuous homogeneous ground plate with isotropic conductivity $\sigma_g$ is discretized into $N_g$ parallel touching cylindrical conductors of diameter $d_g=t_g$, with their centers located at $z=-t_g/2$. Together with the $N_w$ overhead wires, these equivalent ground conductors form an $(N_w+N_g)$-conductor transmission line system referenced to a distant auxiliary conductor located at $(0,z_{\mathrm{dummy}})$.

**中文｜02**

为对有限电导率接地板上方导线之间的电磁耦合进行建模，离散地多导体传输线（DG-MTL）方法 [1] 将接地板表示为一组等效纵向导体。如图 1(b) 所示，将各向同性电导率为 $\sigma_g$ 的连续均匀接地板离散为 $N_g$ 根相互接触的平行圆柱导体，其直径为 $d_g=t_g$，中心位于 $z=-t_g/2$。这些等效接地导体与上方的 $N_w$ 根导线共同构成包含 $N_w+N_g$ 个导体的传输线系统，并以位于远处 $(0,z_{\mathrm{dummy}})$ 的辅助导体为参考。

**英文｜03**

The longitudinal voltage and current distributions are governed by the conventional MTL telegrapher equations [1, 20]:

**中文｜03**

纵向电压和电流分布由常规 MTL 电报方程 [1, 20] 描述：

$$
\frac{\mathrm{d}\mathbf{V}(x)}{\mathrm{d}x} = -\mathbf{Z}^{\mathrm{lon}}_{\mathrm{DG}}(\omega)\mathbf{I}(x),
\tag{1}
$$

$$
\frac{\mathrm{d}\mathbf{I}(x)}{\mathrm{d}x} = -\mathbf{Y}^{\mathrm{lon}}_{\mathrm{DG}}(\omega)\mathbf{V}(x).
\tag{2}
$$

**英文｜04**

Throughout this paper, the superscript $\mathrm{lon}$ identifies longitudinal per-unit-length (p.u.l.) parameters, whereas lumped branch and nodal-network quantities carry no such superscript. The subscripts $x$ and $y$ distinguish longitudinal and transverse directions. Using the $e^{j\omega t}$ convention, the surrounding medium is taken to be a homogeneous, isotropic, non-magnetic lossy dielectric with polarization-loss relative permittivity $\varepsilon_r(\omega)=\varepsilon'_r(\omega)-j\varepsilon''_r(\omega)$ and conductivity $\sigma_d(\omega)$. Define its effective dissipative conductivity as $\sigma_{d,\mathrm{eff}}=\sigma_d+\omega\varepsilon_0\varepsilon''_r\ge0$, with $\varepsilon'_r>0$. The p.u.l. impedance and admittance matrices are

**中文｜04**

本文中，上标 $\mathrm{lon}$ 表示纵向单位长度（p.u.l.）参数，集总支路量和节点网络量不带该上标。下标 $x$ 和 $y$ 分别表示纵向和横向。采用 $e^{j\omega t}$ 时间约定，将周围介质视为均匀、各向同性、非磁性的有损介质，其计入极化损耗的相对介电常数为 $\varepsilon_r(\omega)=\varepsilon'_r(\omega)-j\varepsilon''_r(\omega)$，电导率为 $\sigma_d(\omega)$。定义等效耗散电导率 $\sigma_{d,\mathrm{eff}}=\sigma_d+\omega\varepsilon_0\varepsilon''_r\ge0$，并取 $\varepsilon'_r>0$。单位长度阻抗矩阵和导纳矩阵为：

$$
\mathbf{Z}^{\mathrm{lon}}_{\mathrm{DG}}(\omega) = \mathbf{R}^{\mathrm{lon}}_w + \mathbf{Z}^{\mathrm{lon}}_{g,\mathrm{DG}}(\omega) + j\omega\mathbf{L}^{\mathrm{lon}}_{\mathrm{DG}},
\tag{3}
$$

$$
\mathbf{Y}^{\mathrm{lon}}_{\mathrm{DG}}(\omega) = \mathbf{G}^{\mathrm{lon}}_{\mathrm{DG}}(\omega)+j\omega\mathbf{C}^{\mathrm{lon}}_{\mathrm{DG}}(\omega)
\tag{4}
$$

**英文｜05**

where $\mathbf{G}^{\mathrm{lon}}_{\mathrm{DG}}$ accounts for conduction and polarization losses in the surrounding dielectric, separately from the conductor losses in $\mathbf{R}^{\mathrm{lon}}_w$ and $\mathbf{Z}^{\mathrm{lon}}_{g,\mathrm{DG}}$. Under thin-wire logarithmic approximations [1, 20], the p.u.l. external inductance and capacitance matrices are

**中文｜05**

其中，$\mathbf G^{\mathrm{lon}}_{\mathrm{DG}}$ 描述周围介质中的传导损耗和极化损耗，与 $\mathbf R^{\mathrm{lon}}_w$ 和 $\mathbf Z^{\mathrm{lon}}_{g,\mathrm{DG}}$ 所描述的导体损耗相区分。采用细线对数近似 [1, 20]，单位长度外电感矩阵和电容矩阵为：

$$
L^{\mathrm{lon}}_{\mathrm{DG},ii} = \frac{\mu_0}{2\pi}\ln\!\left(\frac{D_{i0}^2}{r_i r_0}\right),
\tag{5}
$$

$$
L^{\mathrm{lon}}_{\mathrm{DG},ij} = \frac{\mu_0}{2\pi}\ln\!\left(\frac{D_{i0}D_{j0}}{d_{ij} r_0}\right) \quad (i\neq j),
\tag{6}
$$

$$
\mathbf{C}^{\mathrm{lon}}_{\mathrm{DG}} = \mu_0\varepsilon_0\varepsilon'_r \bigl(\mathbf{L}^{\mathrm{lon}}_{\mathrm{DG}}\bigr)^{-1},
\tag{7}
$$

**英文｜06**

For the homogeneous surrounding dielectric, the same electrostatic geometry gives

**中文｜06**

对于均匀周围介质，相同的静电几何关系给出：

$$
\mathbf{G}^{\mathrm{lon}}_{\mathrm{DG}}=\frac{\sigma_{d,\mathrm{eff}}}{\varepsilon_0\varepsilon'_r}\mathbf{C}^{\mathrm{lon}}_{\mathrm{DG}}=\mu_0\sigma_{d,\mathrm{eff}}\bigl(\mathbf{L}^{\mathrm{lon}}_{\mathrm{DG}}\bigr)^{-1}.
$$

**英文｜07**

Here $D_{i0}$ is the distance from conductor $i$ to the auxiliary reference, $d_{ij}$ is the center-to-center spacing, and $r_i=r_w$ for wires or $r_i=d_g/2$ for ground cylinders. The auxiliary conductor carries zero net current and is assigned $z_{\mathrm{dummy}}=-100$ m and radius $r_0=r_w$. Each ground cylinder carries the axisymmetric cylindrical internal impedance $\mathbf{Z}^{\mathrm{lon}}_{g,\mathrm{DG}}=\operatorname{diag}(\mathbf{0}_{N_w}, z^{\mathrm{lon}}_{\mathrm{cyl}}\mathbf{I}_{N_g})$, written in compact modified-Bessel form (algebraically identical to the Kelvin-function expressions in [1]) as

**中文｜07**

其中，$D_{i0}$ 为导体 $i$ 到辅助参考导体的距离，$d_{ij}$ 为导体间的中心距离。对于上方导线，$r_i=r_w$；对于接地圆柱，$r_i=d_g/2$。辅助导体的净电流为零，其位置参数取为 $z_{\mathrm{dummy}}=-100\ \mathrm m$，半径取为 $r_0=r_w$。各接地圆柱具有轴对称圆柱内阻抗，组成矩阵 $\mathbf Z^{\mathrm{lon}}_{g,\mathrm{DG}}=\operatorname{diag}(\mathbf 0_{N_w},z^{\mathrm{lon}}_{\mathrm{cyl}}\mathbf I_{N_g})$。其紧凑的修正贝塞尔函数表达式如下，在代数上与文献 [1] 中的开尔文函数表达式相同：

$$
z^{\mathrm{lon}}_{\mathrm{cyl}}(\omega) = \frac{\gamma_{\mathrm{gd}}}{2\pi (d_g/2)\sigma_{\mathrm{gd}}}\frac{I_0(\gamma_{\mathrm{gd}} d_g/2)}{I_1(\gamma_{\mathrm{gd}} d_g/2)},
\tag{8}
$$

$$
\sigma_{\mathrm{gd}} = \frac{4}{\pi}\sigma_g,
\tag{9}
$$

**英文｜08**

where $\gamma_{\mathrm{gd}}=\sqrt{j\omega\mu_0\sigma_{\mathrm{gd}}}$ and the factor $4/\pi$ scales the conductivity of an inscribed circular cylinder to match the DC cross-sectional conductance of a $t_g\times t_g$ square slice. At the two plate ends ($x=0,L_{\mathrm{tot}}$), the $N_g$ ground cylinders are tied together only through a floating star admittance $\mathbf{Y}_{\hat{g}}=R_g^{-1}(\mathbf{I}_{N_g}-\frac{1}{N_g}\mathbf{J}_{N_g})$ ($R_g=1$ m$\Omega$), while remaining electrically disconnected from one another along the interior of the plate.

**中文｜08**

其中，$\gamma_{\mathrm{gd}}=\sqrt{j\omega\mu_0\sigma_{\mathrm{gd}}}$。系数 $4/\pi$ 用于修正内切圆柱的电导率，使其直流截面电导与 $t_g\times t_g$ 正方形切片一致。在平板两端 $(x=0,L_{\mathrm{tot}})$，$N_g$ 根接地圆柱仅通过浮置星形导纳 $\mathbf Y_{\hat g}=R_g^{-1}(\mathbf I_{N_g}-\frac{1}{N_g}\mathbf J_{N_g})$ 相互连接，其中 $R_g=1\ \mathrm{m}\Omega$；而在平板内部，它们彼此保持电气断开。

**英文｜09**

On an unbroken homogeneous plate where return currents flow predominantly along $\hat{\mathbf{x}}$ directly beneath the harness, this 1D longitudinal discretization is both compact and accurate [1]. When a transverse structural seam bridged by discrete fasteners interrupts the ground plane, however, conventional DG-MTL encounters a fundamental topological barrier: every ground conductor outside $\mathcal{B}^{(q)}$ terminates in an open circuit at $x_{sL}^{(q)}$ and $x_{sR}^{(q)}$. Because no interior transverse conduction path exists between adjacent strips, return currents driven beneath the wires cannot detour laterally along the seam banks into the fasteners; instead, they are either forced to travel longitudinally to the remote end ties $\mathbf{Y}_{\hat{g}}$ before redistributing or blocked completely in staggered multi-seam panels, causing 12–45 dB crosstalk errors.

**中文｜09**

对于无接缝的均匀平板，回流电流主要沿 $\hat{\mathbf x}$ 方向在导线正下方流动，此时这种一维纵向离散方式既紧凑又准确 [1]。然而，当接地平面被仅由离散紧固件桥接的横向结构接缝打断时，常规 DG-MTL 会遇到根本性的拓扑障碍：所有不属于 $\mathcal B^{(q)}$ 的接地导体，均在 $x_{sL}^{(q)}$ 和 $x_{sR}^{(q)}$ 处以开路终止。由于相邻条带之间不存在内部横向导电路径，导线下方激励的回流电流无法沿接缝两岸横向绕行并汇入紧固件；它们只能先沿纵向流至远端连接网络 $\mathbf Y_{\hat g}$ 再重新分配，或者在紧固件交错布置的多接缝板中被完全阻断，从而产生 12–45 dB 的串扰误差。

**英文｜10**

A precise distinction must also be drawn between the original DG-MTL of [1] and the seam-adapted baseline (*Seg-DG*) evaluated in Section IV. Original DG-MTL addresses only a single unbroken isotropic panel using buried touching cylinders and floating differential wire terminations ($R_d=100\,\Omega$), and therefore cannot directly represent a multi-panel fastened seam or ground-referenced CM port excitation. To isolate the physical contribution of transverse coupling without confounding longitudinal geometry errors, our numerical *Seg-DG* baseline adopts the segmented longitudinal coplanar flat-strip operator $\mathbf{Y}_{x,n}$ and ground-referenced port termination network $\mathbf{Y}_{\mathrm{term}}$ developed below, retains Rotgerink's end-only floating star ties $\mathbf{Y}_{\hat{g}}$, and sets $\mathbf{Y}_{y,n}=\mathbf{0}$. Consequently, differences between Seg-DG and TC-DG-MTL in Section IV measure strictly the impact of the interior transverse coupling network $\mathbf{Y}_{y,n}$.

**中文｜10**

还必须明确区分文献 [1] 中的原始 DG-MTL 与第四节中评估的接缝适配基线模型 *Seg-DG*。原始 DG-MTL 仅针对单块无接缝的各向同性板，采用埋置的相接圆柱以及浮置差模导线端接 $(R_d=100\ \Omega)$，因此无法直接表示多板紧固连接接缝，也无法直接表示以地为参考的共模端口激励。为单独考察横向耦合的物理贡献，避免纵向几何误差的干扰，本文数值计算中的 *Seg-DG* 基线采用下文建立的分段纵向共面扁平条带算子 $\mathbf Y_{x,n}$ 和以地为参考的端口端接网络 $\mathbf Y_{\mathrm{term}}$，保留 Rotgerink 模型中仅位于两端的浮置星形连接网络 $\mathbf Y_{\hat g}$，并令 $\mathbf Y_{y,n}=\mathbf 0$。因此，第四节中 Seg-DG 与 TC-DG-MTL 的差异，严格反映内部横向耦合网络 $\mathbf Y_{y,n}$ 的影响。

### B. Improved Longitudinal DG-MTL Model / 改进的纵向 DG-MTL 模型

**英文｜11**

Before introducing transverse coupling, three targeted upgrades convert $(\mathbf{Z}^{\mathrm{lon}}_{\mathrm{DG}},\mathbf{Y}^{\mathrm{lon}}_{\mathrm{DG}})$ into a seam-ready longitudinal nodal operator $\mathbf{Y}_{x,n}(\omega)$ while keeping the $N_w$ overhead wires as cylindrical conductors of radius $r_w$. Table II summarizes the exact formula inheritance. These longitudinal refinements build on established analytical parameterizations [9, 20, 36, 37] rather than new electromagnetic theory, and are adopted specifically to remove geometric bias, accommodate orthotropic panels, and expose interior nodal connection ports for the transverse network.

**中文｜11**

在引入横向耦合之前，首先通过三项针对性改进，将 $(\mathbf Z^{\mathrm{lon}}_{\mathrm{DG}},\mathbf Y^{\mathrm{lon}}_{\mathrm{DG}})$ 转换为能够处理接缝的纵向节点算子 $\mathbf Y_{x,n}(\omega)$，同时仍将上方的 $N_w$ 根导线表示为半径 $r_w$ 的圆柱导体。表 II 总结了具体的公式继承关系。这些纵向改进建立在已有的解析参数化方法 [9, 20, 36, 37] 之上，并非新的电磁理论；采用它们的具体目的是消除几何偏差、适配正交各向异性板，并为横向网络提供内部节点连接端口。

#### 1) Coplanar Flat-Strip Cross-Section / 共面扁平条带横截面

**英文｜12**

As illustrated in Fig. 1(c), the plate width $W$ is partitioned strictly in the $z=0$ plane into $N_g$ contiguous coplanar flat strips of center $y_k$ and arbitrary width $w_k$ ($\sum_{k=1}^{N_g} w_k = W$), while the overhead wires remain circular cylinders of radius $r_w$ at $z=h$. Replacing the thin-wire distances $(r_i,d_{ij})$ in (5)–(7) with standard analytical geometric mean distance (GMD) averages $\overline{\ln R}_{ij}$ [20, 36] transforms $\mathbf{L}^{\mathrm{lon}}_{\mathrm{DG}}\to\mathbf{L}^{\mathrm{lon}}_x$ and $\mathbf{C}^{\mathrm{lon}}_{\mathrm{DG}}\to\mathbf{C}^{\mathrm{lon}}_x$:

**中文｜12**

如图 1(c) 所示，在严格限定的 $z=0$ 平面内，将宽度为 $W$ 的平板划分为 $N_g$ 个连续相邻的共面扁平条带。各条带的中心位置为 $y_k$，宽度可任意取为 $w_k$，并满足 $\sum_{k=1}^{N_g}w_k=W$；上方导线仍为位于 $z=h$、半径为 $r_w$ 的圆柱导体。将式 (5)–(7) 中的细线距离参数 $(r_i,d_{ij})$ 替换为标准解析几何平均距离（GMD）所对应的对数平均量 $\overline{\ln R}_{ij}$ [20, 36]，即可将 $\mathbf L^{\mathrm{lon}}_{\mathrm{DG}}$ 和 $\mathbf C^{\mathrm{lon}}_{\mathrm{DG}}$ 分别转换为 $\mathbf L^{\mathrm{lon}}_x$ 和 $\mathbf C^{\mathrm{lon}}_x$：

$$
L^{\mathrm{lon}}_{x,ij} = \frac{\mu_0}{2\pi}\bigl(\ln D_{i0} + \ln D_{j0} - \overline{\ln R}_{ij} - \ln r_0\bigr),
\tag{10}
$$

$$
\mathbf{C}^{\mathrm{lon}}_x = \mu_0\varepsilon_0\varepsilon'_r\bigl(\mathbf{L}^{\mathrm{lon}}_x\bigr)^{-1},
\tag{11}
$$

**英文｜13**

with the corresponding dielectric-loss conductance

**中文｜13**

相应的介质损耗电导为：

$$
\mathbf{G}^{\mathrm{lon}}_x=\frac{\sigma_{d,\mathrm{eff}}}{\varepsilon_0\varepsilon'_r}\mathbf{C}^{\mathrm{lon}}_x=\mu_0\sigma_{d,\mathrm{eff}}\bigl(\mathbf{L}^{\mathrm{lon}}_x\bigr)^{-1}.
$$

**英文｜14**

These proportionality relations require a homogeneous surrounding dielectric; an inhomogeneous dielectric cross-section instead requires a separate electrostatic and conduction solution for $\mathbf{C}^{\mathrm{lon}}_x$ and $\mathbf{G}^{\mathrm{lon}}_x$. Here $\overline{\ln R}_{ij}$ evaluates to $\ln r_w$ (wire self), $\ln|y_i-y_j|$ (wire–wire), the closed-form line-to-strip average across $w_k$ (wire–strip), and the closed-form coplanar double integral across strip pair $(w_k,w_l)$ (reducing to $\ln w_k - \frac{3}{2}$ for $k=l$). Under the closed-cross-section current condition $\sum_j I_j(x)=0$ (which excludes external common-mode antenna radiation to infinity), the dummy-reference constants $\ln D_{i0}$ and $\ln r_0$ cancel identically in every loop voltage, guaranteeing invariance to $z_{\mathrm{dummy}}$. Moving from buried touching cylinders to coplanar flat strips accomplishes three goals simultaneously: it eliminates the buried-cylinder proximity bias when $h$ is comparable to $t_g$ or $w_k$, permits non-uniform local refinement around wires and fastener edges without geometric overlap ($w_k$ is decoupled from $t_g$), and keeps longitudinal ground currents $J_x$ strictly coplanar with transverse currents $J_y$ at $z=0$.

**中文｜14**

上述比例关系要求周围介质均匀；对于介质分布不均匀的横截面，则需要分别通过静电场和传导场求解，确定 $\mathbf C^{\mathrm{lon}}_x$ 和 $\mathbf G^{\mathrm{lon}}_x$。其中，$\overline{\ln R}_{ij}$ 对导线自作用项取为 $\ln r_w$，对导线之间的作用项取为 $\ln|y_i-y_j|$，对导线与条带之间的作用项取为条带宽度 $w_k$ 上线到条带平均值的闭式表达式，对条带之间的作用项取为条带对 $(w_k,w_l)$ 上共面二重积分的闭式表达式；当 $k=l$ 时，后者简化为 $\ln w_k-\frac32$。在横截面电流闭合条件 $\sum_j I_j(x)=0$ 下，即不考虑向无穷远辐射的外部共模天线模式，虚拟参考导体对应的常数项 $\ln D_{i0}$ 和 $\ln r_0$ 在每个回路电压中均严格抵消，从而保证结果不随 $z_{\mathrm{dummy}}$ 改变。由埋置的相接圆柱改为共面扁平条带，可同时实现三个目标：当 $h$ 与 $t_g$ 或 $w_k$ 相当时，消除埋置圆柱引入的邻近效应偏差；允许在导线及紧固件边缘附近进行非均匀局部加密而不产生几何重叠，因为 $w_k$ 不再受 $t_g$ 限制；并使纵向接地电流 $J_x$ 与横向电流 $J_y$ 严格共面于 $z=0$。

#### 2) Two-Sided Orthotropic Sheet Impedance / 双面正交各向异性薄片阻抗

**英文｜15**

Because a thin planar laminate diffuses eddy currents symmetrically from its top and bottom faces rather than radially into circular cylinders, $z^{\mathrm{lon}}_{\mathrm{cyl}}$ in (8) is replaced by the classical two-sided 1D thin-sheet surface impedance ($\Omega/\square$) [9, 37]:

**中文｜15**

由于薄层平面层合板中的涡流从上下两个表面对称地向内部扩散，而非像圆柱导体那样沿径向扩散，因此采用经典的双面一维薄片表面阻抗 $(\Omega/\square)$ [9, 37]，替代式 (8) 中的 $z^{\mathrm{lon}}_{\mathrm{cyl}}$：

$$
Z_{s,\alpha}(\omega) = \frac{\gamma_\alpha}{2\sigma_\alpha}\coth\!\left(\frac{\gamma_\alpha t_g}{2}\right)
    = \frac{\gamma_\alpha}{2\sigma_\alpha}\cdot\frac{1+e^{-\gamma_\alpha t_g}}{1-e^{-\gamma_\alpha t_g}},
\tag{12}
$$

**英文｜16**

where $\gamma_\alpha=\sqrt{j\omega\mu_0\sigma_\alpha}$ ($\Re(\gamma_\alpha)>0$, $\alpha\in\{x,y\}$). Within longitudinal span $m$, (3)–(4) therefore transform into

**中文｜16**

其中，$\gamma_\alpha=\sqrt{j\omega\mu_0\sigma_\alpha}$，满足 $\Re(\gamma_\alpha)>0$，且 $\alpha\in\{x,y\}$。因此，在第 $m$ 个纵向区段内，式 (3)–(4) 转换为：

$$
\mathbf{Z}^{\mathrm{lon},(m)}_x = j\omega\mathbf{L}^{\mathrm{lon},(m)}_x + Z_{s,x}^{(m)}\operatorname{diag}\!\bigl(\mathbf{0}_{N_w}, w_1^{-1},\dots,w_{N_g}^{-1}\bigr),
\tag{13}
$$

$$
\mathbf{Y}^{\mathrm{lon},(m)}_x = \mathbf{G}^{\mathrm{lon},(m)}_x+j\omega\mathbf{C}^{\mathrm{lon},(m)}_x,
\tag{14}
$$

**英文｜17**

where $\mathbf{0}_{N_w}$ matches PEC wires in the reference solver (and directly accepts finite wire skin impedance when present). Panel overhang spans outside $[x_{wL},x_{wR}]$ retain only the $N_g$ ground strips, while seam spans over $[x_{sL}^{(q)},x_{sR}^{(q)}]$ retain the $N_w$ overhead wires together with the bridged fastener strip subset $\mathcal{B}^{(q)}$. Equation (12) eliminates circular-slice distortion across the skin-depth transition ($\delta_\alpha\sim t_g$), matches the thin-sheet SIBC employed by full-wave MoM solvers, and natively supports orthotropic CFRP laminates with distinct principal conductivities $(\sigma_x,\sigma_y)$.

**中文｜17**

其中，$\mathbf 0_{N_w}$ 与参考求解器中采用的理想电导体（PEC）导线保持一致；需要考虑有限导线趋肤阻抗时，也可直接将其加入相应位置。对于位于 $[x_{wL},x_{wR}]$ 之外的平板外伸区段，仅保留 $N_g$ 个接地条带；对于接缝区间 $[x_{sL}^{(q)},x_{sR}^{(q)}]$，则保留 $N_w$ 根上方导线以及由紧固件桥接的条带子集 $\mathcal B^{(q)}$。式 (12) 消除了趋肤深度过渡区 $(\delta_\alpha\sim t_g)$ 内由圆形切片近似引入的失真，与全波矩量法（MoM）求解器采用的薄片表面阻抗边界条件（SIBC）一致，并可直接支持具有不同主轴电导率 $(\sigma_x,\sigma_y)$ 的正交各向异性 CFRP 层合板。

#### 3) Segmented Nodal Span Admittance / 分段区段节点导纳

**英文｜18**

To attach transverse coupling branches at interior axial stations $x_m$ ($m=1,\dots,M$) along the plate, $[0,L_{\mathrm{tot}}]$ is partitioned into $M-1$ piecewise-uniform spans $[x_m,x_{m+1}]$ of length $\ell_m = x_{m+1}-x_m$, placing mandatory nodes at the plate ends, wire ends ($x_{wL},x_{wR}$), and every seam edge ($x_{sL}^{(q)},x_{sR}^{(q)}$), plus cosine-clustered interior stations near each seam. On span $m$, modal decomposition $\mathbf{Z}^{\mathrm{lon},(m)}_x\mathbf{Y}^{\mathrm{lon},(m)}_x = \mathbf{S}\operatorname{diag}(\gamma_i^2)\mathbf{S}^{-1}$ ($\Re(\gamma_i)\ge 0$) converts the telegrapher equations (1)–(2) into an exact two-port nodal admittance block $\mathbf{Y}_{x,\mathrm{span}}^{(m)} = \begin{bmatrix}\mathbf{A}_m & \mathbf{B}_m \\ \mathbf{B}_m & \mathbf{A}_m\end{bmatrix}$:

**中文｜18**

为在平板内部的轴向位置 $x_m$（$m=1,\dots,M$）接入横向耦合支路，将区间 $[0,L_{\mathrm{tot}}]$ 划分为 $M-1$ 个分段均匀区段 $[x_m,x_{m+1}]$，各区段长度为 $\ell_m=x_{m+1}-x_m$。平板两端、导线两端 $(x_{wL},x_{wR})$ 以及每个接缝边缘 $(x_{sL}^{(q)},x_{sR}^{(q)})$ 均必须设置节点，并在各接缝附近增加按余弦分布聚集的内部轴向节点。在第 $m$ 个区段内，通过模态分解 $\mathbf Z^{\mathrm{lon},(m)}_x\mathbf Y^{\mathrm{lon},(m)}_x=\mathbf S\operatorname{diag}(\gamma_i^2)\mathbf S^{-1}$，其中 $\Re(\gamma_i)\ge0$，可将电报方程 (1)–(2) 转换为精确的两端口节点导纳块 $\mathbf Y_{x,\mathrm{span}}^{(m)}=\begin{bmatrix}\mathbf A_m&\mathbf B_m\\\mathbf B_m&\mathbf A_m\end{bmatrix}$：

$$
\mathbf{A}_m = \bigl(\mathbf{Z}^{\mathrm{lon},(m)}_x\bigr)^{-1}\mathbf{S}\mathbf{D}_A\mathbf{S}^{-1},
\tag{15}
$$

$$
\mathbf{B}_m = -\bigl(\mathbf{Z}^{\mathrm{lon},(m)}_x\bigr)^{-1}\mathbf{S}\mathbf{D}_B\mathbf{S}^{-1},
\tag{16}
$$

**英文｜19**

where $\mathbf{D}_A = \operatorname{diag}\!\bigl(\gamma_i\frac{1+e_i^2}{1-e_i^2}\bigr)$, $\mathbf{D}_B = \operatorname{diag}\!\bigl(\frac{2\gamma_i e_i}{1-e_i^2}\bigr)$, and $e_i = e^{-\gamma_i\ell_m}$. Writing the hyperbolic factors solely in terms of bounded exponentials $|e_i|\le 1$ is a standard numerical stabilization that prevents floating-point overflow in $\cosh(\gamma_i\ell_m)$ on lossy composite bays. Stamping $\mathbf{Y}_{x,\mathrm{span}}^{(m)}$ across all $M-1$ spans assembles the global longitudinal nodal admittance matrix $\mathbf{Y}_{x,n}(\omega)\in\mathbb{C}^{N_{\mathrm{tot}}\times N_{\mathrm{tot}}}$.

**中文｜19**

其中，$\mathbf D_A=\operatorname{diag}\!\left(\gamma_i\frac{1+e_i^2}{1-e_i^2}\right)$，$\mathbf D_B=\operatorname{diag}\!\left(\frac{2\gamma_i e_i}{1-e_i^2}\right)$，且 $e_i=e^{-\gamma_i\ell_m}$。仅采用有界指数项 $|e_i|\le1$ 表示双曲函数因子，是一种标准的数值稳定化方法，可避免有损复合材料区段内计算 $\cosh(\gamma_i\ell_m)$ 时出现浮点溢出。将全部 $M-1$ 个区段的 $\mathbf Y_{x,\mathrm{span}}^{(m)}$ 按节点关系组装，即可得到全局纵向节点导纳矩阵 $\mathbf Y_{x,n}(\omega)\in\mathbb C^{N_{\mathrm{tot}}\times N_{\mathrm{tot}}}$。

### C. Electromagnetic Basis and Transverse Coupling / 电磁学基础与横向耦合

**英文｜20**

To model 2D lateral return-current detouring around open seam gaps without assembling a full 3D volumetric or surface PEEC mesh, we examine the mixed-potential electric field integral equation (MPIE/EFIE) on the planar reference sheet $z=0$:

**中文｜20**

为在不建立完整三维体网格或表面 PEEC 网格的情况下，描述回流电流绕过开放接缝的二维横向绕行，首先考察位于 $z=0$ 的平面参考薄片上的混合势电场积分方程（MPIE/EFIE）：

$$
\mathbf{E}_t(\mathbf{r}) = -j\omega\mathbf{A}_t(\mathbf{r}) - \nabla_s\Phi(\mathbf{r}) = \overline{\overline{\mathbf{Z}}}_s(\omega)\cdot\mathbf{J}_s(\mathbf{r}),
\tag{17}
$$

**英文｜21**

where the 2D sheet current is decomposed along orthogonal Cartesian axes as $\mathbf{J}_s(x,y) = J_x(x,y)\hat{\mathbf{x}} + J_y(x,y)\hat{\mathbf{y}}$ and the orthotropic surface impedance tensor is diagonal, $\overline{\overline{\mathbf{Z}}}_s = \operatorname{diag}(Z_{s,x},Z_{s,y})$, under principal-axis alignment ($\sigma_{xy}=0$).

**中文｜21**

其中，二维面电流沿正交笛卡尔坐标轴分解为 $\mathbf J_s(x,y)=J_x(x,y)\hat{\mathbf x}+J_y(x,y)\hat{\mathbf y}$。当材料主轴与坐标轴对齐时，即 $\sigma_{xy}=0$，正交各向异性表面阻抗张量为对角形式：$\overline{\overline{\mathbf Z}}_s=\operatorname{diag}(Z_{s,x},Z_{s,y})$。

**英文｜22**

Discretizing $J_x$ (along with the $x$-directed overhead wires) and $J_y$ onto directional pulse domains $S_{x,i}$ and $S_{y,j}$ yields the block-partitioned partial inductance matrix of the coupled longitudinal–transverse system:

**中文｜22**

将 $J_x$（连同沿 $x$ 方向的上方导线）和 $J_y$ 分别离散到具有相应方向的脉冲基函数区域 $S_{x,i}$ 和 $S_{y,j}$ 上，可得到纵向—横向耦合系统的分块部分电感矩阵：

$$
\mathbf{L}_{\mathrm{full}} =
    \begin{bmatrix}
        \mathbf{L}_{xx} & \mathbf{L}_{xy} \\
        \mathbf{L}_{yx} & \mathbf{L}_{yy}
    \end{bmatrix}.
\tag{18}
$$

**英文｜23**

In the magneto-quasi-static (MQS) limit in the non-magnetic surrounding medium where $\mathbf{A}(\mathbf{r}) = \frac{\mu_0}{4\pi}\iint \mathbf{J}_s(\mathbf{r}')/|\mathbf{r}-\mathbf{r}'|\,\mathrm{d}S'$ is strictly parallel to its source current, every off-diagonal cross-inductance entry vanishes identically by vector orthogonality:

**中文｜23**

在非磁性周围介质的磁准静态（MQS）极限下，磁矢势 $\mathbf A(\mathbf r)=\frac{\mu_0}{4\pi}\iint\mathbf J_s(\mathbf r')/|\mathbf r-\mathbf r'|\,\mathrm dS'$ 与其源电流严格平行，因此根据矢量正交性，所有非对角交叉电感项均恒等于零：

$$
L_{xy,ij} = \frac{\mu_0}{4\pi}\iint_{S_{x,i}}\!\iint_{S_{y,j}} \frac{\hat{\mathbf{x}}\cdot\hat{\mathbf{y}}}{|\mathbf{r}-\mathbf{r}'|}\,\mathrm{d}S'\,\mathrm{d}S \equiv 0,
\tag{19}
$$

**英文｜24**

yielding $\mathbf{L}_{xy} = \mathbf{L}_{yx}^T = \mathbf{0}$.
By the same dot-product identity, $J_y$ is magnetically uncoupled from the $x$-directed overhead wires and the $z$-directed vertical termination pins; the only remaining $y$-directed conductors are the short $1.1$-mm horizontal termination arms at the wire ends, which lie $h\ge 4$ mm above the plate and $\ge 50$ mm axially from any seam so their mutual inductance to seam $J_y$ is negligible.

**中文｜24**

由此得到 $\mathbf L_{xy}=\mathbf L_{yx}^T=\mathbf0$。根据同一矢量点积恒等关系，$J_y$ 与沿 $x$ 方向的上方导线以及沿 $z$ 方向的竖直端接引脚之间不存在磁耦合。其余沿 $y$ 方向的导体仅包括导线两端长度为 1.1 mm 的短水平端接臂；这些端接臂位于平板上方 $h\ge4\ \mathrm{mm}$ 处，并且与任一接缝的轴向距离均不小于 50 mm，因此可忽略它们与接缝处 $J_y$ 之间的互感。

**英文｜25**

Two electromagnetic distinctions are essential to state explicitly so that the role of (19) is not overstated. First, *magnetic orthogonality ($\mathbf{L}_{xy}=\mathbf{0}$) does not imply complete electromagnetic decoupling between $x$ and $y$*. Even though the vector-potential (inductive) blocks separate cleanly, $J_x$ and $J_y$ remain tightly coupled electrically through the surface charge continuity equation

**中文｜25**

必须明确说明两个电磁学层面的区别，以避免夸大式 (19) 的作用。首先，**磁正交性 $(\mathbf L_{xy}=\mathbf0)$ 并不意味着 $x$ 与 $y$ 方向之间完全电磁解耦**。尽管磁矢势对应的电感矩阵块可以清晰分离，$J_x$ 和 $J_y$ 仍通过以下表面电荷连续性方程保持紧密的电耦合：

$$
\frac{\partial J_x}{\partial x} + \frac{\partial J_y}{\partial y} + j_{d,n} + j\omega\rho_s = 0,
\tag{20}
$$

**英文｜26**

where $j_{d,n}$ is the outward normal dissipative current density into the surrounding dielectric. The coupling also acts through the common scalar nodal potential $\mathbf{V}$ (evaluating $\Phi$ at every shared mesh node $(x_m,y_k)$), and nodal KCL ($\Delta I_{x,m,k}+\Delta I_{y,m,k}+I_{d,m,k}+j\omega Q_{m,k}=0$). Here $I_{d,m,k}$ is the nodal dielectric-loss current represented by $\mathbf{G}^{\mathrm{lon}}_x$ in the longitudinal span operator. It is precisely this KCL and scalar-potential coupling that forces blocked longitudinal currents arriving at an open seam edge to turn laterally into the transverse network and return to the longitudinal strips once past the fastener.

**中文｜26**

其中，$j_{d,n}$ 为沿外法向流入周围介质的耗散电流密度。耦合还通过共用的标量节点电势 $\mathbf V$（即在每个共享网格节点 $(x_m,y_k)$ 处取标量电势 $\Phi$ 的值）以及节点 KCL 方程 $\Delta I_{x,m,k}+\Delta I_{y,m,k}+I_{d,m,k}+j\omega Q_{m,k}=0$ 实现。其中，$I_{d,m,k}$ 为节点介质损耗电流，由纵向区段算子中的 $\mathbf G^{\mathrm{lon}}_x$ 表示。正是这种 KCL 与标量电势耦合，使到达开放接缝边缘并受到阻挡的纵向电流被迫转向横向网络，并在通过紧固件后重新回到纵向条带。

**英文｜27**

Second, *replacing the full nonlocal 3D longitudinal inductance block $\mathbf{L}_{xx}$ and 3D potential-coefficient matrix $\mathbf{P}_{\mathrm{3D}}$ by the local cross-sectional MTL matrices $(\mathbf{L}^{\mathrm{lon}}_x,\mathbf{C}^{\mathrm{lon}}_x)$ is an additional quasi-TEM order-reduction approximation*, not a rigorous algebraic consequence of $\mathbf{L}_{xy}=\mathbf{0}$. Physically, longitudinal propagation along the harness is governed by tightly localized cross-sectional quasi-TEM fields and their p.u.l. inductance, capacitance, and dielectric-loss conductance ($h\ll L_{\mathrm{tot}}$), whereas transverse current detouring concentrates in narrow, antiparallel sheets flanking the seam gap where inter-branch magnetic coupling across both $x$ and $y$ directly sets the detour loop reactance. Retaining local analytical MTL spans along $\hat{\mathbf{x}}$ while preserving the full nonlocal 2D partial inductance matrix $\mathbf{L}_y \equiv \mathbf{L}_{yy}$ along $\hat{\mathbf{y}}$ therefore matches the dominant physics of each direction. This reduction invokes three explicit validity bounds:
(i) *negligible cross-gap shunt current*: dielectric leakage and displacement currents directly across an unbridged gap must both be small relative to currents through the fasteners and lateral-detour network. For the air-filled benchmarks, neglecting inter-station electrostatic coupling ($\mathbf{P}_{m,m'}\approx\mathbf{0}$ for $m\neq m'$) is justified as follows: across a $2$-mm air gap between $1.5$-mm panels, the seam capacitance is $C_{\mathrm{gap}}\lesssim 0.3$ pF, yielding $(\omega C_{\mathrm{gap}})^{-1}>1.7$ k$\Omega$ at $300$ MHz, nearly two orders of magnitude above the fastener detour reactance ($\omega L_{\mathrm{detour}}\approx 1\text{–}60\,\Omega$);
(ii) *non-retarded quasi-TEM regime*: for the lossy surrounding medium, define $k_d=\sqrt{\omega^2\mu_0\varepsilon_0\varepsilon'_r-j\omega\mu_0\sigma_{d,\mathrm{eff}}}$ with $\Re(k_d)\ge0$ and $\Im(k_d)\le0$, and $\lambda_d=2\pi/\Re(k_d)$. The non-retarded transverse kernel requires $|k_d|R_\perp\ll1$ over the dominant transverse interaction distances $R_\perp$, while the local quasi-TEM cross-section requires $|k_d|h\ll1$. The air-filled benchmark range additionally uses $L_{\mathrm{tot}}\lesssim\lambda_d/4\text{–}\lambda_d/3$ to limit open-slot radiation and longitudinal nonlocal effects; and
(iii) *principal-axis orthotropy*: diagonal $\overline{\overline{\mathbf{Z}}}_s$ requires laminate conductivity axes aligned with $(x,y)$ ($\sigma_{xy}=0$).

**中文｜27**

其次，**用局部横截面 MTL 矩阵 $(\mathbf L^{\mathrm{lon}}_x,\mathbf C^{\mathrm{lon}}_x)$ 替代完整的非局部三维纵向电感块 $\mathbf L_{xx}$ 和三维电势系数矩阵 $\mathbf P_{\mathrm{3D}}$，是一项额外的准 TEM 降阶近似**，并非由 $\mathbf L_{xy}=\mathbf0$ 严格推导出的代数结论。从物理上看，沿线束的纵向传播主要由高度局域化的横截面准 TEM 场及其单位长度电感、电容和介质损耗电导决定 $(h\ll L_{\mathrm{tot}})$；横向绕行电流则集中在接缝两侧方向相反的狭窄面电流带中，支路之间跨越 $x$、$y$ 两个方向的磁耦合直接决定绕行回路的电抗。因此，在 $\hat{\mathbf x}$ 方向保留局部解析 MTL 区段，同时在 $\hat{\mathbf y}$ 方向保留完整的非局部二维部分电感矩阵 $\mathbf L_y\equiv\mathbf L_{yy}$，与各方向的主导物理机制相符。这一降阶采用三个明确的适用条件：

（i）**跨缝并联电流可忽略**：直接通过未桥接缝隙的介质漏电流和位移电流，都必须远小于通过紧固件及横向绕行网络的电流。对于空气填充基准，可通过以下估算说明忽略不同轴向位置之间静电耦合的依据，即当 $m\ne m'$ 时取 $\mathbf P_{m,m'}\approx\mathbf0$：对于厚度为 1.5 mm 的两块板之间宽度为 2 mm 的空气缝隙，接缝电容为 $C_{\mathrm{gap}}\lesssim0.3\ \mathrm{pF}$，在 300 MHz 时对应 $(\omega C_{\mathrm{gap}})^{-1}>1.7\ \mathrm{k}\Omega$，比紧固件绕行电抗 $(\omega L_{\mathrm{detour}}\approx1\text{–}60\ \Omega)$ 高近两个数量级。

（ii）**无迟滞的准 TEM 工作区间**：对于有损周围介质，定义 $k_d=\sqrt{\omega^2\mu_0\varepsilon_0\varepsilon'_r-j\omega\mu_0\sigma_{d,\mathrm{eff}}}$，取 $\Re(k_d)\ge0$、$\Im(k_d)\le0$，并定义 $\lambda_d=2\pi/\Re(k_d)$。无迟滞横向核要求在主导横向相互作用距离 $R_\perp$ 上满足 $|k_d|R_\perp\ll1$；局部准 TEM 横截面要求 $|k_d|h\ll1$。空气填充基准的适用范围还采用 $L_{\mathrm{tot}}\lesssim\lambda_d/4\text{–}\lambda_d/3$，以限制开放缝隙辐射和纵向非局部效应。

（iii）**主轴对齐的正交各向异性**：采用对角形式的 $\overline{\overline{\mathbf Z}}_s$，要求层合板的电导率主轴与 $(x,y)$ 方向对齐，即 $\sigma_{xy}=0$。

**英文｜28**

We now construct the transverse nodal admittance matrix $\mathbf{Y}_{y,n}(\omega)$ from a single branch upward, corresponding directly to the green and purple seam subnetwork in Fig. 2. At axial station $x_m$, the tributary axial width assigned to transverse sheet flow is clipped against open seam edges ($\mathcal{S}_L=\{m: x_m=x_{sL}^{(q)}\}$, $\mathcal{S}_R=\{m: x_m=x_{sR}^{(q)}\}$) so that no transverse branch bridges an air gap:

**中文｜28**

下面从单条支路出发，逐步建立横向节点导纳矩阵 $\mathbf Y_{y,n}(\omega)$，其直接对应图 2 中绿色和紫色表示的接缝子网络。在轴向位置 $x_m$，为横向面电流分配的轴向控制宽度在开放接缝边缘处截断，其中 $\mathcal S_L=\{m:x_m=x_{sL}^{(q)}\}$、$\mathcal S_R=\{m:x_m=x_{sR}^{(q)}\}$，以确保不存在跨越空气缝隙的横向支路：

$$
\Delta x_m = \frac{1}{2}\Bigl(\ell_{m-1}\mathbf{1}_{m\notin\mathcal{S}_R} + \ell_m\mathbf{1}_{m\notin\mathcal{S}_L}\Bigr),
\tag{21}
$$

**英文｜29**

satisfying $\sum_{m=1}^{M}\Delta x_m = L_{\mathrm{tot}} - \sum_q g^{(q)}$ (with $\ell_0=\ell_M=0$). Each transverse branch $p=(m,k)$ connects adjacent ground-strip nodes $(x_m,y_k)$ and $(x_m,y_{k+1})$ across center-to-center spacing $s_k=y_{k+1}-y_k$ over rectangular patch $S_p$ of area $\Delta x_m\times s_k$, giving $N_y = M(N_g-1)$ branches in total. Defining the branch-to-node incidence matrix $\mathbf{A}_y\in\{-1,0,+1\}^{N_y\times N_{\mathrm{tot}}}$ (with $-1$ at node $(m,k)$ and $+1$ at node $(m,k+1)$ in row $p$), the branch voltage drop is

**中文｜29**

该宽度满足 $\sum_{m=1}^{M}\Delta x_m=L_{\mathrm{tot}}-\sum_qg^{(q)}$，其中 $\ell_0=\ell_M=0$。每条横向支路 $p=(m,k)$ 连接相邻接地条带节点 $(x_m,y_k)$ 和 $(x_m,y_{k+1})$，两节点的中心距离为 $s_k=y_{k+1}-y_k$，对应面积为 $\Delta x_m\times s_k$ 的矩形面片 $S_p$。因此，支路总数为 $N_y=M(N_g-1)$。定义支路—节点关联矩阵 $\mathbf A_y\in\{-1,0,+1\}^{N_y\times N_{\mathrm{tot}}}$，其第 $p$ 行在节点 $(m,k)$ 对应位置取 $-1$，在节点 $(m,k+1)$ 对应位置取 $+1$，则支路电压降为：

$$
\Delta V_{y,p} = V_{m,k+1} - V_{m,k} = (\mathbf{A}_y\mathbf{V})_p.
\tag{22}
$$

**英文｜30**

Integrating (17) along branch $p$ relates $\Delta V_{y,p}$ to its lumped orthotropic internal impedance $Z_{y,\mathrm{int},p}(\omega) = Z_{s,y}^{(m)}(\omega)\,s_k/\Delta x_m$ and the inductive voltage drops induced by all $N_y$ transverse branch currents:

**中文｜30**

沿支路 $p$ 对式 (17) 积分，可将 $\Delta V_{y,p}$ 表示为该支路集总正交各向异性内阻抗 $Z_{y,\mathrm{int},p}(\omega)=Z_{s,y}^{(m)}(\omega)s_k/\Delta x_m$ 产生的压降，以及全部 $N_y$ 条横向支路电流感应产生的电感压降之和：

$$
\Delta V_{y,p} = Z_{y,\mathrm{int},p}(\omega)\,I_{y,p} + j\omega\sum_{q=1}^{N_y} L_{y,pq}\,I_{y,q},
\tag{23}
$$

**英文｜31**

where the 2D rectangular partial inductance matrix $\mathbf{L}_y\in\mathbb{R}^{N_y\times N_y}$ [27, 31] is given by

**中文｜31**

其中，二维矩形部分电感矩阵 $\mathbf L_y\in\mathbb R^{N_y\times N_y}$ [27, 31] 的元素为：

$$
L_{y,pq} = \frac{\mu_0}{4\pi}\,s_p s_q\,\overline{\left(\frac{1}{R}\right)}_{S_p\times S_q}.
\tag{24}
$$

**英文｜32**

Matrix $\mathbf{L}_y$ is strictly real, symmetric, positive-definite, and independent of frequency, panel conductivity, and fastener state; it is precomputed once via the Gaussian integral transform $R^{-1}=\frac{2}{\sqrt{\pi}}\int_0^\infty e^{-\tau^2[(x-x')^2+(y-y')^2]}\,\mathrm{d}\tau$ with exact analytical integration of the self-term singularity. Stacking (22)–(23) over all $N_y$ branches yields the compact matrix constitutive law

**中文｜32**

矩阵 $\mathbf L_y$ 为严格的实对称正定矩阵，并且与频率、板材电导率及紧固件状态无关。通过高斯积分变换 $R^{-1}=\frac2{\sqrt\pi}\int_0^\infty e^{-\tau^2[(x-x')^2+(y-y')^2]}\,\mathrm d\tau$，并对自作用项的奇异性进行精确解析积分，只需预计算一次该矩阵。将全部 $N_y$ 条支路的式 (22)–(23) 汇总，可得到紧凑的矩阵本构关系：

$$
\mathbf{A}_y\mathbf{V} = \mathbf{Z}_y(\omega)\mathbf{I}_y,
\tag{25}
$$

$$
\mathbf{Z}_y(\omega) = \mathbf{Z}_{y,\mathrm{int}}(\omega) + j\omega\mathbf{L}_y,
\tag{26}
$$

**英文｜33**

where $\mathbf{Z}_{y,\mathrm{int}} = \operatorname{diag}(Z_{y,\mathrm{int},1},\dots,Z_{y,\mathrm{int},N_y})$. Inverting (25) for $\mathbf{I}_y = \mathbf{Z}_y(\omega)^{-1}\mathbf{A}_y\mathbf{V}$ and projecting the branch currents into nodal KCL via $\mathbf{I}_{y,n} = \mathbf{A}_y^T\mathbf{I}_y$ produces the transverse nodal admittance matrix:

**中文｜33**

其中，$\mathbf Z_{y,\mathrm{int}}=\operatorname{diag}(Z_{y,\mathrm{int},1},\dots,Z_{y,\mathrm{int},N_y})$。由式 (25) 求得 $\mathbf I_y=\mathbf Z_y(\omega)^{-1}\mathbf A_y\mathbf V$，再通过 $\mathbf I_{y,n}=\mathbf A_y^T\mathbf I_y$ 将支路电流映射到节点 KCL 方程，即可得到横向节点导纳矩阵：

$$
\mathbf{Y}_{y,n}(\omega) = \mathbf{A}_y^T\mathbf{Z}_y(\omega)^{-1}\mathbf{A}_y.
\tag{27}
$$

**英文｜34**

Equations (26)–(27) naturally define a four-level physical hierarchy that directly structures the ablation study in Section IV:
(a) *Seg-DG* sets $\mathbf{Y}_{y,n}=\mathbf{0}$, allowing no interior lateral detour;
(b) *internal-impedance coupling* sets $\mathbf{Z}_y=\mathbf{Z}_{y,\mathrm{int}}$, restoring low-frequency KCL redistribution without lateral magnetic energy storage;
(c) *self-inductance coupling* sets $\mathbf{Z}_y=\mathbf{Z}_{y,\mathrm{int}}+j\omega\operatorname{diag}(\mathbf{L}_y)$, capturing local branch self-reactance while omitting inter-branch flux coupling (notably antiparallel cancellation across opposite seam banks); and
(d) *full TC-DG-MTL* retains $\mathbf{Z}_y=\mathbf{Z}_{y,\mathrm{int}}+j\omega\mathbf{L}_y$, capturing both parallel flux reinforcement and opposite-bank mutual cancellation across all $N_y$ transverse branches.

**中文｜34**

式 (26)–(27) 自然形成四个物理层级，并直接构成第四节消融研究的框架：

（a）**Seg-DG**：令 $\mathbf Y_{y,n}=\mathbf0$，不允许内部横向绕行。

（b）**内阻抗耦合**：令 $\mathbf Z_y=\mathbf Z_{y,\mathrm{int}}$，恢复低频下满足 KCL 的电流重新分配，但不包含横向磁场储能。

（c）**自感耦合**：令 $\mathbf Z_y=\mathbf Z_{y,\mathrm{int}}+j\omega\operatorname{diag}(\mathbf L_y)$，描述局部支路的自电抗，但忽略支路间磁通耦合，尤其忽略接缝两岸反向电流引起的磁通抵消。

（d）**完整 TC-DG-MTL**：保留 $\mathbf Z_y=\mathbf Z_{y,\mathrm{int}}+j\omega\mathbf L_y$，同时描述全部 $N_y$ 条横向支路之间的同向磁通增强，以及接缝两岸反向电流引起的互感抵消。

### D. Global TC-DG-MTL Formulation / 全局 TC-DG-MTL 模型

**英文｜35**

Across seam $q$ of gap $g^{(q)}$, each discrete metallic fastener $f$ spanning bridge strip subset $\mathcal{B}_f$ ($w_f=\sum_{k\in\mathcal{B}_f}w_k$) with complex contact impedance $Z_{c,f}(\omega)=R_{c,f}+j\omega L_{c,f}$ is incorporated directly into the seam span impedance (13) by adding the p.u.l. diagonal increment $\Delta Z^{\mathrm{lon}}_{c,k}(\omega)=(Z_{c,f}/g^{(q)})(w_f/w_k)$ onto every strip $k\in\mathcal{B}_f$. Provided the nodal potential is approximately uniform across the electrically narrow fastener width ($w_f\ll\lambda$), the parallel admittance of the bridged strips yields $\sum_{k\in\mathcal{B}_f}(g^{(q)}\Delta Z^{\mathrm{lon}}_{c,k})^{-1}=Z_{c,f}^{-1}$, recovering $Z_{c,f}(\omega)$ identically (and for controlled sheet-conductivity benchmarks, setting bridge conductivity $\sigma_B=g/(R_c w_f t_g)$ matches full-wave SIBC patches directly). At both wire ends ($x_{wL},x_{wR}$), each differential pair terminates through load resistances $R_L$ and short horizontal arms of inductance $L_{\mathrm{arm}}=\frac{\mu_0(s/2)}{2\pi}[\ln(s/r_a)-1]$ onto a center-tap node $N$ bonded to the underlying ground strips through a vertical pin ($r_a=0.055$ mm) of inductance $L_{\mathrm{gnd}}=\frac{\mu_0 h}{2\pi}[\ln(2h/r_a)-1]$, forming the termination admittance stamp $\mathbf{Y}_{\mathrm{term}}(\omega)$ shown in Fig. 2.

**中文｜35**

对于缝隙宽度为 $g^{(q)}$ 的第 $q$ 个接缝，每个离散金属紧固件 $f$ 跨接条带子集 $\mathcal B_f$，其总宽度为 $w_f=\sum_{k\in\mathcal B_f}w_k$，复接触阻抗为 $Z_{c,f}(\omega)=R_{c,f}+j\omega L_{c,f}$。通过在每个条带 $k\in\mathcal B_f$ 的单位长度阻抗对角项上增加 $\Delta Z^{\mathrm{lon}}_{c,k}(\omega)=(Z_{c,f}/g^{(q)})(w_f/w_k)$，即可将紧固件直接纳入式 (13) 的接缝区段阻抗。在紧固件电尺寸较小 $(w_f\ll\lambda)$、其宽度范围内节点电势近似均匀的条件下，桥接条带的并联导纳满足 $\sum_{k\in\mathcal B_f}(g^{(q)}\Delta Z^{\mathrm{lon}}_{c,k})^{-1}=Z_{c,f}^{-1}$，从而严格还原 $Z_{c,f}(\omega)$。对于受控薄片电导率基准，通过设置桥接区域电导率 $\sigma_B=g/(R_cw_ft_g)$，可直接与全波模型中的 SIBC 面片保持一致。在导线两端 $(x_{wL},x_{wR})$，每个差分线对均通过负载电阻 $R_L$ 和电感为 $L_{\mathrm{arm}}=\frac{\mu_0(s/2)}{2\pi}[\ln(s/r_a)-1]$ 的短水平端接臂连接至中心抽头节点 $N$；该节点再通过半径 $r_a=0.055\ \mathrm{mm}$、电感为 $L_{\mathrm{gnd}}=\frac{\mu_0h}{2\pi}[\ln(2h/r_a)-1]$ 的竖直引脚与下方接地条带连接，形成图 2 所示的端接导纳组装项 $\mathbf Y_{\mathrm{term}}(\omega)$。

**英文｜36**

Assembling all three nodal operators enforces KCL simultaneously at every wire, ground-strip, and termination node:

**中文｜36**

将上述三个节点算子组装后，可在每个导线节点、接地条带节点和端接节点同时施加 KCL：

$$
\mathbf{Y}_{\mathrm{TC\text{-}DG}}(\omega)\mathbf{V}(\omega) = \mathbf{I}_{\mathrm{src}}(\omega),
\tag{28}
$$

$$
\mathbf{Y}_{\mathrm{TC\text{-}DG}}(\omega) = \mathbf{Y}_{x,n}(\omega) + \mathbf{Y}_{y,n}(\omega) + \mathbf{Y}_{\mathrm{term}}(\omega),
\tag{29}
$$

**英文｜37**

solved via diagonal equilibration and direct LU factorization. Once the nodal potential vector $\mathbf{V}(\omega)$ is obtained, both orthogonal current fields follow immediately: longitudinal span currents $\mathbf{I}_x^{(m)}=\mathbf{Y}_{x,\mathrm{span}}^{(m)}\mathbf{V}^{(m)}$ give $J_{x,k}=I_{x,k}/w_k$, and transverse branch currents $\mathbf{I}_y=\mathbf{Z}_y(\omega)^{-1}\mathbf{A}_y\mathbf{V}$ give $J_{y,p}=I_{y,p}/\Delta x_m$, reconstructing the complete 2D sheet return-current distribution $\mathbf{J}_s(x,y)$ without post-hoc interpolation.

**中文｜37**

该系统通过对角均衡和直接 LU 分解求解。得到节点电势向量 $\mathbf V(\omega)$ 后，即可直接求得两个正交方向的电流场：由纵向区段电流 $\mathbf I_x^{(m)}=\mathbf Y_{x,\mathrm{span}}^{(m)}\mathbf V^{(m)}$，得到 $J_{x,k}=I_{x,k}/w_k$；由横向支路电流 $\mathbf I_y=\mathbf Z_y(\omega)^{-1}\mathbf A_y\mathbf V$，得到 $J_{y,p}=I_{y,p}/\Delta x_m$。由此，无需事后插值即可重建完整的二维面回流电流分布 $\mathbf J_s(x,y)$。

**英文｜38**

Under near-end aggressor common-mode ($\mathbf{e}_{\mathrm{CM}}=[0.5,0.5]^T$) or differential-mode ($\mathbf{e}_{\mathrm{DM}}=[-0.5,0.5]^T$) excitation, port-pair voltages $v_{p,c}=\frac{1}{2}(v_{p,1}+v_{p,2})$ and $v_{p,d}=v_{p,2}-v_{p,1}$ yield loaded port-voltage crosstalk transfer ratios matching [1]:

**中文｜38**

在近端干扰线对施加共模激励 $(\mathbf e_{\mathrm{CM}}=[0.5,0.5]^T)$ 或差模激励 $(\mathbf e_{\mathrm{DM}}=[-0.5,0.5]^T)$ 时，通过端口对共模电压 $v_{p,c}=\frac12(v_{p,1}+v_{p,2})$ 和差模电压 $v_{p,d}=v_{p,2}-v_{p,1}$，可得到与文献 [1] 一致的带负载端口电压串扰传递比：

$$
\mathrm{XT}_{\mathrm{CM}}^{(p)} = \frac{v_{p,c}}{v_{\mathrm{drv},c}},
\tag{30}
$$

$$
\mathrm{XT}_{\mathrm{DM}}^{(p)} = \frac{v_{p,d}}{v_{\mathrm{drv},d}}
\tag{31}
$$

**英文｜39**

for $p\in\{\mathrm{NE},\mathrm{FE}\}$.
For matched $R_L$ ports, these voltage ratios relate identically to mixed-mode $S$-parameters via $\mathrm{XT}_{\mathrm{CM}}^{(p)} = S_{cc,p1}/(1+S_{cc11})$ and $\mathrm{XT}_{\mathrm{DM}}^{(p)} = S_{dd,p1}/(1+S_{dd11})$. Thus, $\mathrm{XT}$ coincides with $S_{cc21}$ or $S_{dd21}$ only when driven-port reflection is negligible ($|S_{11}|\ll 1$), and differs noticeably under strong impedance mismatch (such as low frequencies or $R_L=200\,\Omega$), where VNA comparisons must apply the exact $(1+S_{11})^{-1}$ factor or compare $S$-parameters directly.

**中文｜39**

其中，$p\in\{\mathrm{NE},\mathrm{FE}\}$，分别表示近端和远端。对于匹配的 $R_L$ 端口，上述电压比与混合模 S 参数之间具有严格关系：$\mathrm{XT}_{\mathrm{CM}}^{(p)}=S_{cc,p1}/(1+S_{cc11})$，以及 $\mathrm{XT}_{\mathrm{DM}}^{(p)}=S_{dd,p1}/(1+S_{dd11})$。因此，只有在驱动端口反射可忽略 $(|S_{11}|\ll1)$ 时，XT 才与 $S_{cc21}$ 或 $S_{dd21}$ 一致。在强阻抗失配条件下，例如低频或 $R_L=200\ \Omega$ 时，两者存在明显差异；此时与 VNA 结果比较，必须采用精确的 $(1+S_{11})^{-1}$ 修正因子，或直接比较 S 参数。

#### Theorem 1 (Reciprocity, Strict Passivity, and Consistency) / 定理 1（互易性、严格无源性与一致性）

**英文｜40**

Assume $\omega>0$, reciprocal orthotropic panels with $\sigma_x,\sigma_y>0$, passive terminations $R_L>0$, passive fastener contacts $\Re(Z_{c,f})\ge 0$, a passive non-magnetic homogeneous dielectric with $\varepsilon'_r>0$ and $\sigma_{d,\mathrm{eff}}\ge0$, and an exact symmetric positive-definite partial inductance matrix $\mathbf{L}_y\succ 0$. Then for arbitrary asymmetric multi-seam topologies, $\mathbf{Y}_{\mathrm{TC\text{-}DG}}(\omega)$ satisfies: (i) exact reciprocity $\mathbf{Y}_{\mathrm{TC\text{-}DG}}^T=\mathbf{Y}_{\mathrm{TC\text{-}DG}}$; (ii) strict passivity $\frac{1}{2}\Re(\mathbf{V}^H\mathbf{Y}_{\mathrm{TC\text{-}DG}}\mathbf{V})\ge 0\;\forall\mathbf{V}\in\mathbb{C}^{N_{\mathrm{tot}}}$ (strictly positive for every non-trivial current mode); and (iii) gauge invariance ($\mathbf{A}_y\mathbf{1}_g=\mathbf{0}$) together with exact continuous-plate reduction when $\mathcal{B}^{(q)}=\{1,\dots,N_g\}$ and $Z_{c,f}=0$.

**中文｜40**

假设 $\omega>0$，正交各向异性板满足互易性且 $\sigma_x,\sigma_y>0$，端接为无源端接且 $R_L>0$，紧固件接触为无源接触且 $\Re(Z_{c,f})\ge0$，周围介质为无源、非磁性均匀介质且 $\varepsilon'_r>0$、$\sigma_{d,\mathrm{eff}}\ge0$，并且部分电感矩阵为精确的对称正定矩阵 $\mathbf L_y\succ0$。则对于任意非对称多接缝拓扑，$\mathbf Y_{\mathrm{TC\text{-}DG}}(\omega)$ 满足：

（i）**严格互易性**：$\mathbf Y_{\mathrm{TC\text{-}DG}}^T=\mathbf Y_{\mathrm{TC\text{-}DG}}$。

（ii）**严格无源性**：$\frac12\Re(\mathbf V^H\mathbf Y_{\mathrm{TC\text{-}DG}}\mathbf V)\ge0$，对任意 $\mathbf V\in\mathbb C^{N_{\mathrm{tot}}}$ 均成立，并且对于每个非平凡电流模式，该量严格为正。

（iii）**规范不变性**，即 $\mathbf A_y\mathbf1_g=\mathbf0$；同时，当 $\mathcal B^{(q)}=\{1,\dots,N_g\}$ 且 $Z_{c,f}=0$ 时，模型严格退化为连续平板模型。

#### Proof / 证明

**英文｜41**

(i) Real symmetric $(\mathbf{L}^{\mathrm{lon}}_x,\mathbf{C}^{\mathrm{lon}}_x,\mathbf{G}^{\mathrm{lon}}_x)$ and diagonal $Z_{s,x}$ render $\mathbf{Z}^{\mathrm{lon},(m)}_x,\mathbf{Y}^{\mathrm{lon},(m)}_x$ complex symmetric; since $[\mathbf{Z}^{-1}f(\mathbf{Z}\mathbf{Y})]^T=\mathbf{Z}^{-1}f(\mathbf{Z}\mathbf{Y})$ for any analytic matrix function $f$, $\mathbf{A}_m,\mathbf{B}_m$ and hence $\mathbf{Y}_{x,n}$ are symmetric. Likewise, $\mathbf{L}_y^T=\mathbf{L}_y$ implies $\mathbf{Z}_y^T=\mathbf{Z}_y$ and $\mathbf{Y}_{y,n}^T=\mathbf{Y}_{y,n}$, while all two-terminal elements in $\mathbf{Y}_{\mathrm{term}}$ are symmetric. (ii) Writing $\frac{1}{2}\gamma_\alpha t_g=(1+j)\xi$ with $\xi=t_g/(2\delta_\alpha)>0$ in (12) gives $\Re(Z_{s,\alpha})=\frac{1}{2\sigma_\alpha\delta_\alpha}\frac{\sinh(2\xi)+\sin(2\xi)}{\cosh(2\xi)-\cos(2\xi)}>0$. Consequently $\frac{1}{2}(\mathbf{Z}_y+\mathbf{Z}_y^H)=\Re(\mathbf{Z}_{y,\mathrm{int}})\succ 0$; letting $\mathbf{u}=\mathbf{Z}_y^{-1}\mathbf{A}_y\mathbf{V}$ yields $\Re(\mathbf{V}^H\mathbf{Y}_{y,n}\mathbf{V})=\mathbf{u}^H\frac{\mathbf{Z}_y+\mathbf{Z}_y^H}{2}\mathbf{u}\ge 0$, and each passive lossy MTL span and resistive load/contact adds positive-semidefinite dissipation. In particular, dielectric loss contributes $\frac{1}{2}\int \mathbf{V}(x)^H\mathbf{G}^{\mathrm{lon}}_x\mathbf{V}(x)\,\mathrm{d}x\ge0$ to the time-average dissipated power, while conductor and termination losses remain non-negative (strictly positive whenever any port current flows). (iii) Every row of $\mathbf{A}_y$ sums to zero, so uniform ground potential shifts induce zero transverse current, and full-width bridging with $Z_{c,f}=0$ restores identical span matrices to an unbroken plate.

**中文｜41**

（i）实对称矩阵 $(\mathbf L^{\mathrm{lon}}_x,\mathbf C^{\mathrm{lon}}_x,\mathbf G^{\mathrm{lon}}_x)$ 与对角形式的 $Z_{s,x}$，使 $\mathbf Z^{\mathrm{lon},(m)}_x$ 和 $\mathbf Y^{\mathrm{lon},(m)}_x$ 均为复对称矩阵。对于任意解析矩阵函数 $f$，有 $[\mathbf Z^{-1}f(\mathbf Z\mathbf Y)]^T=\mathbf Z^{-1}f(\mathbf Z\mathbf Y)$，因此 $\mathbf A_m$、$\mathbf B_m$ 以及由它们组装的 $\mathbf Y_{x,n}$ 均为对称矩阵。同样，由 $\mathbf L_y^T=\mathbf L_y$ 可得 $\mathbf Z_y^T=\mathbf Z_y$ 和 $\mathbf Y_{y,n}^T=\mathbf Y_{y,n}$；同时，$\mathbf Y_{\mathrm{term}}$ 中所有二端元件的导纳贡献也均具有对称性。

（ii）在式 (12) 中令 $\frac12\gamma_\alpha t_g=(1+j)\xi$，其中 $\xi=t_g/(2\delta_\alpha)>0$，可得 $\Re(Z_{s,\alpha})=\frac{1}{2\sigma_\alpha\delta_\alpha}\frac{\sinh(2\xi)+\sin(2\xi)}{\cosh(2\xi)-\cos(2\xi)}>0$。因此，$\frac12(\mathbf Z_y+\mathbf Z_y^H)=\Re(\mathbf Z_{y,\mathrm{int}})\succ0$。令 $\mathbf u=\mathbf Z_y^{-1}\mathbf A_y\mathbf V$，则 $\Re(\mathbf V^H\mathbf Y_{y,n}\mathbf V)=\mathbf u^H\frac{\mathbf Z_y+\mathbf Z_y^H}{2}\mathbf u\ge0$，并且每个无源有损 MTL 区段以及电阻性负载或接触均增加半正定的耗散贡献。具体而言，介质损耗对时间平均耗散功率的贡献为 $\frac12\int\mathbf V(x)^H\mathbf G^{\mathrm{lon}}_x\mathbf V(x)\,\mathrm dx\ge0$，导体和端接损耗也保持非负；只要存在端口电流流动，导体和端接损耗即严格为正。

（iii）$\mathbf A_y$ 的每一行元素之和均为零，因此接地电势的整体均匀平移不会产生横向电流。当采用全宽桥接且 $Z_{c,f}=0$ 时，区段矩阵恢复为与无接缝平板完全相同的形式。证毕。

**英文｜42**

Finally, TC-DG-MTL clarifies why a specialized MTL–transverse hybrid remains compelling alongside general surface PEEC [18, 27, 28] and hybrid GMTL–MPIE [25, 26] solvers. A conventional dense-direct 3D surface PEEC model discretizes both harness and plate axially into electrically short cells ($\Delta x\le\lambda/10$) and assembles three dense matrices ($\mathbf{L}_{x,\mathrm{3D}},\mathbf{L}_{y,\mathrm{3D}},\mathbf{P}_{\mathrm{3D}}$), incurring $O([M_{\mathrm{PEEC}}(N_w+N_g)]^3)$ factorization cost that grows as $O(L_{\mathrm{tot}}^3)$ with harness length. While fast-multipole or $\mathcal{H}$-matrix PEEC accelerations reduce iterative matrix-vector cost toward $O(N\log N)$, their unknown count still scales linearly with $L_{\mathrm{tot}}$ and requires iterative frequency-dependent reassembly. By contrast, TC-DG-MTL eliminates $\mathbf{L}_{x,\mathrm{3D}}$ and $\mathbf{P}_{\mathrm{3D}}$ analytically through (15)–(16) and collapses uniform harness bays far from seams (beyond the lateral relaxation length $L_{\mathrm{decay}}\sim W/2$) into single exact MTL spans, keeping seam-localized dimensions fixed ($O(1)$ incremental cost as $L_{\mathrm{tot}}$ increases) and reusing a single frequency-independent $\mathbf{L}_y$. Compared with full-wave GMTL–MPIE formulations that handle arbitrary 3D curved surfaces by reassembling frequency-dependent integral-equation blocks, TC-DG-MTL trades geometric generality for sub-second broadband sweeps on planar multi-seam structures within the quasi-TEM and non-retardation bounds stated above, with aligned orthotropic axes.

**中文｜42**

最后，TC-DG-MTL 说明了为何在通用表面 PEEC [18, 27, 28] 以及混合 GMTL–MPIE [25, 26] 求解器之外，专门构建的 MTL—横向网络混合方法仍具有吸引力。采用稠密矩阵直接求解的常规三维表面 PEEC 模型，需要将线束和平板均沿轴向划分为电尺寸较小的单元 $(\Delta x\le\lambda/10)$，并组装三个稠密矩阵 $(\mathbf L_{x,\mathrm{3D}},\mathbf L_{y,\mathrm{3D}},\mathbf P_{\mathrm{3D}})$。其矩阵分解计算量为 $O([M_{\mathrm{PEEC}}(N_w+N_g)]^3)$，随线束长度按 $O(L_{\mathrm{tot}}^3)$ 增长。尽管快速多极子或 $\mathcal H$ 矩阵 PEEC 加速方法可将迭代过程中的矩阵—向量乘法计算量降低至接近 $O(N\log N)$，其未知量数量仍随 $L_{\mathrm{tot}}$ 线性增长，并且需要随频率反复重新组装。相比之下，TC-DG-MTL 通过式 (15)–(16) 在解析层面消去了 $\mathbf L_{x,\mathrm{3D}}$ 和 $\mathbf P_{\mathrm{3D}}$，并将远离接缝、超过横向电流弛豫长度 $L_{\mathrm{decay}}\sim W/2$ 的均匀线束区段合并为单个精确 MTL 区段，使接缝局部的系统规模保持不变；随着 $L_{\mathrm{tot}}$ 增加，其增量计算量为 $O(1)$，同时可重复使用同一个与频率无关的 $\mathbf L_y$。全波 GMTL–MPIE 方法通过重新组装随频率变化的积分方程矩阵块来处理任意三维曲面；与之相比，TC-DG-MTL 以几何适用范围的收缩，换取在上述准 TEM 和无迟滞条件下、且正交各向异性主轴与坐标轴对齐时，对平面多接缝结构进行亚秒级宽频扫描的能力。

## 图题中英文对照

### Fig. 1 / 图 1

**英文**

Conceptual evolution from conventional DG-MTL to TC-DG-MTL across a fastened metal–CFRP seam: (a) physical hybrid panel with an open air gap $g$ bridged only by discrete fasteners $\mathcal{B}^{(q)}$; (b) conventional DG-MTL [1] and segmented baseline (Seg-DG), showing the original touching-cylinder cross-section ($\mathbf{L}^{\mathrm{lon}}_{\mathrm{DG}},\mathbf{C}^{\mathrm{lon}}_{\mathrm{DG}},z^{\mathrm{lon}}_{\mathrm{cyl}}$), end-only star ties $\mathbf{Y}_{\hat{g}}$, and the absence of interior transverse paths ($\mathbf{Y}_{y,n}=\mathbf{0}$); and (c) proposed coplanar flat-strip TC-DG-MTL, replacing ground cylinders with flat strips in $z=0$ ($\mathbf{L}^{\mathrm{lon}}_x,\mathbf{C}^{\mathrm{lon}}_x,Z_{s,x},Z_{s,y}$) and coupling longitudinal spans $\mathbf{Y}_{x,n}$ to the orthogonal transverse network $\mathbf{Y}_{y,n}$ ($\mathbf{L}_y$) through shared KCL nodes to resolve 2D lateral return-current detouring.

**中文**

跨越金属–CFRP 紧固连接接缝时，从常规 DG-MTL 到 TC-DG-MTL 的概念演进：（a）实际混合材料板，开放空气缝隙 $g$ 仅由离散紧固件 $\mathcal B^{(q)}$ 桥接；（b）常规 DG-MTL [1] 及分段基线模型 Seg-DG，展示原始相接圆柱横截面 $(\mathbf L^{\mathrm{lon}}_{\mathrm{DG}},\mathbf C^{\mathrm{lon}}_{\mathrm{DG}},z^{\mathrm{lon}}_{\mathrm{cyl}})$、仅位于两端的星形连接网络 $\mathbf Y_{\hat g}$，以及内部横向路径的缺失 $(\mathbf Y_{y,n}=\mathbf0)$；（c）本文提出的共面扁平条带 TC-DG-MTL，以位于 $z=0$ 的扁平条带替代接地圆柱，对应参数为 $(\mathbf L^{\mathrm{lon}}_x,\mathbf C^{\mathrm{lon}}_x,Z_{s,x},Z_{s,y})$，并通过共享的 KCL 节点，将纵向区段 $\mathbf Y_{x,n}$ 与正交横向网络 $\mathbf Y_{y,n}$（包含 $\mathbf L_y$）耦合，以描述回流电流的二维横向绕行。

### Fig. 2 / 图 2

**英文**

Global TC-DG-MTL equivalent circuit across a fastened metal–CFRP seam. Blue blocks represent the segmented longitudinal coplanar flat-strip MTL operator $\mathbf{Y}_{x,n}$ ($\mathbf{L}^{\mathrm{lon}}_x,\mathbf{C}^{\mathrm{lon}}_x,Z_{s,x}/w_k$); the peach seam zone couples bridged fastener strips ($Z_c=R_c+j\omega L_c$) and open-gap terminations to the green orthogonal transverse network $\mathbf{Y}_{y,n}$ ($Z_{y,\mathrm{int}},L_{y,pp}$) linked across all branches by full 2D mutual partial inductances $L_{y,pq}$ (purple, with $\mathbf{L}_{xy}=\mathbf{0}$ and joint coupling enforced via shared KCL nodes $\mathbf{V}$); dielectric shunt conductances $\mathbf{G}^{\mathrm{lon}}_x$, present in parallel with $\mathbf{C}^{\mathrm{lon}}_x$ in the general lossy formulation, are omitted from the schematic for clarity; slate end blocks depict the vertical termination risers $\mathbf{Y}_{\mathrm{term}}$ ($V_s,R_L,L_{\mathrm{arm}},L_{\mathrm{gnd}}$).

**中文**

跨越金属–CFRP 紧固连接接缝的全局 TC-DG-MTL 等效电路。蓝色模块表示分段纵向共面扁平条带 MTL 算子 $\mathbf Y_{x,n}$，包含参数 $(\mathbf L^{\mathrm{lon}}_x,\mathbf C^{\mathrm{lon}}_x,Z_{s,x}/w_k)$；浅橙色接缝区域将紧固件桥接条带 $(Z_c=R_c+j\omega L_c)$ 和开放缝隙端部与绿色的正交横向网络 $\mathbf Y_{y,n}$ 耦合，后者包含 $(Z_{y,\mathrm{int}},L_{y,pp})$，并通过完整二维部分互感 $L_{y,pq}$ 将全部支路相互连接。紫色表示这些互感耦合；其中 $\mathbf L_{xy}=\mathbf0$，纵横向的联合耦合通过共享 KCL 节点 $\mathbf V$ 实现。一般有损模型中，与 $\mathbf C^{\mathrm{lon}}_x$ 并联的介质损耗电导 $\mathbf G^{\mathrm{lon}}_x$ 为使示意图清晰而未画出。两端的灰蓝色模块表示竖直端接引线网络 $\mathbf Y_{\mathrm{term}}$，包含 $(V_s,R_L,L_{\mathrm{arm}},L_{\mathrm{gnd}})$。

## Table II / 表 II

**英文标题**：Formula Inheritance From Conventional DG-MTL [1] to the Improved Longitudinal Operator

**中文标题**：从常规 DG-MTL [1] 到改进纵向算子的公式继承关系

| Model Element / 模型要素 | Conventional DG-MTL [1] / 常规 DG-MTL [1] | Improved Longitudinal Model / 改进纵向模型 |
|---|---|---|
| Ground geometry / 接地几何 | Touching cylinders ($d_g=t_g$, $z=-t_g/2$) / 相接圆柱 | Coplanar flat strips ($w_k$, $z=0$) / 共面扁平条带 |
| External $\mathbf L^{\mathrm{lon}},\mathbf C^{\mathrm{lon}}$ / 外电感与电容 | Thin-wire log approx. $\mathbf L^{\mathrm{lon}}_{\mathrm{DG}},\mathbf C^{\mathrm{lon}}_{\mathrm{DG}}$, (5)–(7) / 细线对数近似 | Flat-strip GMD $\mathbf L^{\mathrm{lon}}_x,\mathbf C^{\mathrm{lon}}_x$, (10)–(11) / 扁平条带几何平均距离 |
| Ground impedance / 接地阻抗 | Isotropic cylinder $z^{\mathrm{lon}}_{\mathrm{cyl}}$, (8)–(9) / 各向同性圆柱阻抗 | Orthotropic sheet $Z_{s,x}/w_k$, (12) / 正交各向异性薄片阻抗 |
| Longitudinal solve / 纵向求解 | Uniform line / end-only $\mathbf Y_{\hat g}$ / 均匀传输线及仅在两端设置的连接网络 | Segmented nodal $\mathbf Y_{x,\mathrm{span}}^{(m)}\to\mathbf Y_{x,n}$, (15)–(16) / 分段节点导纳组装 |

