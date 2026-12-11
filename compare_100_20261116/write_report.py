"""Write the completed comparison's settings, diagnostics and metrics."""
from pathlib import Path
import json

root=Path(__file__).resolve().parent
summary=json.loads((root/'summary.json').read_text())
diagnostics=summary['diagnostics']
lines=['# FEKO、DG-MTL、GI-MTL 的 100 点对照','',
       '2026-11-16。对象为前半铝、后半 CFRP 的理想拼接地板，频率为 1–250 MHz 线性等间隔 100 点。主图包含 NEXT/FEXT 幅度和相位，另附相对 FEKO 的幅相误差。','',
       '![三方法幅相对照](figures/FEKO_DG_GI_1_250MHz_100points.png)','',
       '## 设置与方法边界','',
       '地板 240×120 mm、厚 1.3 mm，中央拼接。两线对各长 200 mm、离板 4 mm，单线半径 0.55 mm，对内距 2.2 mm、对中心距 20 mm。主线 PEC，空气背景，差分负载 100 Ω，主扰近端 1 V 串联 100 Ω。铝和 CFRP 电导率分别为 3.5e7 和 16500 S/m。接缝采用理想连接，CFRP 采用各向同性等效。','',
       'FEKO 使用与前轮相同的 M1 网格和 SK3 有限厚度表面阻抗，100 个主曲线频点均为直接单频场解。另在五个主曲线频点完成 M0 网格控制。','',
       'DG-MTL 为原方法两段各 100 mm 的级联，92 根地圆柱覆盖 119.6 mm，采用原外端浮置星形闭合。模型中的地圆柱内部阻抗及几何参数保持前轮数值。','',
       'GI-MTL 为两个局部均匀平板 GI 段的级联。每段地阻抗采用已有 Wedepohl 来源重建公式，有限厚度、无限平板，忽略提取中的位移电流。界面四根线的参考电位和 V/I 连续。该近似未包含有限板边缘与真实异质界面散射。图例标记为 GI-MTL (cascaded)。','',
       'NEXT/FEXT 均按实际主扰近端电压归一化，保存复数电压串扰比。相位主图采用展开相位，相位误差采用包裹复比相位。参数由冻结设置给定。','',
       '## 相对 FEKO 的逐点误差统计','',
       '| 方法 | 通道 | 平均绝对幅差 dB | 最大绝对幅差 dB | 平均绝对相差 ° | 最大绝对相差 ° | 1 dB / 10° 达标点数 |',
       '|---|---|---:|---:|---:|---:|---:|']
for row in summary['errors']:
    lines.append(f"| {row['method']} | {row['channel']} | {row['mean_absolute_magnitude_error_dB']:.3f} | {row['max_absolute_magnitude_error_dB']:.3f} | {row['mean_absolute_phase_error_deg']:.3f} | {row['max_absolute_phase_error_deg']:.3f} | {row['pass_1dB_10deg_count']}/100 |")
lines.extend(['','![相对 FEKO 的幅相误差](figures/errors_relative_to_FEKO.png)','',
       '## 数值检查与证据','',
       f"FEKO 共完成 {diagnostics['feko_completed']} 个场解，包含 100 个主曲线点和 5 个网格控制。原生警告数为 {diagnostics['feko_warning_count']}。五点、两通道局部网格检查通过 {diagnostics['mesh_passes']}/{diagnostics['mesh_checks']} 项，最大幅值变化 {diagnostics['max_mesh_magnitude_change_dB']:.4f} dB、最大相位变化 {diagnostics['max_mesh_phase_change_deg']:.4f}°。这属于五点空间离散敏感性检查，全频独立网格收敛及表面材料近似的体积模型对照尚未完成。",'',
       f"两种 MTL 端口实现的完整电压最大相对差为 {diagnostics['max_mtl_V_crosscheck']:.3e}，完整电流最大相对差为 {diagnostics['max_mtl_I_crosscheck']:.3e}。GI 均匀两段与原 P0 整段完整端点电压最大相对差为 {diagnostics['max_gi_uniform_V_crosscheck']:.3e}。",'',
       f"归档与服务器 SHA-256 一致，逐项核验 {diagnostics['hash_verified_files']} 个文件。全部主曲线具有 100 个相同频点，未用插值补充直接解。",'',
       '## 文件','',
       '- `comparison_complex.csv` 保存三方法完整复数结果。',
       '- `errors.csv` 保存逐点幅相和复数误差。',
       '- `mesh_controls.csv` 保存五点网格检查。',
       '- `summary.json` 保存统计及数值检查摘要。',
       '- `figures/` 保存 PNG 和矢量 PDF。',
       '- `evidence.zip` 与 `evidence/` 保存本轮原生证据、驱动和哈希。','',
       '服务器独立目录为 `F:/CodexResearch/heterogeneous_compare100_20261116`。'])
(root/'REPORT.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
print('REPORT WRITTEN')
