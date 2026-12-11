# Rotgerink Fig.6 FEKO 重建

先读REPORT.md、SETTINGS_MAP.md和STATUS.md。本轮计算已结束；作者FEKO工程未公开，不能将本目录称为完全相同的原工程。

## 最终结果

- `figures/feko_paper_comparison.png/.pdf`：论文可辨识FEKO曲线点、本次FEKO、既有MTL与五点板面网格检查。
- `figures/fig6_feko_overlay.png`：原始论文图像与本次场解叠加。
- `responses.csv`：101个直接解的复数NEXT/FEXT、端口状态、功率和运行时间。
- `paper_comparison.csv`：与原图相同频率的直接解比较；低频25点/配置。
- `summary.json`：全部数值统计与判据。
- `evidence/sha256_manifest.json`：原生证据的公开SHA-256索引；`verification.json`为本地完整931文件核验结果。

## 运行路径

1. `probe_tds_mesh.lua`使用安装版本官方示例确认DI/DL/SK与CFM语法。
2. `campaign.py`的普通PRE直接DR尝试失败；`retry_imported_mesh.py`改为CFM导入。随后MPI交互等待被停止。失败文件和日志均保留。
3. `run_attempt3.py`复制已正确的CFM/PRE，调用`campaign_single.py`完成11个单进程先导解。
4. `sweep.py`在三个预定局部网格检查全部通过后，生成固定47点曲线清单；完成90个新解，复用6个先导频点。无需重新生成地板网格。
5. `bundle.py`仅归档，不删除。所有新数值求解均在已授权服务器进行。
6. 本地`digitize_feko.py`仅处理论文图像；`analyze.py`读取场解并绘图；`write_report.py`生成报告。没有本地场或MTL求解。

本地后处理命令：

```powershell
python nonideal_ground_rotgerink2021/paper_feko_reproduction_20261114/analyze.py
python nonideal_ground_rotgerink2021/paper_feko_reproduction_20261114/write_report.py
```

前提是本目录evidence和相邻`paper_reproduction_20261114/evidence/results/`已有归档结果。脚本不会触发场求解。

如另获授权复算，应在服务器**新目录**复制已归档的`evidence/attempt3/field`和`evidence/curve/field`内PRE/CFM输入，以对应jobs.json核对SHA后运行`runfeko.exe <stem> --execute-prefeko -np 1 --use-gpu 0`；不要重用旧launch日志或把失败的普通PRE直接DR生成器当成最终入口。源、负载和材料不得拟合。

原始压缩包及机器进程清单留在本地/服务器，不进入公开Git；原生科学输入、复数结果与哈希索引保留。150–250MHz额外检查和文档公式未解释项见HIGHBAND_READOUT.md，不据此自动重跑。
