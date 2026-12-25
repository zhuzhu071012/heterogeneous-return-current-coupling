# Counterexample Investigation: claim-2-3

**Mode**: adversarial  
**Outcome**: counterexample_found  
**Confidence**: high  
**Budget**: 5 minutes; stopped on budget: no

## Claim restated

**判定仅针对严格空间积分平均的读法。** 第 4–5 页式 (23) 后原文为 “The span-averaged longitudinal surface current density $J_{x,k}^{(m)}=(I_{L,k}^{(m)}-I_{R,k}^{(m)})/(2w_k)$ accounts for the inward sign of $I_{R,k}^{(m)}$, and $J_{y,p}=-I_{y,p}/\Delta x_m$ reflects the $-y$ branch orientation.” 原句没有写 exact。若作者定义两端点的离散平均，公式和方向均成立，只需说明它近似段内平均。此处审查的对象仅为 $J_x$。

## Preconditions

1. 均匀段内参数不变，$\ell,w_k,t_g,\omega,\sigma_x,\sigma_y>0$，主轴对齐，空气、无源介质，式 (6)–(11) 的薄片模型，导线无损。参考导体在 $(0,-100\,\mathrm m)$，$r_0=r_w$。
2. $L$ 实对称正定，$Z$ 可逆，模态完备，无半波极点。$I_L=I(0)$，$I_R=-I(\ell)$，按相量积分后才取模。
3. 四线检验采用式 (17)–(23) 的共享节点、实对称横向部分电感、正电阻、零附加接触阻抗、非奇异节点系统，按第 5 页的 CM 激励和负载。局部模态恒等式不依赖特定端接。没有假设每个截面净电流恒为零。

## Attack surfaces attempted

### Attack surface 1: 端点值能否替代空间积分

- **Source**: audit issue 1
- **Hypothesis**: 沿程电流有曲率，端点平均漏掉传播因子。
- **Outcome**: counterexample_found（严格积分读法）
- **Details**: 直接积分 $V'=-ZI$，得 $\bar J_{x,k}=[Z^{-1}(V_L-V_R)]_k/(\ell w_k)$。式 (12)–(13) 则给出 $(I_L-I_R)/2=(A-B)(V_L-V_R)/2$。对单模令 $z=\gamma\ell$，两式之比为 $\tfrac z2\coth(\tfrac z2)=1+z^2/12+O(z^4)$。多模时应先求矩阵方程，不能给各条电流统一乘一个标量。

### Attack surface 2: 无损极限、符号、近零和对称边界

- **Source**: independent
- **Hypothesis**: 误差可能仅由向内符号、半波极点或舍入造成。
- **Outcome**: no_counterexample（端点符号及梯形近似本身）
- **Details**: 两条贴邻等宽 60 mm 的 CFRP 板外伸段，奇模电感为 $\mu_0(2\ln2)/(2\pi)$，由式 (6) 两带自项和互项相减得到。检验频率 1 Hz、100 和 300 MHz，长度 2、12、99 mm，模态端压 $(1,0),(0,1),(1,1)$ V 共 27 组。换端时二者均反号，等端压时二者均为零。1 Hz、2 mm 复相对误差为 $5.66\times10^{-17}$，300 MHz、99 mm 为 3.278%。有限正片阻时 $\Re z,\Im z>0$，令 $a+jb=z/2$，比值虚部为 $(b\sinh 2a-a\sin 2b)/(\cosh 2a-\cos 2b)>0$，故差异严格非零。无损极限则有 $(\beta\ell/2)\cot(\beta\ell/2)$，属解析对照。

### Attack surface 3: 实际端接及对端口的影响

- **Source**: independent
- **Hypothesis**: 四线端接可能使差异消失，或重建差异可能传回串扰。
- **Outcome**: counterexample_found（仍有积分差异），no_counterexample（端口不变）
- **Details**: 下例有非零差异。式 (22)–(25) 和端口电压定义均未使用重建的 $J_x$，两种后处理前后的 CM NEXT 和 FEXT 复数比值相同。对第 5 页命题的功率积分也没有反例，因为该式直接使用沿程电流。

## Counterexamples found

### Counterexample 1

采用文中 S2 四线几何和自选粗网格，独立装配一个有源、带端接的算例。以下为反例参数，未复用原算例的求解结果。

|量|取值|
|---|---|
|$L_{\rm tot},W,t_g$|240、120、1.5 mm|
|$N_g,M$|7、6，条边界为 −60、−12.5、−7.5、−2.5、2.5、7.5、12.5、60 mm，站位为 0、20、119、121、220、240 mm|
|$\sigma_{\rm Al},\sigma_{\rm CFRP}$|24 MS/m、16.5 kS/m，桥为中央 5 mm 宽铝条|
|$y_w,h,r_w,r_a$|线位 −11.1、−8.9、8.9、11.1 mm，高 4 mm，半径 0.55、0.055 mm|
|$f,R_L,\mathbf e_{\rm CM}$|100 MHz，八个 50 Ω 负载，近端激励 $[0.5,0.5]^T$ V，其余为零|
|检验段|$x=20$ 至 119 mm，$y_k=-10$ mm，$w_k=5$ mm|

- **Paper's result**: $-0.383875533513+j0.431299342585$ A/m。
- **Correct result**: $-0.385258160018+j0.432862636110$ A/m。
- **Discrepancy**: 端点平均幅值偏低，复相对误差 0.360151%，相差 $+0.000648^\circ$。中央 2 mm 桥段复相对误差 0.00014673%。
- **What it breaks**: 严格积分平均等式。此例不能量化原网格图 4 或桥电流统计的误差，也不能推翻端口计算或命题 1。
- **Preconditions verified**: 对应 1–3，脚本采用正尺寸与电导，逐段做 Cholesky 分解并检查 $Z$ 可逆。每段片阻项为复标量乘实非负对角阵 $D$，$ZY$ 与单位阵及 $L^{-1/2}DL^{-1/2}$ 的线性组合相似，故模态完备。非零耗散模态不在极点，零耗散模态满足 $\omega\ell/c<\pi$。节点 LU 求解成功，KCL 残差与矩阵对称性残差均小于 $10^{-30}$。
- **Verification method**: 42 位工作精度。奇模以直接数值积分交叉核对闭式，四线以状态矩阵指数独立求向内电流，逐段反代状态方程。式 (19) 用 $H_{xxyy}=1/\sqrt{x^2+y^2}$ 的矩形端点差分求积分。
- **Script**: [claim-2-3-span.py](claim-2-3-span.py)，已运行通过。从项目根目录运行 `python -B proofreader-report/counterexamples/claim-2-3-span.py`。

|原文约定|代码处理|
|---|---|
|两端向内|状态右端代入 $-I_R$，式中用 $I_L-I_R$|
|极小电长度、相等端压|用 expm1 及高精度双曲函数求解析值。若积分为零，仅比较绝对值|
|缝、端点和抽头|缝段只保留中央条与四线，同板缺邻居距离置零，抽头接对应 5 mm 整条|
|不满足模型条件|正定性、极点、残差检查失败即停止，不把失败视作反例|

## Conclusion

端点梯形平均是可用的短段近似。明确写成 “We approximate the span average of the longitudinal surface current density by the trapezoidal rule” 即可保留原算法。若要严格平均，先解 $Zu=V_L-V_R$，再取 $u_k/(\ell w_k)$。

## Recommended next step

建议 defense 与 arbiter 裁决语义范围。若改用积分，核查图 4 及实际采用该重建量的统计，区分桥端电流、指定截面电流和段平均。

## Problems encountered

第 2–6 页原图与公式转录一致。原文没有给出图 4 的逐段复电压、完整站位及后处理脚本。上例取独立粗网格，不能据此复现或上界原图数值。脚本初次采用有限精度等值断言检查条宽时失败，改用高精度近等比较后通过。
