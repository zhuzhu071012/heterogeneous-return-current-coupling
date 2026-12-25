## Dimension Scores

### D1: methodology_rigor

score: warn

主算例精度可复算，实验模型比较的频点和相位频段不统一，低频标定差尚未传播到误差。

### D2: domain_accuracy

score: warn

双线实测的匹配波端口与式 (24)–(25) 的加载电压比可区分，但正文缺少实验端口建模细节。互易性误差的数学定义和单位不符。

### D3: argumentative_coherence

score: warn

横向通路的数值对照有力。将 C1 当作完全独立的几何验证、把两次会话的微小差额唯一归于每条带的接触电阻，均超出记录所能证明的范围。

### D4: cross_disciplinary_relevance

score: warn

紧固件几何与模型映射清楚，但工程读者还需要导线高度的来源、实际间隙和等效接触参数的迁移条件。

### D5: writing_and_structure

score: warn

表 VII 的脚注标明部分全带指标，但同列混排不同频段会误导比较。式、图和主要数值仍可追溯。

## Failure Condition Checks

### F1

fired: false

### F2

fired: true

### F3

fired: false

### F0

fired: false

上述为本审稿人的条件判定。F2 的跨审稿人门槛由编辑汇总时判定。

## Review Body

### 方法审稿人 1 · 电磁数值验证与可复现性

建议大修，置信度 4/5。核对对象为 12 页的 `TC_DG_MTL_IEEE_TEMC_10page.pdf`。已从归档复响应复算主结果，审查计时程序与测量处理流程，未重新运行 FEKO、完整求解器或硬件实验。确定性扫频的频点共享几何和模型参数，不能据此计算独立试件的置信区间。

### 已核实的优点

1. **表 IV 主结果成立。** 以下数值文件在 `dg_seam_pilot_20261126/campaign_1p5mm_al6061/`。以 `feko_1p5mm_responses_dense.csv` 的 level=M1、mode=CM 为参照，S1/S2 匹配 `dg_1p5mm_fig2_responses.csv`，M1–M3 匹配 `dg_1p5mm_e6_responses.csv`。各取 22 个共同频点，按第 6 页复数比值定义计算。Seg-DG 和 TC 的 NEXT 平均幅值误差分别为 14.5521 和 0.7275 dB，相位为 26.6086° 和 1.5511°。TC 最大误差为 2.6914 dB、12.5046°。TC 的 FEXT 平均误差为 0.6000 dB、0.6685°。归档包含两条 S1 的 Mesh-2 频点，筛选 level 是复现条件。
2. **固定面积对照成立。** 合并上述 FEKO 表与 `feko_1p5mm_causal_m4_sp.csv`，对照 `dg_1p5mm_causal_m2m4.csv`。图 5 在 10–300 MHz 八个共同频点的差值最大误差为 0.19324 dB。第 5–6 页已说明两级网格与共同薄片近似的局限。上述误差只描述相对 Mesh-1 的一致性。
3. **表 V 的速度比有档案支持。** `run_same_length_benchmark.py` 第 247–333 行和 `peec_same_length_benchmark.json` 显示，100 MHz、相同 1036 节点、每方预热后五次中位数为 0.8849/0.3049 s，约 2.90 倍。1.44 m、10 MHz 时为 27.9798/0.0533 s，归档比值 524.5 倍。后者比较 3356 与 556 节点、三次和五次中位数，依赖横向窗口。建议补 Python 硬件与重复次数，保留第 7 页的范围限制。

### 主要意见及修复顺序

**P1　实测接触电阻对跨会话差异敏感。** 第 10–11 页 IV-B 称“isolate the DC strap contact resistance”。`1221/01Thru1.s2p` 记录于 14:00，`ZY1/04_Thru.s2p` 和 `03_Thru.s2p` 记录于 20:14、20:46。按 `dg_seam_pilot_20261126/paper_ieee_temc/export_exp_figures.py` 第 49–65 行的实际算法，0.3–2 MHz 共 110 点，先用零接触模型的 Thru 相对 C1 差值减去实测差值，均以 dB 表示，取中位数 E。由两条等阻并联、两端各 50 Ω 的近似得每条带电阻 R = 200(10^(E/20)−1) Ω。C3/C4 的 E 仅 0.01886/0.03587 dB，复算得 0.43465/0.82767 Ω。此公式未使用串扰数据。

两次直通核验 `1221/00_cal_thru.s2p` 与 `ZY1/00_Thru.s2p` 同段的晚间减午间中位差为 +0.007996 dB。若将逐频直通差作为会话偏移量进行敏感性试算，R 变为 0.6211/1.0111 Ω。该试算不能证明偏移全来自仪器，也不能直接当作校正值。应列出公式和等阻假设，同次校准交替复测 C1/C3/C4，或至少给出差额扰动下的 NEXT/FEXT 幅相变化。未独立排除法兰和旁路效应时，称为等效串联电阻，限制对低频平台的解释。

**P1　表 VII 混用不同采样和频段。** `e7_analysis_20261221/sim_tasks245.npz` 的 S39_lg、S39_tc 各有 81 点，`e7_analysis_20261221_zy1/frozen_preds_diffthru.npz` 有 41 点。按 `meas_zy1.npz` 的 Next1/Fext1 逐点匹配。表 VII 中零接触结果对应 30–300 MHz 的 27 点，Thru-Rc 结果对应 14 点。统一采用后者的共同频率，复算如下。

| 模型 | C3 NEXT dB / ° | C4 NEXT dB / ° | C3 / C4 FEXT dB | 30–200 MHz 的 ΔNEXT / ΔFEXT MAE，11 点，dB |
|---|---:|---:|---:|---:|
| Seg-DG，零接触 | 16.59 / 26.53 | 13.39 / 13.88 | 17.15 / 13.51 | 3.71 / 4.17 |
| TC，零接触 | 2.10 / 11.85 | 0.23 / 16.12 | 2.45 / 0.18 | 1.71 / 2.54 |
| TC，Thru-Rc | 2.13 / 9.14 | 0.14 / 6.70 | 2.52 / 0.11 | 1.88 / 2.48 |

结论方向保持。表中带 † 的 5.7°/2.9° 为全带相位误差，不能直接与同列 30–300 MHz 相比。30–200 MHz 实测首轮扫频的 110 点 NEXT 和 FEXT 增幅最低为 5.14 和 4.40 dB，文中 5.22 和 4.52 dB 对应 11 点。统一频率、明确样本数和重复曲线处理，另列全带相位。对外声称的误差减半应限定为 NEXT 差值。将 Seg-DG 与 TC 先按相同接触阻抗比较，再单列 Thru 辨识的增益。

**P1　补足 C1 高度来源。** 第 10 页 IV-B 用 “without empirical adjustment” 描述 3.9 mm。`e7_analysis_20261221/E7_1221_ANALYSIS_REPORT.md` 第 61–73 行记录先由 C1 多通道偏差扫描高度，再由用户确认实际高度接近该值。用 `meas_1221.npz` 与 81 点模型中 1–300 MHz 共同的 67 点重算，6.0 mm 变为 3.9 mm 时 C1 NEXT 误差从 6.7123 降到 0.6808 dB，FEXT 从 7.2885 降到 0.7776 dB。补实测高度记录和公差，说明诊断与复核顺序。若仅有近似确认，将 C1 定位为几何校核，另述冻结高度在 C3/C4 的表现。此处无法断言高度未经实测。

**P2　补实测端口方程并修正质量指标。** 第 5 页式 (24)–(25) 使用加载电压比。第 10 页实测误差对应匹配波 S 参数。`e7_2wire_50ohm_cal_20261218/model.py` 第 47–54、95–114 行采用等势 5 mm 法兰、引脚半径 0.635 mm、四端口匹配波激励，CFRP 取 16.5 kS/m。补端口次序、材料值和接地处理。第 10 页将 |S21−S12| 写为 dB，归档核验的是两幅值 dB 之差的绝对值，应修订记号。`zy1_audit_table.csv` 中 C3 Fext1 为 0.19055 dB，C4 Fext2 为 0.08203 dB，宜按约数表述。

## Editorial Decision

major_revision
