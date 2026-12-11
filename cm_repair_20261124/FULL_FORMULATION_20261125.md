# 动态PEC几何网络：完整离散公式与效率边界

本文件对应wire_reaction.py最终r1及自参考材料增量实现。它是PEC平面上薄线电场积分方程的低阶Galerkin离散，属于可复用的电磁建模框架；“动态PEC”是本项目简称，不是新发现的物理定律。当前程序几何拓扑仍为两对四主线、八臂、四地线，不是任意线束通用软件。

## A. 物理域与连续性

时间约定exp(+jωt)，上半空间为空气，PEC无限平面z=0。定义全部真实导线中心线之并Γ，各支路沿正切t(s)定向，线电流I(s)，线电荷λ(s)。

\[
\mathbf j(s)=\mathbf t(s)I(s),\qquad
\frac{dI}{ds}+j\omega\lambda=0,\qquad
\lambda=\frac{j}{\omega}\frac{dI}{ds}.
\tag{1}
\]

导线交汇处满足定向电流守恒，使分支散度没有被遗漏的节点δ电荷。接地支路在PEC面终止，由镜像完成边界条件。

## B. 实际代码的72个基函数

以j标识一个加载臂/端口，g标识同端同线对的公共接地支路；c标识四条主线。每条主线长度ℓ=0.2m、主线半径0.55mm，臂长a=1.1mm、地线高h=4mm，臂/地线半径55μm。正方向：主线近端→远端；臂N→主线；地线板→N。

设端口电流i_j、主线内部模态α_cn、N侧臂模式n_j、主线侧臂模式o_j、地线坡度模式β_g与正弦模式γ_g。它们均是待解复电流系数，不是FEKO拟合参数。

主线上u=x/ℓ∈[0,1]：

\[
I_c(u)=(i_{cN}+o_{cN})(1-u)
-(i_{cF}+o_{cF})u
+\sum_{n=1}^{p}\alpha_{cn}\sin(n\pi u).
\tag{2}
\]

臂上v=s/a∈[0,1]：

\[
I_{a,j}(v)=i_j+n_jT_N(v)+o_jT_O(v),
\tag{3}
\]

\[
T_N(v)=\begin{cases}1-3v,&0\leq v<1/3\\0,&v\geq1/3,\end{cases}
\quad
T_O(v)=\begin{cases}0,&v\leq2/3\\3v-2,&2/3<v\leq1.\end{cases}
\tag{4}
\]

加载位于中间三分之一段，因此该段电流恰为i_j，所有内部基函数在加载段均为零。

地线上w=z/h∈[0,1]，左右两臂为j−与j+：

\[
I_g(w)=i_{j-}+i_{j+}+(n_{j-}+n_{j+})w
+\beta_g(1-w)+\gamma_g\sin(\pi w).
\tag{5}
\]

在N处，(5)恰等于两臂(3)在v=0的电流之和；主线与臂交汇也满足(2)/(3)的定向连续性。每段电荷直接按(1)求导得到。

总自由度N=8+4p+8+8+4+4=32+4p。主版本p=10，N=72；检查p=14，N=88。将以上表达写成

\[
\mathbf j(s)=\sum_{a=1}^{N}a_a\mathbf f_a(s),\quad
\lambda(s)=\frac{j}{\omega}\sum_{a=1}^{N}a_a d_a(s),
\quad d_a=\nabla_\Gamma\!\cdot\mathbf f_a.
\tag{6}
\]

## C. 迟滞核与PEC镜像

\[
k=\omega\sqrt{\mu_0\epsilon_0},\quad
R=|\mathbf r-\mathbf r'|,\quad
\mathbf M=\mathrm{diag}(1,1,-1),\quad
R_i=|\mathbf r-\mathbf M\mathbf r'|.
\tag{7}
\]

未正则化的物理核g_k(R)=exp(−jkR)/R。PEC镜像电流为−M j，镜像电荷为−λ。

\[
\mathbf A(\mathbf r)=\frac{\mu_0}{4\pi}\int_\Gamma
\left[\mathbf j(s')g_k(R)-\mathbf M\mathbf j(s')g_k(R_i)\right]ds',
\tag{8}
\]

\[
\phi(\mathbf r)=\frac1{4\pi\epsilon_0}\int_\Gamma
\lambda(s')\left[g_k(R)-g_k(R_i)\right]ds',
\quad \mathbf E=-j\omega\mathbf A-\nabla\phi.
\tag{9}
\]

这些是迟滞势/镜像框架；它们包含近场和辐射，不能将“动态”仅等同于远场辐射。

实际薄线自作用采用r1近似：

\[
\bar a^2=\frac{a(s)^2+a(s')^2}{2},\quad
g_d(R)=\frac1{\sqrt{R^2+\bar a^2}}
+\frac{e^{-jkR}-1}{R},\quad
\lim_{R\to0}\frac{e^{-jkR}-1}{R}=-jk.
\tag{10}
\]

镜像核g_i=exp(−jkRi)/Ri。式(10)是薄线核近似，不是精确圆柱面双积分；物理半径固定，未按FEKO调节。静态控制将k置零，但电路中的jω和1/(jω)项仍保留，所以静态控制不是把频率设为零。

## D. Galerkin反应矩阵

在非加载导线上施加PEC切向电场条件，以同组实基函数测试并对标势项分部积分，得到：

\[
\mathcal Z_{ab}=\frac{j\omega\mu_0}{4\pi}
\iint_{\Gamma\times\Gamma}
\left[(\mathbf f_a\!\cdot\mathbf f_b)g_d
-(\mathbf f_a\!\cdot\mathbf M\mathbf f_b)g_i\right]ds\,ds'
+\frac1{j\omega4\pi\epsilon_0}
\iint_{\Gamma\times\Gamma}d_a(s)d_b(s')
(g_d-g_i)ds\,ds'.
\tag{11}
\]

第一项是磁矢势贡献，第二项是电荷标势贡献。未添加经验增益或延时。未知系数由线性方程求解。

积分点r_q、权w_q处令F_α[q,a]=w_q f_{a,α}(r_q)，D[q,a]=w_q d_a(r_q)，核矩阵G_d[q,t]、G_i[q,t]按(10)计算，则代码等价于：

\[
\mathcal Z=\frac{j\omega\mu_0}{4\pi}
\{F_x^T(G_d-G_i)F_x+F_y^T(G_d-G_i)F_y+F_z^T(G_d+G_i)F_z\}
+\frac{1}{j\omega4\pi\epsilon_0}D^T(G_d-G_i)D.
\tag{12}
\]

这里是普通转置，不是共轭转置；对应实基函数的互易Galerkin双线性形式。功率/无源检查另使用Hermitian形式。

## E. 八端口与端接

按端口系数a_p∈C⁸与内部系数a_u∈C^(N−8)分块：

\[
\begin{bmatrix}\mathcal Z_{pp}&\mathcal Z_{pu}\\
\mathcal Z_{up}&\mathcal Z_{uu}\end{bmatrix}
\begin{bmatrix}a_p\\a_u\end{bmatrix}
+\begin{bmatrix}Z_La_p\\0\end{bmatrix}
=\begin{bmatrix}e\\0\end{bmatrix}.
\tag{13}
\]

内部消元：

\[
Z_G=\mathcal Z_{pp}-\mathcal Z_{pu}\mathcal Z_{uu}^{-1}\mathcal Z_{up},
\quad i_p=(Z_G+Z_L)^{-1}e.
\tag{14}
\]

实现使用线性求解而非显式求逆。本例ZL=50I₈；CM激励e=(0.5,0.5,0,…,0)ᵀ V，DM为(−0.5,0.5,0,…,0)ᵀ V。实际加载间隙电压vp=e−50ip。

\[
H_{NEXT,c}=\frac{v_{p5}+v_{p6}}{v_{p1}+v_{p2}},\quad
H_{FEXT,c}=\frac{v_{p7}+v_{p8}}{v_{p1}+v_{p2}}.
\tag{15}
\]

端口归一化与旧比较保持一致。

## F. MTL材料增量：实现定义与近似性质

\[
Z_{hyb}^{(m)}:=Z_{G,PEC}+\left[Z_{MTL}^{(m)}(\sigma_{Al})-Z_{MTL}^{(m)}(\infty)\right],\quad m=DG,GI.
\tag{16}
\]

每种MTL各减自己的无损参考，其他几何、加载截面与端部支路不变。DG的∞表示将地导体内部阻抗置零，保留其离散地几何；GI的∞表示将地阻抗修正置零。

式(14)为给定离散矩阵的严格Schur消元；式(10)是薄线近似；式(16)则是工程混合近似，不是从完整有限导电板边界严格消元出的恒等式。式(16)未在CFRP、各向异性及接缝上验证，不能用“PEC物理正确”替它提供普适有效性证明。

## G. 复用范围

同几何、相同端口、已有频点：可保存ZG(f)或Zhyb(f)，改变源、相位、幅度、外接负载时只解8×8方程。原MTL也能缓存端口网络，不能把缓存收益算作新方法独有优势。

改变线长/间距/高度/端部形状/端口位置：当前ZG需重建；不是原矩阵可原样复用。新增频点需要计算新k的核，除非另建并验证无源、因果插值模型。有限板、CFRP、拼接界面需要适用的边界核或联合离散，不能直接复用无限PEC镜像。

## H. 计算代价

当前N=72但全局积分点Q=4×40×8+8×3×16+4×100=2064。每个频点形成两两核矩阵并做(12)，不能仅凭“72未知量”推断其代价很低。

当前稠密实现的主要量级：

\[
T_G=O(Q^2N+QN^2+N^3),\qquad
M_G=O(Q^2+QN+N^2).
\tag{17}
\]

单个2064²复双精度核矩阵约65 MiB，多个核、距离及中间数组可同时存在；这不是实测进程峰值。通常n导体、s区段的直接MTL组装/求解核心约O(s n³)，但具体成本取决于模态、级联、缓存、稳定化及材料积分。当前DG本身含92个辅助地导体，不能把其成本等同于4导体GI。

首次构建将明显增加纯MTL的工作量；复用ZG后端口计算仍很便宜。已有整批运行记录混合了静态/动态及收敛控制，不可当公平速度比。

2026-11-25在同一授权服务器、请求单线程设置、相同100点及DM/CM输出下单次计时：

| 阶段 | 墙钟时间 |
|---|---:|
| 原GI-MTL，100点DM/CM | 4.054 s |
| 原DG-MTL，100点DM/CM | 2.595 s |
| Green几何预处理 | 0.293 s |
| 动态PEC八端口构建及100点DM/CM，含数值检查 | 60.123 s |
| 合并已有材料增量，100点DG和GI、DM/CM | 0.0217 s |
| 缓存ZG后100点DM/CM重复10次 | 合计0.0905 s，平均每次0.00905 s |

动态PEC首次构建含几何预处理约60.42 s，约为本次原GI时间的14.9倍、原DG的23.3倍。这不是优化后算法的普适比值，也不是完整混合方法的最终速度比：Green包括构建完整八端口及互易/辐射/S奇异值检查，而原MTL阶段仅求两个激励；合并阶段不含材料增量首次构建成本；导入启动和CSV I/O均排除。原GI本次比DG慢，与本实现每频点地阻抗数值积分有关，不能据此概括GI通常比DG慢。

未计时与FEKO的同线程同精度比较，不能据此宣称比FEKO快多少。固定几何大量端接/激励变化可摊薄首次构建成本；批量改线长/线位/板界面时，重建成本需要逐个方案计入。

原始计时：[performance_20261125.json](performance_20261125.json)；程序：[performance_benchmark_20261125.py](performance_benchmark_20261125.py)。仅一次计时，不是统计性能测试；记录的RSS为阶段结束值，不是峰值。材料增量首次提取成本没有包含在0.0217 s中。

物理依据参考：[MIT迟滞势与矩量法讲义](https://www.ocw.mit.edu/courses/6-635-advanced-electromagnetism-spring-2003/4db413175ea6de6e18c4e4a6d21c227a_Mar12.pdf)、[Altair矩量法基函数与积分离散](https://2025.help.altair.com/2025/feko/topics/feko/user_guide/solver_solution_methods/mom_basic_feko_c.htm)。它们支持方法类别与基本理论，不等于本项目近似核及材料增量已被文献逐项验证。
