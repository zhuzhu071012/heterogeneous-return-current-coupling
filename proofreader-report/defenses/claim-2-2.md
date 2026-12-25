# Defense: claim-2-2 · 第 4 页 II.D.1 接触阻抗

**Mode**: adversarial  
**Defense verdict**: defended  
**Confidence**: high

## Claimed issue (audit's summary)

审计认可附加接触阻抗的并联归一化，质疑两端面各自等势能否保证整个跨缝段的端口阻抗增量等于 $Z_{c,f}$。

## Precondition analysis

- **桥宽与缝长**　yes。对非空桥，$w_k>0$，$w_f=\sum_{k\in\mathcal B_f}w_k$，$g=g^{(q)}>0$。命题 1 的零宽虚缝另取极限。
- **两端面各自等势**　yes。反例将两岸分别置于 $+0.5$ 和 $-0.5$ V。该条件保证各带总压降相同，不能保证各带中分摊给接触项的压降相同。
- **整段端口增量定义**　no。原文未定义该测试端口。脚本另将四根线两端钳在零电位，符合局部算子测试，未采用论文整机的激励与负载。

## Missing context

| Reference | Why it matters | Likely impact | Retrieval priority |
|---|---|---|---|
| 无 | 第 4 页直接定义附加项，无外部引理或延后证明 | unlikely_to_help | 无 |

## Formula and terminology checks

- **公式转录**　yes。已核对 PDF 第 4 页右栏。式（10）中的附加量为 Ω/m，乘以 $g$ 后才可作并联计算。
- **概念混用**　no。审计区分了两种解释。原句主语 “These parallel strip contributions” 直接回指刚加入式（10）对角线的各项。图 6(b) 另用电导率设定直流片桥电阻，式（27）另设两条等阻搭接带并联后串入匹配直通线。

## Counterexample analysis

- **反例 1**　valid，仅推翻额外的整段增量命题。已检查并重跑指定脚本，252 组归一化检查通过。300 MHz、两带各宽 2.5 mm 时，模态法与矩阵指数法核对通过，整段增量约为 $0.50001319-j0.00000146\,\Omega$，与 $0.5\,\Omega$ 有差异。单独考察接触项时，每带恰为 $1\,\Omega$，并联仍得 $0.5\,\Omega$。

## Strongest defense argument

令 $a_k=w_k/w_f$。接触项沿缝积分所得 $z_k=Z_{c,f}/a_k$，在共同压差 $U$ 下，单独计算这些元件的总电流即 $\sum_k U/z_k=U/Z_{c,f}$。零接触取连续极限。即使保留完整分布模型，接触项对宽度加权压降的贡献仍严格为
$$
\sum_k a_k\int_0^g\Delta Z_{c,k}^{\rm lon}I_k(x)\,dx
=Z_{c,f}\frac1g\int_0^g\sum_k I_k(x)\,dx .
$$
因此 $Z_{c,f}$ 作为接触项系数有精确含义，无需假定实际各带电流按宽度分流。式（11）的并联导纳允许总电流沿程变化，式（10）的其余压降也随电流重分配而变。原句没有声称两次完整端口求解之差具有该系数。

## Acknowledged flaws

**Flaw type**: notation_ambiguity · **Severity**: minor · **Safety impact**: 未见对文中计算的影响。**Notes**: “recover” 可让读者误以为端面等势足以保证整段端口增量恒等。未发现接触阻抗分配公式错误。

## Recommended actions

将原句前半改为 “For equipotential bridge ends, the added contact impedances $g^{(q)}\Delta Z^{\mathrm{lon}}_{c,k}$ considered in isolation combine in parallel to give $Z_{c,f}$.” 保留螺栓孔附近电流拥挤的限制说明。

## Problems encountered

无。按指定范围未检索外部文献，未作形式化验证。
