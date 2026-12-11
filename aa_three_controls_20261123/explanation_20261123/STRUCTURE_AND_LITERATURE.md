# FEKO结构、G3对应关系与文献依据

以下图片依据本项目实际输入脚本重绘，不是FEKO界面截图。没有新增仿真、没有改动原曲线。

## 先看真实建模结构

![FEKO结构](01_FEKO_structure.png)

全铝板240×120 mm，材料厚度参数1.3 mm；四根PEC主线在板面上方4 mm，纵向长200 mm。每两根线组成一个浮置差分回路，对内中心距2.2 mm、两对中心距20 mm。

每个线对的近端和远端，均有一根横向桥线把两根主线连接起来：总桥长2.2 mm、半径0.055 mm。桥线被分为三段，中央0.7333 mm段加载。主扰近端为1 V源与100 Ω串联；其余三处为100 Ω负载。NEXT/FEXT是受扰线对近/远端负载上的电压比。

**桥线和源负载没有导电接到板上。** 这是两对浮置差分线与附近板的电磁耦合结构，不能默认为电流直接经板闭合的单端回流回路。板通过感应电流/电荷参与耦合。

## 同一结构如何进入G3

![G3对应关系](02_geometry_to_G3.png)

图2(a)只取“一个线对的一端”：两根纵向主线各取3.125 mm，各分两段；横向桥线分三段，共8节点、7支路。两对线、两个端部复制四份后为32节点、28支路。

G3中各支路的磁场贡献用部分自/互感矩阵L表示，节点上的电荷和电位关系用q=Cv表示。源负载电阻保持原值；图中的电感和电荷不是FEKO里新增的焊接器件，而是对已有导体电磁场的近似等效。

3.125 mm等于原FEKO主线200 mm/64段的一个段长。它是本次端部参考截面的选取，不是已被证明的物理端部作用长度。MTL中间长度为193.75 mm，总纵向长度仍为200 mm。

两端内部及端部之间保留静态互耦；与中段MTL通过端口电压电流联合求解。图中三个区域是功能划分，不代表独立二端口网络简单连乘。

## 为什么这样分

长直线的横截面沿纵向保持一致，MTL能高效表示传播。桥线将电流路径转向横向，半径从0.55 mm变为0.055 mm，中央又有源负载；这部分不再是原横截面沿纵向重复，局部三维电场和磁场需要另外表示。

因此，“MTL描述长均匀段，三维部分元件电路描述局部复杂段”有物理与计算动机。但具体元件提取核、分区位置、互耦闭合必须独立验证。

## 已核实的直接先例

1. **A. E. Ruehli, 1974.** *Equivalent Circuit Models for Three-Dimensional Multiconductor Systems*, IEEE T-MTT 22(3),216–221. [IBM原作者机构页面](https://research.ibm.com/publications/equivalent-circuit-models-for-three-dimensional-multiconductor-systems)，[DOI](https://doi.org/10.1109/TMTT.1974.1128204)。支持电流/电荷离散为部分电感与电荷势系数的基本框架，不单独验证本次平滑线核。

2. **G. Antonini, G. Miscione, J. Ekman, 2008.** *PEEC modeling of automotive electromagnetic problems*, ACES Newsletter 23(1), Technical Features。它是技术文章，不能当作SCI期刊论文。原文Section IV明确把MTL端口电压/电流映射至PEEC节点电位/电流并同步求解；Fig.5显示MTL长线连接PEEC驱动电路及环路，并与PEEC车身联合建模。[原文PDF第49页Fig.5](https://aces-society.org/includes/downloadpaper.php?nf=356cbb3450d5d5bfa3fe548cee0806b8&of=244#page=49)。这是与本次构思非常接近的已发表先例。

3. **Z. Du, Y. Ding, Y. Du, X. Zhao, R. Qi, 2025.** *Performance Assessment of Grounding System for Large-Scale Grid-Connected-Photovoltaic System Using the PEEC-MTL Hybrid Model*, IEEE TEMC 67(2),658–666, DOI [10.1109/TEMC.2024.3501369](https://doi.org/10.1109/TEMC.2024.3501369)。[作者机构页面](https://research.polyu.edu.hk/en/publications/performance-assessment-of-grounding-system-for-large-scale-grid-c/)。局部复杂导体用PEEC，长距离线路用MTL；是TEMC内直接的混合方法先例。应用是光伏系统雷电暂态，并非本项目GHz桥线串扰验证。

4. **X. Chen et al., 2026.** *A hybrid PEEC and transmission line model for stable and accurate transient electromagnetic coupling simulations based on mixed-potential scattering*, Electric Power Systems Research 257,112926, DOI [10.1016/j.epsr.2026.112926](https://doi.org/10.1016/j.epsr.2026.112926)。[作者机构公开全文](https://ira.lib.polyu.edu.hk/bitstream/10397/118885/1/1-s2.0-S0378779626002191-main.pdf)。Section2.3与Fig.3采用局部区域PEEC、中部MTL，并显式保留两种模型间的耦合参数。其分区长度根据耦合衰减来确定，不能把该文分区数值套用到本例。

上述方法基础与混合思路已有先例。因此，简单把端部电路和MTL连接本身不能作为本项目的新颖性。

## 与本次G3的差距

这些文献是本次检索确认的依据；G3此前不是按上述某篇混合论文逐式复现。特别是：

- 本次P/L用人为选定的半径平滑线核，尚无独立真实圆柱表面/体积分验证。
- 端部与长主线间的跨区域电磁互耦没有完整计入；文献中的相互耦合项和混合接口推导不能省略后仍声称完整复现。
- 无限PEC镜像、静态耦合和3.125 mm划分均有适用范围；已有参考面/离散检查未全部通过。
- 变参考面/离散造成全频弱串扰约12%–23%的复数变化，故当前G3不能作为已验收的修正模型。

因此，有依据的是“这种建模路线有人用过”；尚待证明的是“本次具体实现已经正确、足以在GHz下解释全部改善”。

对应脚本：compare_2p5GHz_4boards_20261116/dependencies/feko_base.py；aa_three_controls_20261123/end_network.py和run_study.py。更详细数学审计见上级目录MATHEMATICAL_AUDIT.md。
