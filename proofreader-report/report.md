# Proofreader 审核报告 · 金属与 CFRP 拼缝串扰模型

**建议先补一处量化证据，再澄清两处表述。命题 1 可以保留。** 现有审查未发现需要推翻端口求解、互易性或逐频无源性的错误。五个主算例的 110 个样本用归档复响应重算，CM NEXT 平均幅度误差从 14.5521 降至 0.7275 dB，平均相位误差从 26.6086° 降至 1.5511°。这些数值支持文中相对薄片 MoM 基准的比较。

[带 10 处定位批注的 PDF](../output/pdf/main_10page_proofreader.pdf) · [数值复核、英文替换句及复现方法](numerical-checks.md) · [原稿](../dg_seam_pilot_20261126/paper_ieee_temc/main_10page.pdf) · [TeX](../dg_seam_pilot_20261126/paper_ieee_temc/main_10page.tex)

**核对版本**　2026-12-25 · Modeling Crosstalk Across Metal–CFRP Fastener Seams With Transverse-Coupled Discrete-Ground Transmission Lines · 文件名 main_10page.pdf，实为 14 页。PDF SHA-256 为 `58F873586C82D8F7E92EB2AC7DDDD76E4102077A85FDB79A312779BB05B5040F`。原稿未修改。批注中橙色表示建议修改，蓝色表示需说明证据范围，绿色表示保留或可选澄清。可在阅读器的批注列表中查看正文。

## 三项经独立裁决确认的问题

按证明审查的口径，共列出 1 个编号命题和 14 项推导或文字主张。5 项进入反例搜索、独立辩护和裁决。确认以下 3 项，另 2 项排除。未发现严重或致命问题。本结论限于所检查的数学推导和证据对应关系。

|优先级与位置|原文要点|裁决与最小修改|
|---|---|---|
|**中等** · p.2 式 (8) 后，L112|[“is negligible at … 100 m”](findings/claim-2-1.md)|渐近消失不能单独证明 100 m 足够远。原网格五案各 22 点，改至 10 km 后 CM、DM 两端串扰幅相最大变化为 0.01236 dB、0.08161°。写出可核验的范围即可。|
|**轻微** · p.4 式 (16) 后，L179|[“quantifies each of these approximations”](findings/claim-3-1.md)|表 VI 支持电势和纵向电感局部化的顺序比较。R0 与主模型共用无延迟横向核，R4a–c 改变互感保留范围。删去已经单独量化延迟的暗示。|
|**轻微** · pp.4–5 式 (23) 后，L237|[“span-averaged longitudinal surface current density”](findings/claim-2-3.md)|原式是端点梯形平均。严格积分平均一般不同。图 4 原网格的 S1、M3 在 100 MHz 面积加权复相对差约 0.0102%、0.0095%。把原式标明为近似，端口方程无需修改。|

## 两项排除的质疑

**命题 1，pp.5–6，L248–259。** 纵向的互易双线性关系和实功率积分成立。正尺寸及正片电导保证横向阻抗的厄米部分正定，实对称 $L_y$ 不增加实功率。这里证明的是每个实正频率的性质，不能由此单独推出宽带因果性。

虚拟拼缝必须先识别同位节点、相加 KCL，并以合并后的支撑重建片阻、自感和互感，再消元。原命题已经要求合并面元。仅连接两岸节点而保留独立横向支路，在 48 组自选小算例中会产生最高 1.9743% 的整体导纳矩阵相对差。该对照不满足命题条件，且这一百分数并非串扰误差。[裁决与代数证明](arbiters/proposition-1.md)

可在证明末句补入以下操作，防止复现时漏掉重建互感。

> We identify coincident nodes and sum their KCL equations. Before eliminating the transverse branch currents, we recompute the sheet impedances and all self and mutual partial inductances on the merged patches.

**每桥接触阻抗，p.4，L223。** 各条带附加串联项为 $Z_{c,f}w_f/w_k$，单独并联严格恢复 $Z_{c,f}$，252 组检查通过。完整分布跨段的输入阻抗增量还受其他串、并联项影响。原文主语 “These parallel strip contributions” 已限定为接触附加项。[裁决](arbiters/claim-2-2.md)

## 图表与算例另外需要注意的地方

以下是主审用项目文件复核的结果，未计入上述 3 项独立裁决。[逐项证据和建议改文](numerical-checks.md)

1. **图 7(c)，p.11，L466。** “peak voltage increase within 5%” 容易误读。由 25 个归档谐波复响应重建，峰值增加量为 FEKO 0.40977 V、Full 0.37736 V，误差 **7.91%**。相对完好状态的增幅为 32.94% 与 31.47%，相对误差 **4.46%**。建议直接报两项增幅及相差 1.47 个百分点。图内 +33.0% 来自先舍入峰值。
2. **跨缝电容，pp.8–9，L436。** “less than 0.08 dB” 有依据，但只对缝两侧各一排条带、六个频点成立。S2 的两排局部删项最大为 0.07766 dB，删除全部跨岸配对则为 0.81986 dB。把条件放在同一句中。
3. **图 5 和表 VII。** 桥内移在八点上的最大幅度变化预测误差为 0.19324 dB，符合摘要限定。表 VII 的 50 个误差值均与归档复响应四舍五入后一致。Self 对 C2 的 NEXT 幅度更接近测量，但相位平均误差略大。两组实物搭接带的有效电阻不同，保留作者对位置效应和接触差异的限定。

## 仍未解决的问题

- 横向相位延迟本身贡献多少幅相误差仍未知。若只报告现有算例，可收窄 p.4 的句子。若要报告该贡献，需要控制其他算子，仅切换延迟处理。
- p.14 的 $L_{\rm tot}\lesssim0.24\lambda$ 建议写成 240 mm 板的基准频段选择。现有对照没有建立适用于其他结构的统一精度界。
- 式 (27) 在等阻并联、匹配直通近似下成立，反算的是有效值。没有独立接触测量，本轮也未验证三维螺栓局部物理或实物重装离散性。

## 每项裁决与证据

|对象|独立裁决|记录|
|---|---|---|
| 参考导体 | true_positive | [审计](audits/claim-2-1.md) · [反例](counterexamples/claim-2-1.md) · [辩护](defenses/claim-2-1.md) · [裁决](arbiters/claim-2-1.md) · [改文](findings/claim-2-1.md) |
| 接触项 | false_positive | [审计](audits/claim-2-2.md) · [反例](counterexamples/claim-2-2.md) · [辩护](defenses/claim-2-2.md) · [裁决](arbiters/claim-2-2.md) |
| 纵向电流 | true_positive | [审计](audits/claim-2-3.md) · [反例](counterexamples/claim-2-3.md) · [辩护](defenses/claim-2-3.md) · [裁决](arbiters/claim-2-3.md) · [改文](findings/claim-2-3.md) |
| 命题 1 | false_positive | [审计](audits/proposition-1.md) · [反例](counterexamples/proposition-1.md) · [辩护](defenses/proposition-1.md) · [裁决](arbiters/proposition-1.md) |
| 横向延迟 | true_positive | [审计](audits/claim-3-1.md) · [反例](counterexamples/claim-3-1.md) · [辩护](defenses/claim-3-1.md) · [裁决](arbiters/claim-3-1.md) · [改文](findings/claim-3-1.md) |

## 运行记录

[指定的 Proofreader 源码](https://github.com/binarybison/proofreader/tree/6a2bbe1d9314cf48c3043d3b72aeeb2920d46fef) · 版本 2.0。按 commands/proofread.md 和配套技能在 Codex 中直接执行，没有全局安装。模式 adversarial，hunt auto，format markdown，domain none，formalize off，fetch no。无本地预设，以已授权审核任务作无人值守运行。未使用实时系统或网络演算领域包。没有具名外部定理的重述。未做文献真实性、投稿格式或一般文风评审。

[完整文本](paper.md) · [页码与标签](paper-context.md) · [初筛](evaluation.md) · [模型及假设](model-map.md) · [数值复核及复现方法](numerical-checks.md)

**过程说明**　每一项的反例、辩护、裁决均使用相互独立的新上下文。初筛与审计用于挑出待检查项，结论以裁决为准。裁决只使用原稿、模型图及该项的指定证据。另由主审在项目目录补做原网格计算和归档统计。独立审查文件中的“缺少原网格”等说明仅指当时提供的材料。下列预算为每次任务的软上限，未设总时限。平台未返回逐项有效用时和 token 数，均记 n/a。

|阶段|对象|分钟|结果|因时间到停止|
|---|---|---:|---|---|
|反例，完整|参考导体|5|有限距离的判断缺少阈值|否|
|反例，完整|接触项|5|附加项归一化成立|否|
|反例，完整|纵向电流|5|只对严格积分读法找到反例|否|
|反例，短|命题 1|5|满足合并条件时无反例|否|
|反例，短|横向延迟|5|效应大小未知，对照缺失|否|
|辩护|接触项|2.5|成立|否|
|裁决|接触项|2.5|完成|否|
|辩护，首次|纵向电流|2.5|平台用量中断|否|
|辩护，首次|横向延迟|2.5|平台用量中断|否|
|辩护，首次|命题 1|2.5|平台用量中断|否|
|辩护，重新执行|纵向电流|2.5|部分成立|否|
|辩护，重新执行|横向延迟|2.5|部分成立|否|
|辩护，重新执行|命题 1|2.5|成立|否|
|辩护|参考导体|2.5|部分成立|否|
|裁决|纵向电流|2.5|完成|否|
|裁决|横向延迟|2.5|完成|否|
|裁决|参考导体|2.5|完成|否|
|裁决|命题 1|2.5|完成|否|

### 运行问题与适用范围

首次拉取工具仓库受代理连接影响，重试成功。3 项独立辩护首次因平台用量限制中断，恢复后均用全新上下文完成。反例脚本曾修正模态计数、数值断言和极点检查，详见各脚本报告末尾。最终 5 组均有反例记录、辩护和裁决，没有跳项。没有运行 Lean 或 Rocq，未重跑 FEKO 或复测实物。各例数值筛查不能替代对全部构型或频率的证明。

### 公式与图中标注核对

提取依据为 pdf_text_with_ocr。未安装 pymupdf4llm，改用 PyMuPDF，并对照 PDF 页图、TeX 和 AUX，保留完整数学排版。图中文字仅录与本审查有关的部分。页码均从 PDF 第 1 页开始。以下为核对记录。

<details>
<summary>展开式 (1)–(27)、非编号公式与图中文字</summary>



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

</details>
