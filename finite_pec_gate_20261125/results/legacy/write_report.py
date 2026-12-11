"""Local result summarization only; no EM assembly or solves."""
from pathlib import Path
import json,csv
P=Path(__file__).resolve().parent;R=P/'results'
s=json.loads((R/'implementation_summary.json').read_text());coarse=s['runs']['smoke_r2'];fine=s['runs']['quad_q2'];geom=json.loads((R/'api_final_geometry.json').read_text())
report=f'''# 新推导的代码实现及首次检查

2026-11-25。**已完成可运行的有限材料—线电流联立原型，实施恒等检查通过；物理精度尚未通过，不能替代旧算法。** 所有新数值运行在授权服务器DESKTOP-730NDTB完成。本地只编辑、语法检查、后处理及归档核验。

## 1. 实现了什么

采用A=K+M母系统：自由空间迟滞核保留全部线—线、线—板及板—板耦合，材料通过体本构质量矩阵进入系统。四个竖直接地线端迹与板体电流用共同复合基连接；八个实际50Ω加载臂与原线束几何保留。

没有PEC镜像、另加端部L、从MTL提取的端口材料增量或FEKO调参。旧模型及其四板结果保持不变。`layered.py`还给出独立均匀无限层的TE/TM反射谱核及准静态GI极限，它没有被用于替代有限板接触求解。

当前离散共{geom['unknowns']}未知量：{geom['wire_unknowns']}个全长线/端部模式，{geom['independent_plate_unknowns']}个独立板通量。板体仅{geom['cells']}个体元，厚度方向2层。材料界面保留独立半面通量和跳变电荷。该分辨率不能可靠表示高导电板趋肤、局部接触扩散及全部宽频相消条件。

接触端迹采用面积πr²的等面积方片，r=55µm；它是明确的细线约化，尚未验证为精确圆柱接头。体/面场积分为可加密中点求积，静态自项积分、材料质量矩阵和辐射角积分另行处理。详细数学对应见[IMPLEMENTATION.md](IMPLEMENTATION.md)。

## 2. 已运行的检查

首次完整运行覆盖PEC、AA、CC、AC、CA，1MHz/100MHz/1.5GHz，各含DM和CM，共30行。随后在相同电流基下将体/面积分子划分从1加到2，检查PEC与CC，共12行。最终API另算100MHz的CC，核对电流、电荷数组与已有端口结果一致。

| 检查 | 实测值 |
|---|---:|
| 线—板接触端迹抵消 | {geom['contact_trace_relative']:.3g} |
| 全局散度积分相对误差 | {geom['net_divergence_relative']:.3g} |
| 散度一阶矩连续性相对误差 | {geom['divergence_first_moment_relative']:.3g} |
| 完整求解/同系统Schur差，粗积分 | {coarse['max_Schur_difference']:.3g} |
| 同上，积分加密 | {fine['max_Schur_difference']:.3g} |
| 最大功率平衡相对误差，粗积分 | {coarse['max_power_balance_relative']:.3g} |
| 最大功率平衡相对误差，积分加密 | {fine['max_power_balance_relative']:.3g} |
| 独立三维高斯积分对材料二次型的最大误差 | {s['constitutive']['max_independent_volume_energy_relative']:.3g} |
| 最终电流/电荷输出接口的端口重放差 | {s['final_api_port_replay_relative']:.3g} |

同时核对Hertzian偶极辐射解析值、层状核互易、均匀匹配反射为0、GI谱积分核退化，以及标量/等向张量一致性。全部实际门槛和原始行在results/各complete、checks、kernel_checks JSON中，没有用这些数值恒等代替物理验证。

辐射实部采用Maxwell远场横向Gram恒等式求积，没有裁剪特征值或加拟合阻尼。完整弱式与远场辐射实部差别仍保留：粗积分最大{coarse['max_weak_vs_farfield_radiation_difference']:.2%}，积分加密后最大{fine['max_weak_vs_farfield_radiation_difference']:.2%}。这表明当前积分误差方向改善，但仍不能声称收敛。

## 3. 不能忽略的失败与物理差距

第一次启动在记录场/系统同名字段时退出；r1完成全部粗计算，但完整/Schur差1.726e-7未过原1e-7门槛，原结果保留。r2增加补偿复数残差的迭代改进，没有改物理矩阵。归档中的两套已加载PEC/CC矩阵逐元素最大变化均为0，详见results/implementation_summary.json。

**即使实现检查通过，当前物理预测仍未过关：** 相同基函数的积分加密最大改变幅度{s['quadrature_max_abs_dB_change']:.3f}dB、相位{s['quadrature_max_phase_change_deg']:.2f}°。体网格、接头与线模式还没有独立空间收敛。

与可直接复用的1MHz FEKO诊断比较如下（只作问题暴露，不作精度验收）：

| 当前积分加密CC，1MHz | 原型(dB) | FEKO(dB) | 幅差(dB) | 相差(°) |
|---|---:|---:|---:|---:|
'''
for row in csv.DictReader((R/'unvalidated_reference_diagnostic.csv').open()):
    if row['run']=='quad_q2':
        report+=f"|{row['mode']} {row['channel']}|{float(row['prototype_dB']):.3f}|{float(row['FEKO_dB']):.3f}|{float(row['error_dB']):+.3f}|{float(row['phase_error_deg']):+.2f}|\n"
report+='''
共模仍比FEKO高约20.6dB，偏差不能包装成可以接受。当前板网格、接头场和积分分辨不足是明确存在的问题，但尚未排除其他接头/算子离散问题。不能把全部偏差直接归结为材料本身，也不能仅加密频点而跳过空间检查。

因此本交付是新母系统的代码原型，**不是新模型的物理验证完成**。下一步应先做有限PEC的板面/接头空间与近奇异积分收敛，再测试均匀CFRP及异质界面；当前不应直接跑100点并将其当论文主结果。

## 4. 使用与文件

入口[run_project.py](run_project.py)，配置[config_smoke.json](config_smoke.json)。仅在授权服务器执行，例如：

```powershell
python -X utf8 -u run_project.py --config config_smoke.json --output new_run_name
```

输出前缀已经存在时拒绝覆盖。`solver.py`支持完整加载求解及同系统板块消元检查；返回八端口S、DM/CM传递比、板面通量、体元中心电流及体电荷。

模块：[几何与接头](geometry.py)、[材料本构](materials.py)、[全长动态场](kernels.py)、[加载求解](solver.py)、[均匀层状核/GI极限](layered.py)。旧执行版本和失败记录在同目录及[EXECUTION_NOTE.md](EXECUTION_NOTE.md)，避免静默覆盖研究历史。

运行环境：Python {python}、NumPy {numpy}、SciPy {scipy}；依赖[requirements.txt](requirements.txt)。所有新求解有服务器身份保护，不能在本地绕过。

原始结果：[results.zip](results.zip)、[实现汇总](results/implementation_summary.json)、[积分变化](results/quadrature_changes.csv)、[未验证参考诊断](results/unvalidated_reference_diagnostic.csv)。核验见verification.json与本地analysis_manifest.json。已确认本轮服务器目录没有遗留运行/暂停进程。
'''.format(**s['runtime'])
(P/'REPORT.md').write_text(report,encoding='utf8')
print('REPORT.md written; physical accuracy remains NOT validated.')
