"""Create final report from archived solver records and postprocessed complex values."""
from pathlib import Path
import json,csv
P=Path(__file__).resolve().parent;E=P/'evidence'
s=json.loads((E/'summary.json').read_text());checks=json.loads((P/'postprocess_checks.json').read_text())
strict=s['strict_1e6_completed'];completed=s['completed_at_requested_tolerance']
if strict:
 outcome='已取得10 GHz有限CFRP板的原生端口输出，并达到本轮1e-6代数残差目标；尚未完成空间网格验收。'
elif completed:
 outcome='已取得10 GHz有限CFRP板在原始默认容差0.003下的原生端口输出；本轮严格1e-6残差验收仍未通过。结果仅为初步场响应，尚未完成空间网格验收。'
else:
 outcome='本轮未取得可接受的10 GHz最终端口输出；保留全部失败及停止记录，不把中间迭代值画作场解。'
labels={'double':'默认盒/双精度BiCGSTAB','box035':'0.35λ盒/双精度BiCGSTAB严格档','gmres':'默认盒/双精度RGMRES','gmres_box035':'0.35λ盒/双精度RGMRES','box035_default':'首次默认容差输出档（输入错误）','box035_original_tol':'0.35λ盒/原始默认容差输出档'}
lines=['# 10 GHz 有限CFRP板求解恢复与不收敛诊断','',f'2026-11-16。**{outcome}**','',
'全部仿真在已授权服务器10.193.7.34完成。本地仅修改代码、校验数据与绘图；没有改MTL或拟合材料、源负载。','',
'## 1. 为什么上一轮没有收敛','',
'上一轮在900.95 s触发外部时间预算，只有10次BiCGSTAB迭代，末归一化残差1.19424，未达到当时默认0.003。原生峰值内存8.341 GB，没有内存耗尽记录。因此直接原因是迭代在时限内未解到所需精度，不是已证明该物理模型无解。','',
'本轮仅增加双精度未改善早期轨迹；将MLFMM盒尺寸从0.23λ增到0.35λ后，残差下降明显改善。盒尺寸控制求解器分组、近/远场划分及稀疏近场预条件结构，**没有改变物理板宽或三角网格**。近场条目约5894万→1.357亿，LU因子条目约4.527亿→10.588亿。该对照支持求解对分组/预条件敏感；不能据此把误差唯一归咎于某一个物理机制。','',
'更换为RGMRES没有改善这次10 GHz计算。两档RGMRES均按观察到的不良进展提前停止，不能把短程停止说成数学上不可能收敛。1 GHz小控制已确认该算法在安装的FEKO2020中正常启用，与此前严格BiCGSTAB四负载电流最大复差0.0122%，但这不保证10 GHz同样有效。','',
'## 2. 本轮设置与实际结果','',
'冻结：1.8 m四根PEC线、半径0.55 mm；对内距2.2 mm、对中心距20 mm、高4 mm；均匀εr=2.5；100 Ω差分端接、1 V戴维南源、三段桥线；有限1.8 m×1 m CFRP板，厚1.3 mm、σ=16500 S/m，原生DI/DL/SK薄层。521472三角面、每根主线950段，原生总未知量784960。所有有效控制的CFM与物理输入保持一致。','',
'| 控制 | 用时 (s) | 最后残差 | 迭代/重启次数 | 结果 |','|---|---:|---:|---:|---|']
for r in s['cases']:
 mode=r['name'].replace('tds_10GHz_','');hist=r['residual_history'];res=r['last_residual']
 if not r['geometry_tolerance_unchanged_verified']:state='设置错误，迭代前退出，排除'
 elif r['strict_1e6_target_met']:state='达到1e-6；不代表空间收敛'
 elif r['solver_equation_target_met']:state='仅达到原始默认容差；初步结果'
 elif r.get('stop_audit'):state='无效控制提前停止，无端口结果'
 else:state='未达到目标，无可接受端口结果'
 lines.append(f"|{labels[mode]}|{r['seconds']:.2f}|{res:.6g}|{hist[-1]['iteration']}|{state}|" if res is not None else f"|{labels[mode]}|{r['seconds']:.2f}|—|0|{state}|")
lines += ['', 'BiCGSTAB迭代编号与RGMRES重启编号的工作量不同，不应直接比较次数判断速度。严格档初始3600 s上限在观察到明确进展后自适应延至10800 s，原场进程未重启、残差目标未放宽。输出档独立沿用原始0.003容差，不算严格验收通过。该追加控制与预算延长均在运行中决定，非预注册方案。', '',
'一次输出档启动错误将EG模型几何容差误改成0.003，8.06 s后报ERROR240；其输入和日志完整保留。新命名输出档恢复几何容差1e-6，并增加逐字段断言。最终收集器独立检查所有PRE的EG几何字段；失败档不作为同物理场对照。', '',
'![残差](figures/solver_residuals.png)', '',
'## 3. 10 GHz 最终端口结果', '']
if completed:
 lines += ['定义：NEXT/FEXT分别为受扰对近端/远端差模电压除以驱动对近端实际差模电压；显示20log10|比值|，不是直接把1 V开路源作分母。完整复数值在`comparison_10GHz.csv`和`evidence/responses.csv`。', '', '| 方法/求解档 | NEXT (dB) | FEXT (dB) |', '|---|---:|---:|']
 comp=list(csv.DictReader((P/'comparison_10GHz.csv').open(encoding='utf-8-sig')))
 for method in dict.fromkeys(r['method'] for r in comp):
  rr={r['response']:float(r['dB']) for r in comp if r['method']==method}
  label=method.replace('FEKO_box035_original_tol','FEKO默认容差初步结果').replace('FEKO_box035','FEKO严格残差档').replace('dg50','DG50–MTL').replace('gi','GI–MTL')
  lines.append(f"|{label}|{rr['NEXT']:.6f}|{rr['FEXT']:.6f}|")
 lines += ['', '![NEXT FEXT](figures/cfrp_next_fext_with_10GHz.png)', '', '高频只显示真正完成的孤立场频点；没有插值补造完整扫描。旧低频47点和1/3 GHz数据来源及哈希另存`reused_comparison_manifest.json`。GI/DG50曲线是既有模型外推，未按本轮场响应调整。']
else:lines += ['本轮没有满足各自预定终止条件的最终场输出，不提供伪造的10 GHz NEXT/FEXT数值。']
lines += ['', '## 4. 结论边界与证据', '',
'方程残差收敛不等于空间网格收敛，也不等于弱串扰具有同等相对精度。本轮没有更换三角面/主线离散，没有验证SK薄层在10 GHz的几何适用性，不能据单点宣布MTL物理失效。GI的局部无限横向地、DG50约65 mm等效带和FEKO1 m有限板的横向边界也不完全相同。', '',
'10 GHz背景波长约18.96 mm，板厚1.3 mm、最大三角边约3.788 mm。薄层近似仍需独立判断；它尚未被证明是此次迭代停滞的唯一原因。经典稠密MoM估算约4.59 TB，故未尝试直接装入当前1 TB服务器。', '',
f"原生证据包`evidence.zip`，逐文件校验{checks['verified_files']}项；`evidence/summary.json`保存每档残差序列、控制设置、停止审计和预算扩展记录。`closure.json`核查本轮进程退出；无自动重提、无新增频扫。", '',
'如果原严格档结果中残留旧3600 s预算标志，应结合`box035_extension.json`阅读：原Python控制器在扩展监视期间暂停、随后恢复写出结果。保留原始标志，不隐去；实际是否完成由原生Finished、返回码、残差和扩展审计联合判断。', '',
'[Altair MLFMM收敛控制](https://2025.help.altair.com/2025/feko/topics/feko/user_guide/appendix/how_tos/convergence_mlfmm/improve_convergence_mlfmm_feko_c.htm)；[SK薄层适用条件](https://2021.help.altair.com/2021/feko/topics/feko/user_guide/appendix/editfeko_cards/control/card_sk_isotropic_feko_r.htm)。本次卡片及API按已安装2020版本核对，未注入新版本专用选项。','']
(P/'REPORT.md').write_text('\n'.join(lines),encoding='utf-8')
print(outcome)
