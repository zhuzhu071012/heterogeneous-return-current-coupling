"""Generate a concise reproducible report only after full sweep verification."""
from pathlib import Path
import json,csv
P=Path(__file__).resolve().parent;E=P/'evidence'
s=json.loads((E/'execution_summary.json').read_text());d=json.loads((P/'postprocess_checks.json').read_text())
assert s['complete'] and s['accepted_exported_count']==200
cases=s['cases'];ten=next(r for r in cases if r['f_Hz']==1e10)
iterative=[r for r in cases if r['solution_method']=='MLFMM'];direct=[r for r in cases if r['solution_method']=='MoM']
peak=max(float(n) if u=='GByte' else float(n)/1024 for r in cases for n,u in r['native_peak_memory'])
warning_cases=[r['name'] for r in cases if r['warnings']]
lines=['# 有限CFRP板：0.1 MHz–10 GHz完整200点FEKO结果','',
'**200个对数频点均取得原生场解和四个负载的复数响应；没有用插值补齐。** 全部求解在授权服务器进行。用户明确解除人为运行时限，本轮未使用按分钟/小时停止的逻辑；物理设置和MTL参数未拟合。','',
'## 设置与求解条件','',
'沿用Rotgerink2021论文重建例：四根直线PEC导体，两对差分线，长度1.8 m，半径0.55 mm，对内距2.2 mm，对中心距20 mm，距板参考面4 mm；均匀背景εr=2.5。近端1 V戴维南源，各端100 Ω差分端接。三段PEC桥线半径55 μm。有限1.8 m×1 m CFRP板厚1.3 mm，等效各向同性σ=16500 S/m，FEKO原生DI/DL/SK薄层。作者未公开完整FEKO工程；三段桥线及采用测量板尺寸作为模拟域仍是重建假设。','',
'频率是已有无地板扫描的同一200点，0.1 MHz–10 GHz对数分布。主线分段max(320,ceil(10L/λ))；板采用冻结的随频率细化规则。10 GHz复制此前521472三角面、每根主线950段的确切CFM及物理PRE。相同几何不代表已经完成空间收敛。','',
f"本轮{len(direct)}点使用原阈值内直接MoM，{len(iterative)}点使用双精度MLFMM、0.35λ分组盒和1e-6残差目标。原生最大迭代数从500提高为5000；实际所有MLFMM接受点都达到目标。最多8个单核频点并行（较低频段2、高频段6），没有改变服务器MPI凭据或占用其他ANSYS任务。资源异常保护保留。",'',
'## NEXT / FEXT 完整曲线','',
'归一化保持不变：受扰近端/远端差模电压除以驱动近端**实际差模电压**，显示20log10|比值|。它与直接用1 V开路源归一化不同。','',
'![NEXT FEXT](figures/cfrp_next_fext_200_10ghz.png)','',
'| 10 GHz | FEKO | GI–MTL | DG50–MTL |','|---|---:|---:|---:|']
for ch in ['NEXT','FEXT']:
 v=d['NEXT_FEXT_10GHz'];lines.append(f"|{ch}|{v['FEKO'][ch]:.6f} dB|{v['gi'][ch]:.6f} dB|{v['dg50'][ch]:.6f} dB|")
lines+=['','与上一轮默认容差10 GHz点的比较，已确认板CFM相同、PRE除CG迭代控制卡外完全一致：','',
'| 响应 | 本轮严格档−旧默认档幅差 (dB) | 复数变化/严格档幅值 |','|---|---:|---:|']
for ch,r in d['strict_vs_default_10GHz']['responses'].items():lines.append(f"|{ch}|{r['strict_minus_default_dB']:.6f}|{r['complex_relative_change_to_strict']:.6%}|")
lines+=['','这项比较检查同一离散物理模型对迭代精度的敏感性，仍不代替独立网格对照。详细复数/相位变化保存在`strict_vs_default_10GHz.json`。']
lines+=['','![幅值差](figures/next_fext_magnitude_difference.png)','',
'幅值差是同频点两模型之间的差异，不是独立收敛真值给出的误差界。陷波位置偏移可造成很大的dB差，完整复数值及复数绝对差也一并保留。','',
'| 模型 | 响应 | 频段 | 点数 | 幅差绝对值中位数 (dB) | 最大值 (dB) |','|---|---|---|---:|---:|---:|']
for r in d['band_statistics']:lines.append(f"|{r['model']}|{r['response']}|{r['band']}|{r['count']}|{r['median_abs_dB']:.3f}|{r['max_abs_dB']:.3f}|")
lines+=['','## 两种地配置的共同频段','',
'![两个算例](figures/both_cases_next_fext_200_10ghz.png)','',
'无地板200点是已完成数据，本轮逐项核对其响应CSV和频点清单哈希后复用。无地板仍指均匀εr=2.5背景，不是εr=1真空。新增有限板与无地板采用同一200点，未额外重跑无地板模型。','',
'## 差分端口S参数','',
'![S第一列](figures/differential_s_column1_200_10ghz.png)','',
'四个端口分别为驱动近端、驱动远端、受扰近端、受扰远端，参考阻抗均100 Ω。仅有端口1激励，所以这是S矩阵第一列，不能称完整4×4矩阵、混合模S或ICM/IDM。', '',
'恢复关系为S11=2Vdrive−1，S21=−200Iload2，S31=−200Iload3，S41=−200Iload4（源开路电压1 V，电流方向以保存端口定义为准）。交叉检查NEXT=S31/(1+S11)、FEXT=S41/(1+S11)，MTL源端V_DM+100I_DM=1也通过。此代数检查不代替独立物理验证。','',
'## 时间、资源及证据','',
f"完整扫描墙钟用时{s['elapsed_s']/3600:.3f} h。10 GHz本身用时{ten['seconds']/3600:.3f} h，{ten['residual_history'][-1]['iteration']}次迭代，末残差{ten['last_residual']:.8g}。所有MLFMM点的最大末残差{max(r['last_residual'] for r in iterative):.8g}。单点原生峰值内存最大{peak:.3f} GByte（按FEKO日志单位）；这不是并行进程总峰值。",'',
f"FEKO警告/错误记录非空的已接受点数量：{len(warning_cases)}，列表见execution_summary。原生证据逐文件SHA256核验{d['verified_files']}项。每点PRE/CFM/OUT/BOF/STR、输入/启动/结果、迭代记录、四负载复数CSV和环境版本均保存。closure核对本轮进程退出。",'',
'完整复数结果：`comparison_next_fext.csv`、`differential_s_column1.csv`；原始端口：`evidence/responses.csv`及逐点loads.csv；带宽统计：`band_statistics.csv`。以前已完成的无地板200点保持原样复用，本轮没有重复仿真。','',
'## 结论适用范围','',
'本轮闭合的是完整200点的原生输出与求解器代数终止条件。没有完成全频独立空间网格检查，也没有确认SK薄层在最高频段的几何适用性。GI局部无限横向地、DG50约65 mm等效导线带与FEKO1 m有限板的横向边界不同，因此不能直接把所有差值归为某一MTL公式失效。','',
'200个对数点的最高相邻间隔约562 MHz，可能遗漏窄谐振。图中的折线只连接实际采样值。冻结MTL已经具有独立数值实现检查，但那不构成独立全波物理验证。后续是否需要更多场对照应依据这些结果决定，本轮不自动增加新的物理模型或频扫。','']
(P/'REPORT.md').write_text('\n'.join(lines),encoding='utf-8')
print(json.dumps({'count':200,'hours':s['elapsed_s']/3600,'ten_GHz_residual':ten['last_residual'],'warnings':warning_cases},indent=2))
