# 逐式核算与算法对照

审阅对象为 10 页稿第 II 节，式号来自实际 PDF。记时谐约定为 $e^{j\omega t}$。下文用 R 指 [recompute_all_unified_sk3.py](../campaign_1p5mm_al6061/recompute_all_unified_sk3.py)，用 T 指 [tc_dg_mtl.py](../tc_dg_mtl.py)。这里的“通过”指在列出的物理假设下代数一致，不能据此推出对真实接头的预测精度。

## 1. 式（1）–（5），常规 DG

以 $I$ 正向沿 $+x$、$V$ 相对于同一辅助导体，单位长串联压降和并联电流分别是 $ZI$、$YV$，所以 $V'=-ZI,\ I'=-YV$。用等效回路“导体 i 去、参照线回”对二维对数核作两次差分，得到

$$
L_{ij}=\frac{\mu_0}{2\pi}\ln \frac{D_{i0}D_{j0}}{r_0D_{ij}^\ast},\qquad
D_{ii}^\ast=r_i,\quad D_{i\ne j}^\ast=d_{ij}.
$$

式（3）（4）正确到细线近似。把相切、内部无电连接的圆柱作为回流基函数是建模假设，圆柱相切处没有小半径对大间距的渐近保证。令 $a=d_g/2$，由 $E_x=A I_0(\gamma r)$ 和截面积分 $I=2\pi\sigma A a I_1(\gamma a)/\gamma$ 得式（5）。低频极限为 $1/(\pi a^2\sigma_{\rm gd})+j\omega\mu_0/(8\pi)$，代入 $4\sigma_g/\pi$ 后电阻为 $1/(\sigma_gd_g^2)$，符合等导电面积。浮星点消元得到 $(I-11^T/N_g)/R_g$。

[Rotgerink 等的原文](https://pure.tue.nl/ws/files/182519725/Multiconductor_Transmission_Line_Modeling_of_Crosstalk_Between_Cables_in_the_Presence_of_Composite_Ground_Planes.pdf)讨论连续地板、离散圆柱和端接。文中 Seg-DG 是作者在平条带上构造的断缝对照，不能把其失败数字归于原论文。R 第 303–313 行的基线同时改变了端部横连方式。若要只量化“增加内点路径”的贡献，应再固定端部网络做一次开关试验。

## 2. 式（6）–（8），平条带与参照

自项可直接算得

$$
\frac{2}{w^2}\int_0^w(w-u)\ln u\,du=\ln w-\frac32.
$$

不同条带的互项由 $F''(u)=\ln|u|$ 的四角差给出，$F(u)=u^2(\ln|u|-3/2)/2$。圆线对条带取 $\ln\sqrt{u^2+h^2}$ 的均值，原函数为 $u\ln(u^2+h^2)/2-u+h\arctan(u/h)$。R 第 130–174 行和 T 第 116–165 行与此一致。均质非磁介质中以相同横截面近似构造磁、电核，$LC=\mu_0\epsilon'I,\ LG=\mu_0\sigma_{\rm eff}I$，量纲及符号成立。文中已经说明非均质扩展未验证。对高损耗混合介质，宜说明如何从同一个复导纳场解取得 $G(\omega),C(\omega)$。

**式（6）后的“cancels identically”需要投影。** 更换辅助导体导致的矩阵变化形如 $\Delta L=a1^T+1a^T+c11^T$。若 $1^TI=0$，则 $\Delta L I=1(a^TI)$ 一般仍是非零公共项。对差分投影 $P1=0$ 才有 $P\Delta L I=0$。代码直接用有限距离全矩阵及其逆，没有逐截面显式消去该自由度。仅改参照高度，S1 在 300 MHz、$z_0=-1,-100,-10^5$ m 的 CM NEXT 分别为 −38.58289、−38.58974、−38.59321 dB，相位为 −54.796°、−54.771°、−54.759°。数值影响很小，不能写恒等不变。

## 3. 式（9）–（13），薄片与纵向端口

好导体扩散方程给出 $\gamma^2=j\omega\mu\sigma$。令 $u=\gamma t$，薄片自阻抗 $Z_s=(\gamma/\sigma)\coth u$ 的两个极限为

$$
Z_s=\frac1{\sigma t}+\frac{j\omega\mu t}3+O(\omega^2),\qquad
Z_s\longrightarrow\frac{1+j}{\sigma\delta}\quad(t/\delta\gg1).
$$

这与 T 第 167–185 行、R 第 201–205 行所用分支一致。[Altair 的精确趋肤模型](https://help.altair.com/feko/topics/feko/user_guide/appendix/editfeko_cards/control/card_sk_skin_effect_roughness_feko_r.htm)包含背面反射系数，取 $\eta_c/\eta_0\to0$ 的极限给出上述形式。100 MHz 时两种板的日志与式（9）在打印精度内一致，见 [S1 的 FEKO 输出](../campaign_1p5mm_al6061/AC_edge2_100M_LD50.out) 第 173、180 行。该标量边界条件不等同于独立求解上下两面的耦合阻抗矩阵。对称双面激励的等效值 $\gamma\coth(\gamma t/2)/(2\sigma)$ 还依赖另一种激励条件。建议准确命名，不能为了改善拟合任意替换。

式（10）中的 $Z_s/w$ 为 Ω/m，式（11）为 S/m。令 $V=S u,\ ZY=S\Gamma^2 S^{-1}$，则 $u_i''=\gamma_i^2 u_i$。用两端电压插值

$$
u_i(x)=\frac{\sinh[\gamma_i(\ell-x)]}{\sinh(\gamma_i\ell)}u_i(0)
       +\frac{\sinh(\gamma_i x)}{\sinh(\gamma_i\ell)}u_i(\ell).
$$

代入 $I=-Z^{-1}V'$，两端口取流入电流 $[I(0),-I(\ell)]^T$，于是

$$
A=Z^{-1}S\,{\rm diag}[\gamma_i\coth(\gamma_i\ell)]S^{-1},\qquad
B=-Z^{-1}S\,{\rm diag}[\gamma_i\,{\rm csch}(\gamma_i\ell)]S^{-1}.
$$

左乘次序及负号正确。另用状态矩阵指数 $\exp[-\ell\left(\begin{smallmatrix}0&Z\\Y&0\end{smallmatrix}\right)]$ 解两端口，未调用特征向量分解作为参考。CFRP 的 52 导体截面、一个余弦分段，0.3、10、100、300 MHz 下相对 Frobenius 差分别为 $3.86\times10^{-15}$、$1.46\times10^{-14}$、$2.13\times10^{-14}$、$3.33\times10^{-14}$。

**实现边界。** T 第 188–202 行始终调用 eig，分母用 expm1 缓解相消，最后强制对称化。没有正文所述的显式 Taylor 切换或无损重根标量分支。极限分别为 $1/\ell+\gamma^2\ell/3+\cdots$ 与 $1/\ell-\gamma^2\ell/6+\cdots$。恰在零频还涉及 PEC 的奇异 $Z$，无损半波处 $\sinh(\gamma\ell)=0$，均不能由“overflow-free”推出可逆性。正文可限定为非奇异正频率，另说明退化处理。

## 4. 式（14）–（20），横向耦合

在均匀标量磁矢势核、轴向脉冲且主轴对齐的前提下，单位支路电流面基函数为 $\hat x/w_i$ 和 $\hat y/\Delta x_j$。故

$$
L_{xy,ij}=\frac{\mu_0}{4\pi w_i\Delta x_j}
\int_{S_{x,i}}\int_{S_{y,j}}\frac{\hat x\cdot\hat y}{R}\,dS'\,dS=0.
$$

式（15）未写归一化，原式核量纲为 H·m²，零结论仍成立。总矢势是各源的矢量叠加，通常不与某点总电流平行。标量迟滞核也保留方向点积，因此正交性无法论证舍弃纵向非局部项或忽略迟滞。还应单独说明端臂和沿 $y$ 的板电流之间忽略的互感。

对式（16）作面积积分即节点电荷守恒。须给 $j_{d,n}$ 指明方向和物理定义。若 $\rho_s$ 是自由电荷，就不能又将同一份位移电流计入 $j_{d,n}$。建议显式把泄漏与电荷储存映射到纵向段的 $G,C$，说明组装中没有再接第二份电容。缝边开路节点仍可充放电。Seg-DG 仍满足自己的 KCL，正文“restores low-frequency KCL”应改为恢复横向导电路径。

取横向片基函数 $b_p=\hat y/\Delta x_p$，则局部内阻为 $\int Z_s b_p\cdot b_p\,dS=Z_s s_p/\Delta x_p$。对磁矢势做同样测试可得

$$
L_{pq}=\frac{\mu_0}{4\pi\Delta x_p\Delta x_q}
  \int_{S_p}\int_{S_q}\frac{dS'\,dS}{R}
 =\frac{\mu_0}{4\pi}s_ps_q\overline{1/R}.
$$

故式（17）–（20）成立，前提是写清测试函数、支撑区和平均电压的近似。若两个基函数同向重叠，同样的局部测试还会给出 $Z_s |S_p\cap S_q|/(\Delta x_p\Delta x_q)$。主程序用重叠的积分片算磁耦合，同时用不重叠的局部支路算内阻，电流后处理又使用半距分区。若有意让不同算子用不同支撑，应说明如何保证一致性并检验收敛。细节见[主报告](Review.md)。

## 5. 式（21）–（24），端接与读数

并联等电位近似下，给每条桥支路加 $Z_c w_f/w_k$ 后，总导纳为 $\sum_k w_k/(w_f Z_c)=1/Z_c$，除以缝长转成单位长增量正确。只有在各条带端电压近似相同和电流分布满足相应假设时，才可将它等同一个集总接头。$w_f\ll\lambda$ 本身不能排除局部电阻压降、拥挤或非均匀电流。R 第 239–243 行把桥宽写死为 5 mm，多缝类及 CAN 类直接使用桥材料电导率。对任意桥宽和任意复接触阻抗的推广需要相应代码或收窄实现描述。

电路节点应区分两对线和两端，共四个 $N$。每个引脚连接最近两条带，各分得按条宽加权的导纳（R 第 316–339 行）。实际端口支路满足

$$
i_p=\frac{e_p+V_N-V_w}{R_L+j\omega L_{\rm arm}},\qquad
v_p=e_p-R_Li_p=V_w-V_N+j\omega L_{\rm arm} i_p .
$$

所以 $V_w-V_N$ 与 $v_p$ 是不同参考面。以 $v_c=(v_1+v_2)/2,\ v_d=v_2-v_1$，匹配实参考阻抗、仅激励一个模态、输出端无入射波时，$\mathrm{XT}=S_{p1}/(1+S_{11})$ 成立。混合负载算例应直接求解 $i=(Z_{\rm net}+R)^{-1}e$，并区分开路源电压和输入端实际电压。

**电流读数有两处差异。** R 第 283–285、374–385、605–616 行的 $A_y$ 每行是 $(-1,+1)$，沿正 $y$ 的电流密度为 $-I_y/\Delta x_m$。纵向图值是 $(I_L-I_R)/(2w_k)$，两端均按流入段定义，不等于直接读取左端电流，也不严格等于传播段中点值。改变整组支路参考方向对 $A_y^TZ_y^{-1}A_y$ 无影响，但会改变图 4 箭头含义。

## 6. 定理 1 的证明边界

对两组解，$Z^T=Z,\ Y^T=Y$ 给出 $\partial_x(V_a^TI_b-I_a^TV_b)=0$，配合两端口流入方向，纵向端口导纳复对称。对单解积分得

$$
\Re\{V_L^H I_L+V_R^H I_R\}
=\int_0^\ell(I^H\operatorname{Herm}(Z)I+V^H\operatorname{Herm}(Y)V)\,dx\ge0 .
$$

横向用 $u=Z_y^{-1}A_yV$ 即得 $\Re V^HY_{y,n}V=u^H\operatorname{Herm}(Z_y)u\ge0$。式（9）的实部符号正确。故有限、非奇异端口矩阵的互易与逐频耗散性成立。完整的因果正实性还需要复频解析条件。不能由某些频点非负推出任意插值或时域模型皆被动。

$A_y1_g=0$ 仅证明横向算子对地节点统一平移不敏感。R 第 341–346、1007–1010 行仅在 S1 四点检查，将排序后的第二个特征值当作最低非参照值。未证明最小特征向量就是参照模态。1 MHz 全谱最小值约 $-5.35\times10^{-14}$ S，可与数值舍入相容。建议报告相对谱容差、未对称化残差和最小全谱特征值。

连续板极限还需要桥区材料和厚度一致。即使所有条带连通且 $Z_c=0$，当前截断仍使 $\sum\Delta x=L-g$。第 4 页定理只明确恢复了纵向算子，摘要和结论却容易读成全模型退化。要证明后者，应把虚缝的横向片区也恢复，与同节点无缝板逐矩阵或逐端口比较。异材连续板的对照不满足同材假设。
