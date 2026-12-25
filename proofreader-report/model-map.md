# Model map · TC-DG-MTL

以 14 页 PDF 为准，公式全文见 [转录](paper-context.md)。文中电压为相对辅助参考导体的相量。取 $e^{j\omega t}$，$T$ 表示转置，$H$ 表示共轭转置。

## Concepts

|对象与原文位置|精确定义|可核查量|
|---|---|---|
|p.2 “floating star” 和 “Seg-DG”|基线为端部浮星，Full 在所有站加横支路并去掉端星。各有相同桥、端接、长向带条|浮星矩阵乘全一向量为零。保留端星的对照在 p.6|
|p.2 “auxiliary reference conductor”|$r_0=r_w$，位于 $(0,-100\,\mathrm m)$，$D_{i0}$ 取实际距离。$d_{ij}$ 为中心距，$w_k,r_w,h_i$ 分别为条宽、线半径、线心高度|改变参考时测零净电流子空间的投影和 $C_x\mathbf1$，二者分开|
|pp.2–3 “uniform spans”|$x_m$ 为站位，$\ell_m=x_{m+1}-x_m$，$N_g$ 条、$N_w$ 线。$L$ 是外电感，$C,G$ 按 (7)–(8) 取逆，$\sigma_{d,\mathrm{eff}}=\sigma_d+\omega\epsilon_0\epsilon''_r$。$Z,Y$ 为每米串联阻抗及并联导纳，$T,\gamma_i^2$ 为 $ZY$ 模态|分别核对 Ω/m、S/m、传播常数及 (12)–(13) 两端电流方向|
|pp.3–4 “principal material axes”|厚度 $t_g$，片阻抗 $Z_{s,\alpha}$ 按 (9)，标量核、主轴对齐。$J_x,J_y$ 为 A/m 的面电流，$\Phi,A_t$ 为标势和切向矢势，$j_{d,n}$ 向外，$\rho_s$ 为面电荷|正交脉冲磁耦合为零。检查 (16) 有无重复计入电荷|
|p.4 “tributary patch”|$p=(m,k)$，$s_p=y_{k+1}-y_k$，$\Delta x_m=(d_{l,m}+d_{r,m})/2$，缺邻居置零。$x_{c,m}$ 为形心，$L_y$ 用整个面元的双重平均，$N_y=M(N_g-1)$|完整网格各面元宽度和等于板长减缝宽。p.8 窗口算例另有截断|
|p.4 “from strip k+1 to strip k”|$K_y$ 每行在起点 +1、终点 −1。$Z_y$ 为内阻抗对角阵加 $j\omega L_y$，$Y_{y,n}=K_y^TZ_y^{-1}K_y$|$K_y\mathbf1=0$，$J_y=-I_y/\Delta x_m$，KCL 取 $K_y^TI_y$|
|p.4 “contact impedance”|每桥 $Z_{c,f}=R_{c,f}+j\omega L_{c,f}$，$w_f=\sum_{k\in\mathcal B_f}w_k$，长度 $g^{(q)}$。分布附加项 $\Delta Z_{c,k}^{\rm lon}$ 只进入 $Z$|分辨附加元件并联、整段两端口与直流片电阻|
|pp.4–5 “inward longitudinal span currents”|$I_L=I(0), I_R=-I(\ell)$。$V$ 汇集带条、导线和抽头，$I_{\rm src}$ 为诺顿源，$Y_{x,n}+Y_{y,n}+Y_{\rm term}$ 为整体导纳，臂、引脚电感、正电阻进入端接|由 $V'=-ZI$ 可独立求区间积分。电流后处理与求解方程分开|
|p.5 “loaded aggressor drive voltage”|$i_\nu=(e_\nu+V_{N_\nu}-V_{w,\nu})/(R_L+j\omega L_{\rm arm})$，$v_\nu=e_\nu-R_Li_\nu$，$v_c=(v_1+v_2)/2,\ v_d=v_2-v_1$。$H_{\rm oc}$ 分母为开路源电压|纯模、匹配下比值为同模传输除以 $1+S_{11}$，p.10 单端 S 参数另计|
|pp.5–6 “virtual seam”|均匀板全条桥接，零接触阻抗，缝宽趋零，合并两岸面元|比较相同自由度、相同支撑及相同节点顺序的矩阵|
|pp.5,8 “nonretarded 3-D surface PEEC”|R0 全 $P,L_x,L_y$。R1 局部化电容，R2 进一步局部化纵向电感，R3 解析跨段。R1gap 和 R4a–c 各自从 R0 出发|逐行列出唯一改变的算子及保留的近似。表 VI 的 vs. R0 列非相邻行之差|
|pp.6–11 “matched frequency”|$\eta=H_{\rm model}/H_{\rm ref}$，逐点绝对 dB 误差及折回相位误差。M4 减 M2，固定总面积。故障工况为开一座桥|比较同频率、端口、模态和激励。区分峰值、峰值增量和相对增幅|
|pp.12–13 “effective series resistance”|$T=20\log_{10}|S_{21}|$，$\Delta T_i=T_i-T_{\rm C1}$。$\Delta L_i$ 是模型与实测差分之差的低频中位数，$R_c$ 为每条搭接带有效电阻|用 (27) 正反代。$\Delta H$ 为 C2 减 C3 的 dB 差，逐频计算后再统计|

## Standing assumptions

|条件|出处与范围|所用步骤|
|---|---|---|
|正频率、正宽度、正电导，$L_x^{\rm lon}$ 实对称正定，电介质有效电导非负，$L_y$ 实对称，接触阻抗实部非负|pp.2–5，正几何尺寸有些为隐含|倒数、分支消元、功率不等式|
|跨段内参数恒定，串联矩阵非奇异、模态完备、远离非零半波极点|p.3，命题另要求有限导纳、全系统非奇异|跨段导纳、区间平均、虚缝|
|薄片、忽略片内位移电流、无横向延迟，短横臂对板互感略去|pp.3–4 明示|属于建模假设，非由正交性推出|
|分母非零，源外端口匹配，纯模|p.5 及 p.6，非零条件隐含|XT 与对数。非等载情形单列|
|两条等阻并联、匹配直通|pp.12–13 明示|仅 (27) 的等效估计。文中已说明接触、扩流、屏蔽旁路未分离|

## Degenerate and boundary cases

- $\omega=0$、非零半波极点以及奇异全系统不在命题内。$\gamma_i\ell\to0$ 用连续延拓，不能逐项代入 0/0。
- 无桥条端部缺少跨缝项。$g=0,Z_c=0$ 要按虚缝操作处理，不直接计算 $Z_c/g$。窗口网格不满足完整分割等式的前提。
- 未声明所有站均严格满足零净电流，也未定义“negligible”的观测量及容差。端口零电压、模型或参考传输零点时比值不可直接用。
- 物理缝宽 0.5 mm、2 mm 和命题的零宽极限分开。$R_c=0$ 未删除材料本身的片阻抗。

## Readings the paper leaves open

|原文|可选含义|就全文较自然的理解|
|---|---|---|
|“span-averaged”|积分平均或端点梯形平均|按给定公式实现后者，前者需验证|
|“recover”|附加项归一化或含分布并联导纳的整段增量|紧邻语境偏向附加项|
|“merging”|重新生成联合面元或仅合并节点|证明称恢复 $Z_y$，倾向于前者|
|“each of these approximations”|只指纵向和电容局部化，或包括前句横向延迟|需比对表 VI|
|“within 5%”|绝对峰值、增量或增幅的相对误差|图 7(c) 标注相对增幅|

## Found later in the run


- 反例检验补充（II.B.1）　全体导体同电位对参考的总电容与有负载的 CM 串扰是不同观测量。取无限远的极限系统时须处理公共电位自由度。
