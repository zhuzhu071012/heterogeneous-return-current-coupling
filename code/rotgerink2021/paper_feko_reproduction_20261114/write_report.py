"""Build a concise evidence report from completed outputs; no simulations."""
from pathlib import Path
import json,csv
P=Path(__file__).parent;E=P/'evidence'
s=json.loads((P/'summary.json').read_text());v=json.loads((P/'verification.json').read_text())
rr=list(csv.DictReader((P/'responses.csv').open()));done=json.loads((E/'curve/done.json').read_text())
freq=json.loads((E/'curve/frequencies.json').read_text());res=json.loads((E/'curve/resource_before.json').read_text())
tab='\n'.join(f"| {'自由空间' if x['kind']=='free' else '单层CFRP'} | {x['count']} | {x['signed_median_dB']:+.4f} | {x['p95_absolute_dB']:.4f} | {x['max_absolute_dB']:.4f} | {'通过' if x['paper_p95_gate_pass'] else '未通过'} |" for x in s['paper_comparison'])
mesh='\n'.join(f"| {r['f_Hz']/1e6:g} | {r['M0_dB']:.5f} | {r['M1_dB']:.5f} | {r['delta_dB']:.5f} | {r['delta_complex']:.6g} | {'通过' if r['passed'] else '未通过'} |" for r in s['local_mesh_checks'])
passed=all(r['paper_p95_gate_pass'] for r in s['paper_comparison'])
status='两个可辨识原图段均达到预设p95≤1 dB图形门槛' if passed else '未全部达到预设p95≤1 dB图形门槛，不能称严格复现成功'
neg=s['negative_plate_loss']
lossnote='未发现负的板面总损耗。' if not neg else '发现以下频点板面损耗为负，须单列为薄层表示的物理限制，不能以无求解警告或NEXT网格稳定掩盖：\n\n'+ '\n'.join(f"- {r['f_Hz']/1e6:g} MHz，{r['level']}：{r['plate_loss_W']:.6g} W。" for r in neg)
report=f'''# Rotgerink 2021：原文参数下的 FEKO 重建

日期：2026-11-15。目录名保留启动日期20261114。对象是Fig.6自由空间与单CFRP地板的差分NEXT。原图横轴约0.1–250 MHz，但FEKO连续实线只可追踪至约150 MHz；本轮150–250 MHz单列为额外检查，不能算作者FEKO曲线复现。

**结果：已在授权服务器按原文公开参数取得FEKO直接场解；{status}。** 本次采用显式有限三角面各向同性薄介质层，与此前无限分层GF模型有区别；未改MTL、拟合材料/源/端接或延时。

## 设置和可重建范围

- 1.8 m、四根PEC主线，r=0.55 mm，线对内间距2.2 mm、线对中心间距20 mm、高度4 mm；背景epsilon_r=2.5。
- 每对两端100 ohm差分端接，近端1 V串联源，无实测巴伦的450 ohm共模支路。
- CFRP：1.3 mm、16500 S/m，FEKO2020 DI/DL/SK type4薄介质层，板面1.8 m×1 m。
- 板面范围采用原文**实测板**尺寸，是明确记录的仿真重建假设；作者FEKO板面范围、网格、端部桥线、版本和频率数组未公开。桥线55 um/3段是本次选择。地层epsilon_r=2.5、mu_r=1为辅助设定。不能声称全部原工程设置一致。
- 仅31.08 MHz增加有限PEC板控制，不能将其写成原文铝板完整复现。

逐项来源与输入映射见[SETTINGS_MAP.md](SETTINGS_MAP.md)。[原始协议](PROTOCOL.md)和[曲线协议](curve_protocol.md)均在相应求解前冻结。

## 完成的计算

11个先导场解，后续{done['cases']}个新场解；共{s['solved_cases']}个独立单频结果。自由空间与CFRP主曲线各{len(freq)}点，其中6个与先导相同输入的结果直接复用；另有5个频点的CFRP两档地板网格控制、31.08 MHz两档有限PEC控制。所有频点由FEKO直接求解，未用MTL/插值生成场解。

M0/M1板面分别4374/6720三角面；主线与桥线固定1292段。先导最多两项并发，曲线最多8个单进程FEKO并发；物理服务器{res['physical_cores']}核，曲线开始时空闲内存{res['free_GiB']:.1f} GiB。后续曲线运行耗时{done['seconds']/60:.2f}分钟（含导出），本轮成功场解运行时间之和{s['total_solver_seconds']/3600:.3f}单进程小时；最大单例FEKO峰值{s['max_peak_MiB']:.1f} MiB。时间和内存仅代表本轮机器/设置。

## 论文FEKO实线比较

原图黑色实线是CFRP FEKO，绿色实线是自由空间FEKO；GI圆圈、DG加号、解析MTL虚点线不是本次数字化目标。25个低频间隙列由图像标定确定，先前47像素间隔的选点经目视发现混入标记后已修正为图像测得46.2像素周期，旧选择完整保留；选点不使用任何本次场结果。

对可辨识原图段的**相同频率直接场解**比较：

| 配置 | 点数 | 本次−原图的中位幅差 (dB) | 绝对幅差p95 (dB) | 最大绝对幅差 (dB) | 原图段门槛 |
|---|---:|---:|---:|---:|---|
{tab}

数字化频段约{s['paper_comparison'][0]['fmin_Hz']/1e6:.3f}–{s['paper_comparison'][0]['fmax_Hz']/1e6:.3f} MHz。原图线宽、压缩和重叠带来不确定度，不能将上述值当成作者原始复数数据误差。高频给出完整原图叠加，但窄陷波深度受本次47点采样和未知作者频率数组影响，不强行逐点认定峰谷深度已恢复。150 MHz以上原图主要保留MTL虚线/圆圈/加号，不能替代FEKO原始数据；见[高频线型复核](HIGHBAND_READOUT.md)。

![NEXT对比](figures/feko_paper_comparison.png)

![原图叠加](figures/fig6_feko_overlay.png)

## 本次板面网格诊断

| MHz | M0 NEXT (dB) | M1 NEXT (dB) | 幅差绝对值 (dB) | 复数NEXT差 | 联合门槛 |
|---|---:|---:|---:|---:|---|
{mesh}

门槛：幅差≤0.2 dB，并且复数NEXT差≤max(2e-7,2%×|NEXT_M1|)。{'全部五点通过' if s['all_mesh_checks_pass'] else '并非所有点通过'}。这是板面离散的局部NEXT检查，不替代完整主线/桥线/有限板尺寸收敛、历史Zin/电流联合门槛或全系统物理验证。未通过原图门槛与通过局部网格门槛可以同时成立。

## 功率与材料表示检查

{lossnote}

原生.out中的板面损耗和总激励功率已保存在responses.csv，不以无警告代替物理核验。[Altair薄各向同性介质层文档](https://2025.help.altair.com/2025/feko/topics/feko/user_guide/appendix/editfeko_cards/control/card_sk_isotropic_feko_r.htm)给出单层近似

`Zs = beta / [2*j*omega*(epsilon-epsilon_env)*sin(beta*d/2)]`，`beta=omega*sqrt(epsilon*mu)`。

额外服务器脚本`tds_formula_check.py`直接代入上述2025文档表达式，在208/212/225/250 MHz得到负的实部，250 MHz为-0.00652712 ohm。**但是实际FEKO2020的250 MHz M0输出板面损耗为正（8.0246e-7 W）**，因此没有证据将文档表达式的负实部直接等同于求解器实际负耗散。当前没有导出内部等效表面阻抗，文档公式与实际版本输出的对应关系未闭合；该额外检查仅作为未解释记录，不能作为FEKO或论文失效结论。未据此修改材料、删除数据或扩大仿真。实际2020语法由安装示例导出；作者具体卡片未提供，本次明确标为公开描述下的一种重建。原图也未展示上述高频点的FEKO实线。

## 目前能说明什么

1. 过去无限GF地层的FEKO工程不能直接宣称就是原文有限薄介质层仿真。本轮已按原文公开描述重新实现地板表示，而不是只替换绘图名称。
2. 结果必须区分：原图幅值重建、网格敏感性、以及与现有MTL的差异。本轮未调参让三者重合。
3. 即使原频段曲线接近，也不能将0.1–250 MHz证据推广为1 MHz–20 GHz物理验证；此前GHz段差异仍是另一个问题。
4. 未恢复作者未公开的网格和端部工程，未复现原文全部单/双板图，也未开展新的材料拟合或复杂路径计算。

## 复用与证据

- `responses.csv`：所有NEXT/FEXT、驱动电压、四个端口电流及Zin的复数值；当前图只看幅值。
- `paper_comparison.csv`、`summary.json`：相同频点的原图比较和五点网格判据。
- `evidence/attempt3`、`evidence/curve`：原生PRE/CFM/FEK/BOF/OUT、负载复数导出、逐例结果和运行日志。
- 原始失败的PRE直接DR尝试及MPI凭据等待尝试均保留，没有用失败档证明收敛。
- `verification.json`核对{v['verified_files']}个归档证据SHA-256；压缩包SHA-256：`{v['archive_sha256']}`。
- 服务器目录：`F:/CodexResearch/rotgerink_paper_feko_20261114`。本轮全波计算均已结束；不自动重提、无限加密或修改已冻结MTL。
'''
(P/'REPORT.md').write_text(report,encoding='utf-8')
(P/'STATUS.md').write_text(f'''# 状态：已完成，停止本轮计算

2026-11-15：成功场解{s['solved_cases']}个，自由空间/CFRP各{len(freq)}点。{status}。五点板面网格{'通过' if s['all_mesh_checks_pass'] else '未全部通过'}；这不等于整个模型独立物理通过。详见REPORT.md、summary.json、SETTINGS_MAP.md。

服务器 `F:/CodexResearch/rotgerink_paper_feko_20261114`；日志、失败试算和复数数据完整保留。无待完成FEKO任务，不重提已有launch日志。旧MTL/GI/DG及20 GHz数据不改。下一步由用户决定，不自动新增全频加密、材料/端接拟合、HFSS或旧E2E。
''',encoding='utf-8')
print(status)
