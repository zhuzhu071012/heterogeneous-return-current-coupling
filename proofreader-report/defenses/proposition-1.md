# Defense: Proposition 1 · II.D · pp. 5–6

**Mode**: adversarial  
**Defense verdict**: defended  
**Confidence**: high

## Claimed issue (audit's summary)

审计提醒，零宽时原始跨缝导纳块含发散项，合并面元还须恢复互感。两点都对，但原命题已经限定了比较对象。

## Precondition analysis

- **逐频条件满足**。限定实频 $\omega>0$、有限跨段导纳、避开模态极点、组装系统非奇异。互易性由第 5 页双线性恒等式和向内端电流约定推出。正定纵向电感、非负介质电导和串联损耗保证纵向输入实功率非负。
- **横向与端接条件满足**。正尺寸、正片电导使式 (9) 的实部为正，因 $\sinh u>|\sin u|$ 对 $u>0$ 成立。式 (20) 的厄米部分正定，实对称 $L_y$ 只贡献虚功率。式 (21) 保持互易和非负耗散，正电阻及无损电感端接也满足条件。
- **虚缝条件仅重建组满足**。第 5 页明写均匀板、全条桥接、零接触阻抗、缝宽趋零、“merging the split tributary widths” 和 “on the same stations”。仅合并节点的对照缺少面元合并。

## Missing context

无。可由文内定义直接判断，无外部证明依赖。

## Formula and terminology checks

- **公式使用正确**。式 (12)–(13) 的 $1/g$ 项确实发散。第 5 页证明写的是 “reduces to node identification”，未主张原始矩阵逐项收敛。
- **未混淆术语**。III.A 的 2 mm 虚缝检验只报告 CM NEXT 变化，原文另行限定代数等价条件。

## Counterexample analysis

**仅并节点的对照作为反例无效**。复跑指定脚本（65 位，48 组），整体导纳相对差最大为 1.9743%，按联合面元重建后最大为 $4.56\times10^{-66}$。前者允许同一对节点间存在两个独立面电流密度，超出了命题指定的离散。该数值是矩阵范数差。

## Strongest defense argument

零接触阻抗下均匀跨段的状态转移矩阵 $\exp(gF)\to I$，其中 $F$ 为电报方程的固定系数矩阵。故同位端电压相等，两端向内电流之和为零，合并 KCL 后跨缝段消失。式 (17) 使两岸支撑的并集恰为连续板同站面元。若两片宽为 $a,b$，联合单位电流脉冲在分片基中的系数为 $(a,b)^T/(a+b)$。将此映射扩展到所有支路得 $P$。由式 (18) 的片阻缩放和式 (19) 的积分可加性，合并节点后 $Z_{\rm union}=P^T Z_{\rm split}P$，$K_{\rm union}=P^T K_{\rm split}$，连同自感、互感均恢复。再按式 (21) 求逆，式 (23) 三项即与连续板一致。

## Acknowledged flaws (if any)

**Flaw type**: none。无需增补数学假设。

## Recommended actions

可在证明末句写明同位电压相等、两端 KCL 相加，并在式 (21) 消元前按联合面元重算式 (18)–(20)，以免误实现。

## Problems encountered

未联网或形式化。脚本仅核验小规模离散，结论依据上面的解析论证。
