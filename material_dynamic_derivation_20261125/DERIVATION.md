# 材料与全长动态耦合的一致推导

2026-11-25。采用时间因子 \(e^{+j\omega t}\)。这是从Maxwell方程重建的理论方案，不是已完成验证的新算法，也不宣称文献首创。旧四板结果和代码均保持不变。

**结论先行：** 对有限AA/CC/AC/CA板，完整母模型必须让线电流与材料板电流联立；材料由本构关系进入求解矩阵，迟滞由同一个自由空间Green核进入全部自耦与互耦。均匀无限板可把材料自由度解析消去，得到全动态层状Green核；项目现有GI是该核在特定准静态/纵向不变条件下的分布阻抗极限。不能把已求解的MTL端口阻抗差替代这个算子消元。

## 1. 几何、未知量与假设

线束沿 \(x\)，板顶面 \(z=0\)，厚度 \(t\)，横向为 \(y\)。有限板占据 \(V_p=V_A\cup V_C\)。项目中板长240mm、宽120mm，主线200mm、线高4mm，八个50Ω实际加载臂和四根共同点接地线全部保留。

先推导非磁性、线性、局域本构介质：\(\mu=\mu_0\)，允许 \(\boldsymbol\sigma(\mathbf r,\omega)\)、\(\boldsymbol\varepsilon(\mathbf r,\omega)\) 为张量。标量 \(\sigma_C=16500\,\mathrm{S/m}\) 只是当前各向同性对照；不能代替真实CFRP铺层表征。假定 \(\omega>0\)，材料参数无源且与当前频段相容。

为清楚建立母方程，先把线和板都看作有限电导率、有限截面的三维导体，再讨论主线PEC极限和细线降维。材料区域以外是自由空间。所有导电接触首先按实际相连几何建立；理想点接触不是无需处理的普通线源。

定义相对于背景的导纳率差

\[
\boldsymbol\chi(\mathbf r,\omega)
=\boldsymbol\sigma(\mathbf r,\omega)
+j\omega[\boldsymbol\varepsilon(\mathbf r,\omega)-\varepsilon_0\mathbf I],
\qquad [\chi]=\mathrm{S/m}.
\tag{1}
\]

极化—导电等效电流为

\[
\mathbf J=\boldsymbol\chi\mathbf E.
\tag{2}
\]

在 \(\varepsilon=\varepsilon_0\) 且无频散的良导体对照中，\(\chi=\sigma\)，故 \(\mathbf J\) 就是导电电流。若含介电对比，式(2)是等效电流，不能把它在任意截面的积分自动等同于VNA端口导电电流；实际源隙仍由独立端口流量泛函定义。

## 2. 同一个迟滞算子同时作用于线和板

背景波数和标量Green函数取

\[
k_0=\omega\sqrt{\mu_0\varepsilon_0},\qquad
g_0(\mathbf r,\mathbf r')
=\frac{e^{-jk_0|\mathbf r-\mathbf r'|}}{4\pi|\mathbf r-\mathbf r'|},
\quad (\nabla^2+k_0^2)g_0=-\delta.
\tag{3}
\]

对按零延拓并包含边界电荷的总等效电流，连续性方程为

\[
\nabla\cdot\mathbf J+j\omega\rho=0,
\qquad \rho=-\frac{\nabla\cdot\mathbf J}{j\omega}.
\tag{4}
\]

矢势、标势及散射电场：

\[
\mathbf A=\mu_0\int g_0\mathbf J\,dV',\qquad
\phi=-\frac{1}{j\omega\varepsilon_0}\int g_0\nabla'\cdot\mathbf J\,dV',
\tag{5}
\]

\[
\mathbf E_s=-j\omega\mathbf A-\nabla\phi
=-j\omega\mu_0\int g_0\mathbf J\,dV'
+\frac{1}{j\omega\varepsilon_0}\nabla\int g_0\nabla'\cdot\mathbf J\,dV'.
\tag{6}
\]

定义电流的反应算子 \(\mathcal T_0=-\mathbf E_s\)：

\[
\boxed{\mathcal T_0[\mathbf J]
=j\omega\mu_0\int g_0\mathbf J\,dV'
-\frac{1}{j\omega\varepsilon_0}\nabla\int g_0\nabla'\cdot\mathbf J\,dV'.}
\tag{7}
\]

令 \(\mathbf E_{\rm imp}\) 为独立外激励，\(\mathbf E=\mathbf E_{\rm imp}+\mathbf E_s\)，式(2)立即给出

\[
\boxed{\boldsymbol\chi^{-1}\mathbf J+\mathcal T_0[\mathbf J]=\mathbf E_{\rm imp}.}
\tag{8}
\]

这里的材料与动态场从一开始就在同一方程内。\(\mathcal T_0\) 包含电、磁两部分及所有位置之间的 \(e^{-jk_0R}\)；不是给互感单独乘传播时延。式(8)按弱式/分布式理解，自项不能用忽略奇异积分的点配点代替。[1,2]

PEC线可视为其内部电场趋零的极限，随后用表面电流或细线电流基降维。数值上对固定粗体网格直接令 \(\sigma\to\infty\)，并不自动解决趋肤层或PEC表面电流的分辨问题。

## 3. Galerkin离散：材料到底加到哪里

采用实的、跨接头相容的电流基函数 \(\mathbf f_a\)，写

\[
\mathbf J(\mathbf r)=\sum_a c_a\mathbf f_a(\mathbf r),
\qquad d_a=\nabla\cdot\mathbf f_a.
\tag{9}
\]

可按系数 \(c_a\) 的单位为A归一化，此时体基 \([f_a]=\mathrm{m^{-2}}\)。分部积分并保留全部表面/端点电荷，得到

\[
K_{ab}=j\omega\mu_0\iint
\mathbf f_a(\mathbf r)\cdot\mathbf f_b(\mathbf r')g_0\,dVdV'
+\frac{1}{j\omega\varepsilon_0}\iint d_a(\mathbf r)d_b(\mathbf r')g_0\,dVdV',
\tag{10}
\]

\[
\boxed{M_{ab}=\int_{V_A\cup V_C\cup V_w}
\mathbf f_a\cdot\boldsymbol\chi^{-1}\mathbf f_b\,dV,\qquad
\mathbf A=\mathbf K+\mathbf M.}
\tag{11}
\]

\(K,M,A\) 都是Ω。对 \(\varepsilon=\varepsilon_0\)、分区标量电导率，板材料项简化为

\[
M^{(p)}_{ab}
=\frac{1}{\sigma_A}\int_{V_A}\mathbf f_a\cdot\mathbf f_b\,dV
+\frac{1}{\sigma_C}\int_{V_C}\mathbf f_a\cdot\mathbf f_b\,dV.
\tag{12}
\]

趋肤与邻近效应由 \(K+M\) 解出的三维电流形成；如果用充分分辨的体电流式(11)，不得再重复叠加另一份地内阻抗。改用表面阻抗或DG内部阻抗后，则必须重新定义对应外部场和内部场的分工，不能把两种离散叠在一起。

对CFRP张量，必须使用 \(\boldsymbol\chi_C^{-1}\)，不是给标量电导率乘一个方向修正系数。基函数及接触处理未完成前，式(11)只是可离散的母方程，不是现有代码已有能力。

## 4. AA/CC/AC/CA、材料接缝与线—板接触

有限拼接板的材料分区为

\[
\sigma(x)=\begin{cases}\sigma_L,&x<x_s,\\\sigma_R,&x>x_s.\end{cases}
\tag{13}
\]

AA、CC、AC、CA只改变式(12)中两侧材料与分区，不改变全局传播核和实际接触几何。\(K_{AC}\) 的跨区域场耦合必须保留；不能把左半板、右半板分别当作无限均匀板，再按源点材料给镜像反射系数。

对于无接触阻抗的真实材料内部界面，切向E、H连续，且总电流 \(\mathbf J_c+j\omega\mathbf D\) 的法向分量连续。导电电流可通过界面电荷的时间变化发生跳变，不能在含介电对比时误加“导电电流法向必须处处相等”的额外约束。体本构与电荷连续性应共同满足这些条件；接触缝隙或接触电阻需由独立几何/参数另行给出，不能为吻合端口曲线虚构。

当前结构的四根竖直导线确实把电流注入板面。必须满足线端电流与板内电流的局部连续性。若降到表面电流 \(\mathbf J_s\)，有限接触片上可写

\[
\nabla_s\cdot\mathbf J_s+j\omega\rho_s
=\sum_\eta I_\eta p_\eta(\mathbf r_s),
\qquad \int_{S_\eta}p_\eta\,dS=1.
\tag{14}
\]

\(p_\eta\) 的支撑和形状要由接触半径/连接几何及离散决定，不能作为可调拟合轮廓。完整三维接头以真实体电流连续性为准；式(14)是其降维表达。

**仅把一个独立线MoM矩阵和一个独立板矩阵拼成两块，若没有相容的接头基函数或节点—电荷约束，仍然漏掉了直接接地。** 人为划分的同材网格面应保持离散相容性；真实异质界面则要允许由电荷方程决定的法向等效电流跳变，并在分布散度中保留其面电荷。不能把接头相容性误写成所有真实界面上J法向强制连续，也不能丢弃外表面或间隙边缘电荷。

相容离散可按线及接头自由度 \(\mathbf c_w\)、板内部自由度 \(\mathbf c_p\) 分块。某些接头基横跨线和板，因此其材料积分可能分布到多个块；以下 \(A_{ww},A_{wp},A_{pw},A_{pp}\) 指完整组装后的块，不假定所有材料项只在 \(pp\) 对角块。

## 5. 保留全长线电流，先联立、后缩减、最后加载

线电流采用与现有代码相近的全长基，例如

\[
I_i(x)=\sum_m c_{im}\varphi_{im}(x),\qquad
\varphi_{im}\in\{\text{端点基},\sin(m\pi x/\ell_i),\ldots\}.
\tag{15}
\]

所有主线、水平加载臂、竖直接地线与接头都进入同一总电流空间。细线约化、自作用半径核以及接头电流展开属于数值近似，需分别收敛；\(k_0a\ll1\) 本身不保证近接触场已经准确。

令实矩阵 \(P\in\mathbb R^{N_w\times8}\) 取出八个源隙端口电流，\(\mathbf i_p=P^T\mathbf c_w\)。该定义要求源隙基归一化正确，电压源的离散激励由虚功一致性为 \(P\mathbf e\)。八个50Ω加载为 \(R=50I_8\)，则

\[
\boxed{
\begin{bmatrix}
A_{ww}+PRP^T&A_{wp}\\
A_{pw}&A_{pp}
\end{bmatrix}
\begin{bmatrix}\mathbf c_w\\\mathbf c_p\end{bmatrix}
=\begin{bmatrix}P\mathbf e\\0\end{bmatrix}.}
\tag{16}
\]

式(16)是有限拼接板实际应求解的母系统。没有附加 \(Z_{\rm MTL,material}-Z_{\rm MTL,PEC}\)。全部材料与动态耦合在同一频率点共同决定电流。

若板块在相关约束子空间可逆，消去板电流：

\[
\mathbf c_p=-A_{pp}^{-1}A_{pw}\mathbf c_w,
\qquad
\boxed{A_{\rm eff}=A_{ww}-A_{wp}A_{pp}^{-1}A_{pw}.}
\tag{17}
\]

\[
\boxed{[A_{\rm eff}+PRP^T]\mathbf c_w=P\mathbf e.}
\tag{18}
\]

\(A_{\rm eff}\) 含材料相关的全长自耦与互耦。式(17)是**同一个联立场系统的精确块消元**；它与不同模型的已求解端口阻抗相减相加不是同一操作。近奇异处不应显式求逆；保留式(16)或做带约束的分解/迭代求解。

若还要输出裸端口阻抗，可在相应逆存在时写

\[
Y_p=P^T A_{\rm eff}^{-1}P,\qquad Z_p=Y_p^{-1}.
\tag{19}
\]

实践中不必经过式(19)的无载端口极点，直接求解带50Ω负载的式(16)/(18)更稳妥。

端口加载隙电压与原工程定义一致：

\[
\mathbf v_p=\mathbf e-R\mathbf i_p,
\qquad
\mathbf e_{CM}=(0.5,0.5,0,\ldots)^T,
\quad \mathbf e_{DM}=(-0.5,0.5,0,\ldots)^T.
\tag{20}
\]

\[
H_{N,c}=\frac{v_5+v_6}{v_1+v_2},\quad
H_{F,c}=\frac{v_7+v_8}{v_1+v_2},\quad
H_{N,d}=\frac{v_6-v_5}{v_2-v_1},\quad
H_{F,d}=\frac{v_8-v_7}{v_2-v_1}.
\tag{21}
\]

端部几何已显式进入 \(K\)，因此不能再把旧端部L网络重复加一次。

## 6. 均匀无限板：把材料解析消入全动态Green核

这一节只适用于沿 \(x,y\) 平移不变的均匀无限层：上层0为空气，层1为厚 \(t\) 的材料板，下层2为空气。它是理论核对与均匀板基准，不能直接代表有限AC/CA。

用二维Fourier约定

\[
\widehat F(\mathbf k_t,z)=\int_{\mathbb R^2}F(\boldsymbol\rho,z)e^{-j\mathbf k_t\cdot\boldsymbol\rho}\,d^2\rho,
\quad
F=\int\frac{d^2k_t}{(2\pi)^2}\widehat F e^{j\mathbf k_t\cdot\boldsymbol\rho}.
\tag{22}
\]

设 \(\kappa_\ell=\sigma_\ell+j\omega\varepsilon_\ell\) 是各层**总**导纳率，区别于式(1)的背景差 \(\chi\)。标量各向同性层内的垂向衰减为

\[
q_\ell=\sqrt{k_t^2+j\omega\mu_\ell\kappa_\ell}
=\sqrt{k_t^2-\omega^2\mu_\ell\varepsilon_\ell+j\omega\mu_\ell\sigma_\ell}.
\tag{23}
\]

选择被动外辐射支：\(\Re q_\ell\ge0\)；无损传播区采用 \(q_0=+j\sqrt{k_0^2-k_t^2}\)，使向上波为 \(e^{-q_0z}=e^{-jk_zz}\)。不能直接沿用 \(e^{-j\omega t}\) 文献的根支与符号。[2,3]

对于以切向E为振幅的TE/TM模态，定义

\[
Y_\ell^{TE}=\frac{q_\ell}{j\omega\mu_\ell},\qquad
Y_\ell^{TM}=\frac{\kappa_\ell}{q_\ell}.
\tag{24}
\]

由板内上/下行波在 \(z=0,-t\) 的切向E/H连续性消元，顶面的输入导纳为

\[
\boxed{Y_{in}^p=Y_1^p
\frac{Y_2^p+Y_1^p\tanh(q_1t)}{Y_1^p+Y_2^p\tanh(q_1t)},\qquad p=TE,TM.}
\tag{25}
\]

切向电场反射系数为

\[
\boxed{r_p=\frac{Y_0^p-Y_{in}^p}{Y_0^p+Y_{in}^p}.}
\tag{26}
\]

这里TE和TM都采用“同一切向方向的E振幅”，所以PEC极限均为 \(r_p=-1\)。如果改用随传播方向翻转的标准TM极化单位向量，常见的 \(r_p\) 符号会不同；必须连同极化向量一起变换，不能混用。

令

\[
\mathbf t=\mathbf k_t/k_t,\quad\mathbf s=\hat{\mathbf z}\times\mathbf t,
\quad\mathbf e_\pm=\mathbf t\pm\frac{jk_t}{q_0}\hat{\mathbf z}.
\tag{27}
\]

对严格位于板上方的源与观察点 \(z,z'>0\)，反应算子的反射谱核为

\[
\boxed{\widehat{\mathcal K}^{R}(\mathbf k_t;z,z')
=e^{-q_0(z+z')}
\left[
\frac{j\omega\mu_0}{2q_0}r_{TE}\,\mathbf s\mathbf s^T
+\frac{q_0}{2\kappa_0}r_{TM}\,\mathbf e_+\mathbf e_-^T
\right].}
\tag{28}
\]

这里 \(\kappa_0=j\omega\varepsilon_0\)，\(k_t=0\) 时极化基按连续极限理解。\(q_0=0\) 的掠射点按辐射极限/Sommerfeld积分解释，不能在谱网格上直接除零。

完整反射核由

\[
\mathcal K^R(\mathbf r,\mathbf r')
=\int\frac{d^2k_t}{(2\pi)^2}
e^{j\mathbf k_t\cdot(\boldsymbol\rho-\boldsymbol\rho')}
\widehat{\mathcal K}^R(\mathbf k_t;z,z')
\tag{29}
\]

得到；自由空间直达核为 \(\mathcal K^0=j\omega\mu_0(\mathbf I+\nabla\nabla/k_0^2)g_0\)，其分布自项按式(10)弱式处理。所有线段之间统一使用 \(\mathcal K^0+\mathcal K^R\) 做Galerkin积分，再施加端接。这样材料在每个源—观察对的算子内，纵向传播相位、垂直/水平电流耦合都保留。

式(28)只给各向同性分层介质。一般旋转各向异性CFRP需要矩阵型谱传播/反射算子，TE/TM可能耦合；不能把 \(\sigma\) 简单替换成一个张量后沿用两个标量反射系数。

**接地限制：** 式(28)假定源在上半空间内部。当前竖直线端恰在材料表面、并向材料注入导电电流，必须另建立相容的接触源/接头方程或从有限几何接触极限推导。仅将 \(z'=0\) 代入外部线源核就宣布接地已解决是不充分的。因此本节的解析层状核可以用于无接触耦合基准，以及配有明确注入模型的均匀板；当前有限板直接接地首先由式(8)–(18)统一处理。

## 7. 原GI如何由上述全动态核退化出来

取水平直线沿 \(x\)，横向坐标 \(y_i\)、高度 \(h_i\)。先讨论用于提取局部分布参数的无限均匀线：纵向不变，故 \(k_x=0\)。电流沿x而谱横向沿y，这个分量属于TE。

再采用原GI的外部横截面准静态近似，忽略空气传播项及提取时的位移电流：

\[
q_0=q_2=\alpha=|k_y|,\qquad
q_1=\sqrt{\alpha^2+j\omega\mu_0\sigma_g}.
\tag{30}
\]

由式(25)，定义 \(A=j\omega\mu_0Y_{in}^{TE}\)，得到

\[
A=q_1\frac{\alpha+q_1\tanh(q_1t)}{q_1+\alpha\tanh(q_1t)},
\qquad r_{TE}=\frac{\alpha-A}{\alpha+A}.
\tag{31}
\]

PEC反射是−1，因此**在相同未加载场算子上**，材料相对PEC的TE谱差为

\[
\Delta\widehat{\mathcal K}_{xx}
=\frac{j\omega\mu_0}{2\alpha}(r_{TE}+1)e^{-\alpha(h_i+h_j)}
=\frac{j\omega\mu_0}{\alpha+A}e^{-\alpha(h_i+h_j)}.
\tag{32}
\]

对横向谱逆变换，利用偶对称：

\[
\boxed{[Z'_g]_{ij}
=\frac{j\omega\mu_0}{\pi}\int_0^\infty
\frac{\cos[\alpha(y_i-y_j)]e^{-\alpha(h_i+h_j)}}{\alpha+A(\alpha,\omega)}\,d\alpha.}
\tag{33}
\]

这正是本项目有来源重建GI核的结构：前因子Ω/m，积分无量纲；它在求解电报方程**之前**进入 \(Z'=j\omega L_{PEC}+Z'_g\)。本节建立的是结构与极限关系，不声称核实Rotgerink作者程序，也不将原印式(13)的量纲疑点当作官方勘误。[4,5]

对有限长电流，不能令所有谱分量 \(k_x=0\)。沿线保持Fourier变量 \(\beta=k_x\) 后，可定义非局部分布反应

\[
\widehat Z_{ij}(\beta,\omega)
=\int_{-\infty}^{\infty}\frac{dk_y}{2\pi}
e^{jk_y(y_i-y_j)}\,
\hat{\mathbf x}^T\widehat{\mathcal K}(\beta,k_y;h_i,h_j)\hat{\mathbf x},
\tag{34}
\]

\[
\mathcal E_i(x)=\sum_j\int\mathcal Z_{ij}(x-x';\omega)I_j(x')\,dx'.
\tag{35}
\]

\([\widehat Z]=\Omega/\mathrm m\)、\([\mathcal Z]=\Omega/\mathrm m^2\)，\(\mathcal E\) 为沿线反应电场V/m，不自动等同于完整电报方程中的独立电压未知量。式(34)含 \(\beta\)、TE/TM及全动态项；式(33)只保留特定的局部提取极限。再结合准TEM电压/电荷约化才恢复普通MTL，不能只把 \(Z'_g\) 外乘传播时延。

这说明“同时保留材料与全长动态”的一致推广是**材料相关的非局部算子**，不是现成局部GI与另一个端口模型的事后相加。

## 8. 与旧端口增量的根本差别、重复计数

同一个材料Green算子可以恒等重写成

\[
\mathcal K_{mat}=\mathcal K_{PEC}
+(\mathcal K_{mat}-\mathcal K_{PEC}).
\tag{36}
\]

若两个核来自相同Maxwell问题、相同电流空间，且在求解之前组装，式(36)完全合法。使用PEC作计算参考本身不是错误；错误风险在于将不同约化模型求解后的端口阻抗差当作这个核差。

一般而言，Schur消元映射 \(\mathscr S\) 不满足

\[
\mathscr S(A+\Delta A)=\mathscr S(A)+\mathscr S(\Delta A).
\tag{37}
\]

这个非线性可以用一个2×2例子直接看出。令 \(A=\left[\begin{smallmatrix}a&b\\b&c\end{smallmatrix}\right]\)、\(\Delta A=\left[\begin{smallmatrix}u&v\\v&w\end{smallmatrix}\right]\)，则在各分母非零时

\[
\mathscr S(A+\Delta A)-\mathscr S(A)-\mathscr S(\Delta A)
=\frac{(bw-cv)^2}{cw(c+w)},
\tag{37a}
\]

一般不为零。因此“两个模型各自都正确”也不能推出其端口增量相加正确，更不能由PEC部分通过验证推出CFRP部分准确。新式(16)是在共同电流未知量上先加材料、后求解和消元。

现有动态PEC代码已经含无限平面镜像。若选择有限板显式电流式(16)，必须把该镜像项移除，仅复用自由空间直达场构造、线基展开和积分技术，否则同一板的场响应被镜像与显式板电流计算两次。同理，显式端部几何不再外加旧端部L；充分分辨的材料体积分不再加原GI/DG内阻抗。

## 9. 必须通过的物理与代数极限

1. **PEC极限。** 均匀无限层 \(\sigma\to\infty\) 给 \(r_{TE}=r_{TM}=-1\)，恢复电流镜像：水平反号、竖直同号。有限板则恢复有限PEC板，不应强制恢复无限镜像平面。连续理论极限和固定粗网格极限要分开验证。
2. **无材料对比极限。** \(\chi\to0\) 时该区等效电流应趋零；应移除无对比区自由度或用等价稳定式，不能直接数值求 \(\chi^{-1}\)。分层板与空气完全相同时 \(r_p=0\)，恢复自由空间直达核。
3. **GI极限。** 依次取纵向不变、外部准静态、等μ、上下空气，核差应给式(33)，不能凭端口曲线相似代替核极限。
4. **虚拟分割。** 令左右材料相同且接头连续，AA/CC的分区不应产生额外界面项。真实拼缝几何或接触阻抗不在这个恒等控制内。
5. **互易。** 若 \(\sigma^T=\sigma\)、\(\varepsilon^T=\varepsilon\)，且采用相容的相同测试/展开基，\(A^T=A\)，相同端口约定下网络互易。不能用后处理对称化掩盖组装错误。
6. **功率。** 对正确处理奇异项、辐射条件与材料无源性的离散，\(\tfrac12\Re(\mathbf c^H A\mathbf c)=P_{rad}+P_{mat}\ge0\)。当 \(\varepsilon\) 无介电损耗、\(\sigma\) 实对称时，\(P_{mat}=\tfrac12\int\mathbf E^H\sigma\mathbf E\,dV\)。负特征值不能裁剪后宣布物理正确。
7. **连接连续性。** 每个实际线—板接头应检查流入/流出电流与局部电荷变化；只看端口S无增益不够。

这些是验收条件，不是本次已经通过的新全波数值结果。低频 \(1/\omega\) 电荷项需采用电流—电荷增广、环树分解或其他一致稳定化；不能加入任意泄漏电阻来隐藏条件数。另须注意，局部GI式(33)在 \(\sigma\to0\) 时绝对地参考项可能发散；这不否定完整自由空间场模型，而是说明不能把局部GI地参考公式无条件推到“没有地”的极限。不得用调整积分下限消除这一问题。

## 10. 厚度近似和计算效率

最稳妥的母模型是保留材料厚度与接头体电流，但高导电铝的趋肤层会使直接体离散昂贵。可选体—表面耦合、内部导纳算子、双面薄层边界或独立验证的电流降阶。当前FEKO的SK导电板也是特定薄层表示，新实现与其比较时必须先匹配材料和薄层假设；完整体Maxwell解与某个SK离散不必逐点完全一致。

单个 \(1/(\sigma t)\) 电阻片仅描述厚度方向近乎均匀电流的低阶近似，不能覆盖整个1MHz–2.5GHz。将低频穿透和高频趋肤统一起来的双面一维内部边界可写

\[
\begin{bmatrix}E_t^+\\E_t^-\end{bmatrix}
=\eta_c\begin{bmatrix}\coth(\gamma t)&\operatorname{csch}(\gamma t)\\
\operatorname{csch}(\gamma t)&\coth(\gamma t)\end{bmatrix}
\begin{bmatrix}J_s^+\\J_s^-\end{bmatrix},\quad
\gamma=\sqrt{j\omega\mu\kappa},\quad\eta_c=\frac{j\omega\mu}{\gamma}.
\tag{38}
\]

其中两面用同一切向坐标，\(J_s^\pm=n_\pm\times H_\pm\)，\(n_+=+\hat z,n_-=-\hat z\)。式(38)是忽略板内横向变化的局部一维Dirichlet/Neumann映射，**不是有限接缝、边缘或点接触的完整边界方程**。它必须与正确外部电/磁等效流边界算子一致耦合，不能随意加到纯电流自由空间EFIE并声称已严格处理穿透。若采用式(28)的全谱内部导纳，\(k_t\)依赖已经更完整，不能再重复叠加式(38)。

降阶的一种可审查写法是 \(\mathbf c_p\approx U_p\mathbf a\)、\(\mathbf c_w\approx U_w\mathbf b\)。由同一母矩阵作合同投影：

\[
A_r=U^T A U,\qquad U=\operatorname{diag}(U_w,U_p),
\tag{39}
\]

并在降阶空间保留接头连续性与源隙端口泛函。实的合同投影可保留互易性，并在精确积分及母系统无源的条件下保留Hermitian功率非负性；基可以由物理模态/本系统快照产生，不能由调FEKO端口曲线产生。复基需区分共轭Galerkin投影和互易坐标，不可机械用转置。

设线未知量 \(N_w\)、板未知量 \(N_p\)。直接稠密装配/存储约 \(O((N_w+N_p)^2)\)，直接分解约 \(O((N_w+N_p)^3)\)。将板压缩为r维后，消元部分约为 \(O(r^3+r^2N_w+rN_w^2)\)，还需线求解 \(O(N_w^3)\) 与核装配成本。初次板模态/内部导纳提取可能昂贵，跨几何和材料复用范围必须单独验证。

因此：该方案有成为快速专用积分方程/场—线降阶模型的可能，但**没有推导保证它自动保留原局部MTL的速度优势**。若保留完整板离散，它实质上已接近专用全波MoM；若要保留MTL规模，必须通过截面/纵向/板模态降阶证明精度与成本，而不是更换名称。

## 11. 与当前代码衔接的实施顺序

1. 冻结旧混合结果，保留作对照，不再把其端口增量当作新母方程。
2. 从现有wire_reaction提取自由空间直达核、主线/端部基和源隙映射，显式板路线删除PEC镜像。
3. 建立有限PEC板与四个实际线—板接触的相容离散，先验证接头电流与端口幅相；这是新系统的PEC验收，不直接继承旧无限平面验收。
4. 在同一板空间加入式(11)材料项，验证均匀CFRP；另以非接触无限板核验证TE/TM、PEC和GI极限，避免把接头误差混到谱核上。
5. 最后分区AA/CC/AC/CA，做相同材料虚拟分割、界面/接触拓扑、板面电流与网格检查。
6. 完成物理验收后再做低秩/模态压缩，计入首次提取与全部复用成本。

本次只推导并进行符号恒等核查，没有实现这些新物理解算，也没有消除旧GI突起或重新计算四板曲线。层状核、VIE、Schur补和合同投影都是已有方法构件；论文创新仍需针对接触/拼缝、降阶与可复用性给出独立证据。

## 12. 来源与推导归属

以下只作为基本理论和原GI关系的来源，本文统一了本项目的 \(e^{+j\omega t}\)、坐标和端口定义；并非逐字复现某一论文。

1. NIST / E. Marx, *Integral Equations for Transient Electromagnetic Fields*, Technical Note 1157：[原始报告](https://nvlpubs.nist.gov/nistpubs/Legacy/TN/nbstechnicalnote1157.pdf)。Maxwell势、迟滞积分与导体积分方程的来源。本文式(7)–(12)由本项目时间约定重新推导，不引用其瞬态结果充当当前数值验证。
2. W. Zhang, B. Wang, W. Cai, *A Matrix Basis Formulation for the Dyadic Green’s Functions of Maxwell’s Equations in Layered Media*：[作者稿](https://bpb-us-w2.wpmucdn.com/people.smu.edu/dist/e/573/files/2022/06/Maxwell_GF_accepted.pdf)，[正式DOI](https://doi.org/10.1137/21M1429102)。支持层状Maxwell核的TE/TM分解；作者采用e^(−iωt)，不能照搬传播符号。
3. K. Sarabandi, *Dyadic Green’s Function for Stratified Media*, University of Michigan课程讲义：[原始讲义](https://www.eecs.umich.edu/courses/eecs730/lect/DGFStratM_W09_port%20(3).pdf)。层内上/下行波及界面消元思路。本文反射系数专指共同切向E坐标下的系数。
4. J. L. Rotgerink, R. Serra, F. Leferink, *Multiconductor Transmission Line Modeling of Crosstalk Between Cables in the Presence of Composite Ground Planes*, IEEE T-EMC 63(4),1231–1239,2021：[正式作者库PDF](https://pure.tue.nl/ws/portalfiles/portal/182519725/Multiconductor_Transmission_Line_Modeling_of_Crosstalk_Between_Cables_in_the_Presence_of_Composite_Ground_Planes.pdf)，[DOI](https://doi.org/10.1109/TEMC.2020.3040689)。式(12)的分布地阻抗结构；本文不声称原作者式(13)/代码已核实。
5. L. M. Wedepohl, R. G. Wasley, *Wave Propagation in Multiconductor Overhead Lines: Calculation of Series Impedance for Multilayer Earth*, Proc. IEE 113(4),627–632,1966：[本地原文](../Reference/wedepohl1966.pdf)，[既有项目来源审计](../code/rotgerink2021/WEDEPOHL1966_AUDIT.md)。有限层输入导数及等μ、绝缘下半空间的来源重建。

数值求解与理论的界线：symbolic_checks.py仅核查有限个代数恒等式，结果见symbolic_checks.json。它不验证空间奇异积分、Sommerfeld求积、接头基函数、材料实验参数或新模型的全波精度。
