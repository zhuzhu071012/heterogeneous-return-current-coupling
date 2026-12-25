# Defense: claim-2-3 · 式 (23) 后的纵向面电流密度

**Mode**: adversarial  
**Defense verdict**: partially_defended  
**Confidence**: high

## Claimed issue (audit's summary)

审计认为第 4 页的 “span-averaged” 若指解析 MTL 电流的空间积分平均，端点均值通常不成立。该条件判断正确，但将原句定为严重推导错误依据不足。

## Precondition analysis

- **方向与量纲**　yes。第 4 页 II.D.1 定义两端向内，故 $I_L=I(0)$、$I_R=-I(\ell)$，换向后除以条宽得到 A/m。
- **均匀段、可逆串联矩阵、无模态极点**　yes。脚本对正尺寸、正电导的均匀段检查矩阵与传播条件。无需假定电流沿程恒定。
- **原文算例网格**　no。反例用 S2 的 7 条、6 站粗网格。表 III 的 S2 为 48 条、20 站，图 4 展示 S1 和 M3。该差别限制数值外推，不影响局部恒等式检验。

## Missing context

| Reference | Why it matters | Likely impact | Retrieval priority |
|---|---|---|---|
|图 4 的原网格复电压及重建程序，文中无链接|可量化图示影响，无法改变积分关系|unlikely_to_help|仅复核图时需要|

## Formula and terminology checks

- **公式是否正确转录**　yes。核对 PDF 第 4 页右栏末及第 5 页续句，分母为 $2w_k$，负号正确。
- **审计是否混淆概念**　no。审计已限定严格积分读法，但原句的谓语是 “accounts for the inward sign”，没有写出积分恒等式或声称重建精确。第 III.B 节的 “cell-averaged” 直接修饰 FEKO currents。

## Counterexample analysis

- **Counterexample 1**　valid，仅反驳严格积分读法。复跑指定脚本，100 MHz 下 99 mm 段的复相对差为 0.360151%，相位差为 $+0.000648^\circ$，2 mm 桥段的复相对差为 0.00014673%。脚本以状态转移矩阵核对两端方向。单模非零均值时，由式 (12)–(13) 得端点均值与积分均值之比为 $(z/2)\coth(z/2)=1+z^2/12+O(z^4)$，其中 $z=\gamma\ell$。这也解释了短段误差为何减小。

## Strongest defense argument

原句在 LU 求解之后定义每段一个离散代表值。令 $t=x/\ell$，两端同向电流的线性插值为 $(1-t)I_L-tI_R$。对该插值取平均再除以条宽，恰得原式。这是合理的后处理解释，原文未明说采用线性插值。节点 KCL 使用各端电流，式 (24)–(25) 使用端口电压，命题 1 的功率积分使用沿程解，三者均不依赖此代表值。

## Acknowledged flaws (if any)

**Flaw type**: notation_ambiguity  
**Severity**: minor  
**Safety impact**: 仅影响纵向面电流重建的解释和可能采用它的比较。  
**Notes**: 即使解析传播精确，也不能保证梯形平均精确。现有反例不能判定原图或桥电流统计误差。

## Recommended actions

保留算法时改为 “We approximate the span average of the longitudinal surface current density by the trapezoidal rule, using the inward current convention at the right end.” 若需要严格平均，解 $\mathbf Z_x^{\mathrm{lon},(m)}\mathbf u=\mathbf V_L-\mathbf V_R$，取 $u_k/(\ell_m w_k)$，复核实际依赖该量的图和统计。

## Problems encountered

脚本运行通过。未联网或形式化。稿内未提供图 4 的逐段复电压与重建程序，未核验原网格误差。
