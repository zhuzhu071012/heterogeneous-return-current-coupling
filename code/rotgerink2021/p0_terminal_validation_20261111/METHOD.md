# 保留全状态的浮置端接数值表示

本页是从均匀电报方程出发的自行补充数值推导，不是 Rotgerink 原文的新物理公式。采用 exp(+jωt)，所有 I 沿 +z，端口注入电流为 j0=I0、jL=−IL。

`dV/dz=−ZI, dI/dz=−YV`，故 `V''=ZY V`。定义 `K²=ZY`，通过矩阵函数理解下式，不能随意交换 Z、Y、K 的乘积顺序：

\[
\begin{bmatrix}I_0\\-I_L\end{bmatrix}=
\begin{bmatrix}A&B\\B&A\end{bmatrix}
\begin{bmatrix}V_0\\V_L\end{bmatrix},\quad
A=Z^{-1}K\coth(Kl),\quad B=-Z^{-1}K\operatorname{csch}(Kl).
\]

两端负载相同为 Yt，源 Norton 向量 s 仅加左端：`I0+Yt V0=s`，`IL−Yt VL=0`。令 `Ve=(V0+VL)/2`、`Vo=(V0−VL)/2`，相加/相减即

\[
(Y_e+Y_t)V_e=s/2,\qquad (Y_o+Y_t)V_o=s/2,
\]
\[
Y_e=Z^{-1}K\tanh(Kl/2),\qquad
Y_o=Z^{-1}K\coth(Kl/2).
\]

这里直接评价 tanh/coth，避免先得到大 A、B 后相减得到小的 A+B。恢复 `V0=Ve+Vo, VL=Ve−Vo, I0=YeVe+YoVo, IL=−YeVe+YoVo`，没有消除任何电压坐标。Z 是 Ω/m、K 是 m⁻¹，Ye/Yo 是 S。

独立中点指数实现使用状态 `[V;Zref I]`，`Zref=100 Ω` 仅是可逆数值单位缩放：

\[
P=\exp\!\left[\begin{pmatrix}0&Z/Z_{ref}\\Z_{ref}Y&0\end{pmatrix}l/2\right].
\]

偶端电压对应中点电流为零；奇端电压对应中点电压为零。分别以中点非零状态作为未知量，由 `I0+YtV0=s/2` 求解。两种分解相加恢复完整场线状态。这是同一边值问题的独立数值实现，不是独立 Maxwell 验证。

星形 Rg 的中心节点 `vc=(1/ng)sum(vg)`，因此 `ig=(vg−vc 1)/Rg`。以第一列 `1/sqrt(ng)`、其余 Helmert 正交列构成 Qg，有 `QgᵀYgQg=diag(0,1/Rg,...)`。线对块相同地得到 `diag(0,2/Rd)`。代码使用这些解析特征值构造原来相同的负载，而不是先生成密集矩阵再数值对角化。`Zb=QᵀZQ, Yb=QᵀYQ, sb=Qᵀs`，解后乘 Q 恢复。

补核保留全长正向指数 `P=exp([[0,−Z],[−Y,0]]l)`，代入 `I0=s−YtV0` 得：

\[
\{P_{21}-P_{22}Y_t-Y_tP_{11}+Y_tP_{12}Y_t\}V_0
=(Y_tP_{12}-P_{22})s.
\]

必须在构造这些乘积前完成解析变基；先用原坐标相减得到病态系统后再投影，无法恢复舍入时已损失的信息。`check_full_length.py` 以原坐标/解析基作为单变量补核，保留全长传播而不使用奇偶分解。所有缩放可逆，验收在还原后的完整物理 V/I 上计算。
