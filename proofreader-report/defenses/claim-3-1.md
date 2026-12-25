# Defense: claim-3-1

**Mode**: adversarial  
**Defense verdict**: partially_defended  
**Confidence**: high

## Claimed issue (audit's summary)
第 4 页 “each of these approximations” 紧随忽略横向相位延迟的假设，容易让人以为表 VI 也分离了这项误差。

## Precondition analysis
- **局部化对照** yes。第 5 页明确写 “To isolate longitudinal MTL localization”，R0 与主模型共用节点网格、$L_y$、片阻抗、端接和端口定义。
- **延迟对照** no。式 (19) 用 $1/R$。R4a–c 仅删去部分矩阵元，保留项仍用同一核。

## Missing context
无。原文未将这项比较留给附录或外部资料。

## Formula and terminology checks
- 审计对式 (19) 的理解正确。第 8 页表 VI 的相位列给出端口相位差，无法据此单独归因于横向传播。
- 审计采用较宽的指代范围。句末 “against a nonretarded 3-D surface PEEC baseline” 也支持将 “each” 限于相对该基准引入的两项局部化。

## Counterexample analysis
**设计检查** valid。复跑脚本得到 336 个候选配对，其中仅改变延迟的为 0。延迟标志由脚本按论文设定，计数核实了对照设计，不能用于估计误差大小。

## Strongest defense argument
第 8 页 III.A.6 确实逐项给了结果。R1 相对 R0 的 S1/S2 平均绝对 CM NEXT 幅度差为 0.15/0.35 dB。正文另报 R2 相对 R1 为 0.63/0.53 dB。后者是在电容已局部化条件下改动纵向电感的结果。按第 5 页明示的比较目的，横向无延迟是各阶段共同前提，两项局部化均有量化依据。

## Acknowledged flaws (if any)
**Flaw type** other · **Severity** minor（按宽读法为 moderate） · **Safety impact** 无直接影响。第 4 页先用单数 “an approximation” 合称局部化，再引入延迟假设，故宽读法合理。现有数据无法支持该读法，也无法把 MoM 总差异归于横向延迟。

## Recommended actions
建议改为 “Section III quantifies the successive effects of localizing the scalar potential and longitudinal inductance. Both models neglect retardation in the transverse partial inductance.” 若保留宽读法，需补同网格、仅切换横向传播核的对照。

## Problems encountered
无。已核对原页和设计脚本，未重跑电磁求解器。
