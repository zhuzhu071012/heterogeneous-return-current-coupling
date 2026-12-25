# Counterexample Investigation: Proposition 1

**Mode**: adversarial · short · domain none  
**Outcome**: no_counterexample  
**Confidence**: high  
**Budget**: 5 minutes · stopped on budget: no

## Claim restated

第 5 页右栏命题原文（按 PDF 校对数学排版）

> Assume a nonsingular assembled system, finite span admittances away from modal poles, reciprocal per-unit-length matrices with positive-definite $\mathbf L_x^{\mathrm{lon}}$, nonnegative series resistance and dielectric conductivity ($\sigma_{d,\mathrm{eff}}\ge0$), real symmetric $\mathbf L_y$, positive sheet conductivities and terminal resistances, and $\Re Z_{c,f}\ge0$. Then at each real $\omega>0$, the source-free nodal admittance $\mathbf Y_{\mathrm{TC\text{-}DG}}(\omega)$ is complex symmetric and satisfies $\Re(\mathbf V^H\mathbf Y_{\mathrm{TC\text{-}DG}}\mathbf V)\ge0$ for all $\mathbf V$. Moreover, on a homogeneous panel, inserting a zero-width virtual seam ($g^{(q)}\to0$, $Z_{c,f}=0$, all strips bridged) and merging the split tributary widths across the interface recovers the continuous-panel nodal admittance on the same stations.

在相同站位和自由度上恢复连续板导纳，需同时满足节点识别与面元合并。仅接通节点，仍保留两个独立横向电流，属于另一种离散。

## Preconditions

1. 固定实频 $\omega>0$。第 2–4 页的均匀跨段、正尺寸、主轴对齐、薄片、无横向延迟、无额外横向电容等模型假设不变。
2. 互易每米参数，$L_x^{\rm lon}$ 实对称正定，串联损耗和 $\sigma_{d,\rm eff}$ 非负。片电导率、端接电阻均正，$\Re Z_{c,f}\ge 0$，$L_y$ 实对称。
3. 跨段导纳有限，避开模态极点，组装系统非奇异。按第 3 页，若用式 (12)–(13)，需串联阻抗可逆且模态完备。脚本独立用状态转移矩阵求两端口，检查串联矩阵、传输子块可逆性与组装逆残差。所取均匀条带的 $ZY$ 是单位阵与实对称半正定矩阵相似变换的线性组合，具有完备模态。
4. 无源项，取两端向内电流。检验全体电压上的功率非负用 $(Y+Y^H)/2$ 最小特征值，互易性用普通转置，未事先强制对称。
5. 仅虚缝分句要求均匀板、全条桥接、零接触、缝宽趋零，合并同位节点及横向面元，并保留原端接与其他站位。

## Attack surfaces attempted

### Attack surface 1 · 互易性与逐频无源性

- **Source**: independent · 短检验
- **Hypothesis**: 零介质损耗或较高导电率下，完整组装矩阵可能失去对称性或出现可分辨负耗散。
- **Outcome**: no_counterexample
- **Details**: 95 位十进制精度下最大相对对称残差为 $2.65\times10^{-97}$。正介质电导组的最低特征值为 $1.57\times10^{-10}$ S。零介质电导组的最低值随精度从 65 位升至 95 位，由 $-1.81\times10^{-60}$ S 缩至 $-6.44\times10^{-91}$ S，符合舍入误差特征。符号判据另由原文功率积分、$\sinh u>|\sin u|$（$u>0$）和正实横支路损耗保证。

### Attack surface 2 · 合并前和重建后的导纳是否相同

- **Source**: audit issue 1 · 第 5–6 页证明末句
- **Hypothesis**: 仅将两岸电压设成相同值，能否自动恢复连续板横向离散。
- **Outcome**: no_counterexample
- **Details**: 以连续板 **整体** 导纳的 Frobenius 范数归一化。按联合面元重建时最大差为 $2.66\times10^{-96}$。只识别节点、保留两条横支路时最大差为 **1.9743%**（两侧各 10 mm，24 MS/m，300 MHz，介质电导为零）。该对照缺少条件 5 中的面元合并，不能反驳原命题。此数值也不能当作 NEXT 误差。

|原文操作|脚本中的检验|
|---|---|
|“reduces to node identification”|令 $D=[I;I]$（纵向堆叠）。由式 (12)–(13) 展开得 $A=Z^{-1}/g+gY/3+O(g^3)$、$B=-Z^{-1}/g+gY/6+O(g^3)$，故 $D^TY_{\rm seam}D=gY+O(g^3)$。在上述最大差算例，$g$ 取 $10^{-4},10^{-6},10^{-8}$ m，原块范数约为 44.76、4476、447631 S，约束后分别为 $8.89\times10^{-6},8.89\times10^{-8},8.89\times10^{-10}$ S。未取 $0/0$。|
|“merging the split tributary widths”|令 $P$ 将联合面元电流按两侧宽度占比分配，其他支路原样保留。两侧脉冲构成联合面元上的等密度脉冲。由式 (19) 的积分可加性，$Z_{\rm merged}=P^TZ_{\rm split}P$，合并后关联矩阵为 $P^TK_{\rm split}$。分别直接积分联合面元和从分片投影，均在求逆前操作。|
|仅节点合并的对照|$K_{\rm split}$ 已使用公共节点，直接取 $K_{\rm split}^T Z_{\rm split}^{-1} K_{\rm split}$。这允许同位两支路有不同面电流密度。|

### 核查范围与复现

采用两条等宽 2.5 mm 带条、一根居中 PEC 线（半径 0.55 mm、高 4 mm）、板厚 0.05 mm、两端各一个 50 Ω 单线负载及 5 mm 抽头和引脚。三站共 11 个节点。两跨长度依次取 (10,10)、(10,15)、(15,10) mm。各与各向同性片材电导率 16.5 kS/m、24 MS/m，频率 1 Hz、1 MHz、100 MHz、300 MHz，介质电导 0、$10^{-6}$ S/m 作全组合，共 48 组。相对介电常数实部为 1。矩形面元间 $1/R$ 积分由矩形自积分的端点差求得。均以 mpmath 重算，脚本阈值为 $10^{22-\mathrm{dps}}$。

[proposition-1-check.py](proposition-1-check.py) 可从项目根目录运行

~~~powershell
python -B proofreader-report/counterexamples/proposition-1-check.py 65
python -B proofreader-report/counterexamples/proposition-1-check.py 95
~~~

## Counterexamples found

未发现满足全部条件的反例。

## Conclusion

在上述小规模检验范围内，命题成立的读法与证明一致。未约束的纵向导纳块本身没有有限极限，单独合并节点也不足以恢复连续板的横向支路空间。

## Recommended next step

在证明末句补充同位电压约束、端电流相加及对联合面元重算自感和互感。第 III 节的 2 mm 虚缝观测量属于有限宽度算例，应与零宽代数一致性分开。

## Problems encountered

第 2–6 页公式、命题与所给转录核对无实质差异。小规模数值检验采用自选几何，未复现论文 48 条带算例或 FEKO。高精度计算未使用严格区间包围，不能据此单独证明所有频率或几何。
