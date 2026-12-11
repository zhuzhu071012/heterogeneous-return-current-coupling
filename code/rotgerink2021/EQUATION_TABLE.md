# 公式、单位和实现映射

来源为 Rotgerink 2021 正式版。`I_n` 为单位阵，`J_n` 为全 1 矩阵。本文时间约定取 exp(jωt)，沿线电流始终正 z。变量替换仅为避免原文 `1_n`/`1'_n` 混淆。式 (13) 保留原印形式，不作静默修正。

**2026-11-11 来源补核：** 已精读用户提供的[9]全部6页。从其式(8)/(21)及绝缘下半空间条件得到 n₁=α；[9]的 m₁²=jωμ₁ 是源项系数，不能当衰减常数。已实现明确标注的 source-derived GI，并通过服务器上的代数、界面、极限与六频点积分检查；尚非全波验证，也未确认Rotgerink作者代码。详见[完整来源推导](WEDEPOHL1966_AUDIT.md)。

| 原式/印刷页 | 公式 | 单位、条件及代码 |
|---|---|---|
| (1),1232 | dV/dz=−ZI；dI/dz=−YV | V[V]、I[A]、z[m]；均匀横截面电报方程；`response`、`direct_expm_response` |
| (2),1232 | Z=R+jωL；Y=G+jωC | R/Z[Ω/m]、L[H/m]、G/Y[S/m]、C[F/m]；本例 G=0 |
| (3),1233 | γ_NE,DM=(U₂ᵀV₀)/(U₁ᵀV₀) | 无量纲复数；分母为实际主扰近端 DM 电压；`response: NEXT` |
| (4),1233 | U₁=(−1,1,0,0)ᵀ，U₂=(0,0,−1,1)ᵀ | DG 时尾部补 ng 个 0；线对正极方向与源保持一致 |
| (5),1234 | Y_S/L=diag(Y_N,Y_g)，Y_N=diag(Y_c,Y_v)，Y_k=R_d,k⁻¹[[1,−1],[−1,1]]；Y_g=(I_ng−J_ng/ng)/Rg | 集总导纳[S]；后一式与原文的对角/非对角写法完全相同；`terminations` |
| (6),1234 | Z=R_w+Z_g+jωL_w | 地内部阻抗中的虚部不能再放进 L_w 重复计入；原文 R_w=0 |
| (7),1234 | l_ii=μ₀/(2π) ln(d_i0²/(r_i r₀))；l_ij=μ₀/(2π) ln(d_i0 d_j0/(d_ij r₀))；C=μ₀ε₀ε_r L⁻¹ | 距离/半径[m]，均匀介质、细线对数近似、dummy 参考；`free_reference_lc` |
| (8),1234 | Z_g=z_g I_ng，z_g=r_g+jωl_g | 在完整矩阵中仅地导体块有该项，四根线上为0；`run_case` |
| (9),1234 | 见下方原式完整写法 | r_g[Ω/m]、l_g[H/m]；单层无歧义；`cylinder_z_kelvin`，等价 `cylinder_z` |
| (10),1234 | δ=1/sqrt(πfμ₀σ_gd)，σ_gd=4σ_g/π | δ[m]、f[Hz]、σ[S/m]；圆面积修正；不再额外乘填充率 |
| (11),1234 | l_ii=μ₀/(2π)ln(2h/r)；l_ij=μ₀/(4π)ln(1+4h²/d_ij²)；C=μ₀ε₀ε_r L⁻¹ | 同高四线、PEC 外部几何，h 以地上表面为基准；`pec_lc` |
| (12),1234 | [Z_g]_ij=(jωμ₀/π)∫₀^∞ cos[α(x_i−x_j)] exp[−α(h_i+h_j)]/(α+A) dα | α,A[m⁻¹]，积分无量纲，输出Ω/m；`gi_source.ground_impedance`，使用来源重建的A |
| (13),1234 | A=n₂[(n₁−n₂)+(n₁+n₂)e^(2t_g n₂)]/[(n₂−n₁)+(n₁+n₂)e^(2t_g n₂)]；n₁=sqrt(α²+jωμ₀)；n₂=sqrt(α²+jωμ₀σ_g) | **保留原印量纲问题**；来源重建在等μ、忽略位移电流、下方绝缘时用n₁=α；`gi_source.surface_decay`。不是作者勘误或全波验证 |
| (14),1234 | Y_S=Y_L=diag(Y_c,Y_v) | 两对只接各自差分负载，不连接四根线至理想地 |

式 (9) 的完整表达，令

\[
D(q)=\operatorname{bei}'(q)^2+\operatorname{ber}'(q)^2,\qquad q=\frac{\sqrt2 d_g}{2\delta},
\]
\[
r_g=\frac{2q}{\sigma_{gd}\pi t_g^2}\,
\frac{\operatorname{ber}(q)\operatorname{bei}'(q)-\operatorname{bei}(q)\operatorname{ber}'(q)}{D(q)},
\]
\[
l_g=\frac{4\mu_0}{8\pi q}\,
\frac{\operatorname{bei}(q)\operatorname{bei}'(q)+\operatorname{ber}(q)\operatorname{ber}'(q)}{D(q)}.
\]

`ber/bei` 是 Kelvin 函数，撇号对无量纲 q 求导。原式 rg 分母确为 tg²，单层 dg=tg；多层处理不能沿用未说明的 tg。μ₀[H/m]、ε₀[F/m]、εr 无量纲。

## 实现中的补充推导（不是新增原文编号）

**浮置星形端接。** 每根地导体经 Rg 接同一浮置节点 v_b；KCL 给 v_b=(Σv_i)/ng，所以 i_i=(v_i−v_b)/Rg，消去节点得 (I−J/ng)/Rg。该导纳行和为0、半正定，禁止为求逆而私加对地电阻。

**圆柱阻抗的等价表达。** 均匀圆柱、轴向电流、材料 σgd、μ₀：令 a=dg/2、k=sqrt(jωμ₀σgd)，轴对称扩散方程 E_z''+E_z'/ρ−k²E_z=0；中心有限解 E_z=A I₀(kρ)。积分 I=2πσgd A a I₁(ka)/k，表面纵向场除以总电流给

\[
z_g=\frac{k}{2\pi a\sigma_{gd}}\frac{I_0(ka)}{I_1(ka)}.
\]

这是对同一圆柱内部问题的 Bessel 表达，**不包括圆柱截面内非轴对称邻近效应**。`ive` 的缩放在比值中消去；量纲 Ω/m；低频趋于 1/(πa²σgd)+jωμ₀/(8π)。已在服务器与原式 Kelvin 表达比较，见报告。

**均匀线的终端导纳。** 由 (1) 得 V''=ZYV。令 ZY=S diag(γ²) S⁻¹，K=S diag(γ) S⁻¹。解两端给定电压的二阶边值问题：

\[
\begin{bmatrix}j_0\\j_L\end{bmatrix}=
\begin{bmatrix}A&B\\B&A\end{bmatrix}
\begin{bmatrix}V_0\\V_L\end{bmatrix},\quad
A=Z^{-1}K\coth(Kl),\quad B=-Z^{-1}K\operatorname{csch}(Kl).
\]

j₀=I(0)，jL=−I(l)，都是流入线段的端口电流。左 Norton 源 iN=(−Vs/Rd,Vs/Rd,0,…)ᵀ：加上 diag(YS,YL) 后求 V。函数乘法次序保留 Z⁻¹ 在左，不能假定 Z、Y 可交换。实现用 e^(−γl) 避免大双曲函数溢出。

另一路用状态转移 exp(l[[0,−Z],[−Y,0]])，右端条件 I(l)=YL VL；属于同一物理方程的实现交叉检查，**不是独立场验证**。当前完整 dummy 参考电压的交叉检查仍未过。

**数值均衡。** 将终端导纳做正交特征分解，在此基底对边界矩阵做对角尺度均衡。没有修改物理方程、Rg、源或负载。首次改善差分支路误差，但不据此取消原完整向量的失败记录，见 `REPORT.md`。

## GI 来源补核与后续限制

上述时间约定、介质角色、平方根支路、层边界与n₁定义已在[来源审计](WEDEPOHL1966_AUDIT.md)逐项说明。实现使用tanh稳定表达，保留原式(21)与直接界面求解作交叉检查。注意σg→0时单个绝对地阻抗有公共参考项发散，不能用人为积分下限掩盖。作者实际代码、有限尺寸三维物理验收及非均匀介质的位移电流扩展仍未完成。
