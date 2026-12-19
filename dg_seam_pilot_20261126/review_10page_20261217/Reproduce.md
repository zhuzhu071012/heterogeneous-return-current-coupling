# 复核范围与复算入口

2026-12-17。本目录是独立的审稿附件。脚本从同级上层项目读取归档数据和函数，不启动 FEKO，不改稿件、求解器或归档表。再次运行会更新本目录的同名复算输出。

- [审稿意见](Review.md) 和 [逐式核算](Derivation.md)
- [被审 PDF](../paper_ieee_temc/TC_DG_MTL_IEEE_TEMC_10page.pdf) 的 SHA-256 为 13E6FEB102533945CBE0A7E6F60AA2ABA0FE1CFFB12AD038B39AB5ED61AE7F0C
- [原始数据及计算脚本](../campaign_1p5mm_al6061/) 与 [纵向和横向核心函数](../tc_dg_mtl.py)

## Windows PowerShell

从当前项目根目录运行。Python 环境需包含 NumPy、SciPy、pandas、Matplotlib，绘图使用本机 Microsoft YaHei。无需运行原项目的批量计算入口。只核对原始误差表和 IFFT 时可以单独执行 check_data.py。

~~~powershell
Set-Location -LiteralPath 'E:\Document_E\我的论文\Heterogeneous Material Interface Return-Current Coupling\dg_seam_pilot_20261126\review_10page_20261217'
python -B test_discretization.py
python -B test_controls.py
python -B test_peec_ports.py
python -B check_currents.py
python -B check_data.py | Set-Content -Encoding UTF8 verification.txt
python -B plot_review.py
~~~

| 脚本 | 做了什么 | 保存结果 |
|---|---|---|
| [test_discretization.py](test_discretization.py) | 状态矩阵指数检验式（12）（13）。用原模型复算 S1、S2、M2、M3、M4，先断言主程序复数结果与归档相符，再单独更换片心或屏蔽不同站之间的互感。在 10、100、300 MHz 另算 S1、S2 的 28、36 站网格。 | [420 个配置频点](discretization.csv)，矩阵误差见控制台 |
| [test_controls.py](test_controls.py) | 比较固定横向电流下的磁能、不同参照高度和四套横向网格。补入 ±37.5、±42.5 mm 消除桥边切分误差。最后一组把中心抽头联接范围恢复为 5 mm，按条宽分流。 | [112 个配置频点](grid_controls.csv)，磁能与参考高度见控制台 |
| [test_peec_ports.py](test_peec_ports.py) | 调用原 PEEC 降阶类，在函数返回时读取同一次求解的节点电位与端臂电流，导出两个电压参考面。表 VI 的电压定义标记为 table_VI，主文的端口定义标记为 table_IV_port。 | [7 个模型 × 6 个频点 × 2 种电压定义](peec_ports.csv) |
| [check_currents.py](check_currents.py) | 读取六份 FEKO LZ 输出，核对加载端口。每个 2 × 5 mm 桥用八个等面积三角形上的复电流密度求平均并乘以桥宽，与对应 TC 条带复数积分比较。另算半距形心。 | [16 个桥截面](bridge_currents.csv) |
| [check_data.py](check_data.py) | 用算例、模式、实际频率精确匹配复数数据。重算 7 组新细网格的原始散射列。分别按正文和 E6 的 S1 网格比较 9 个检查点。使用逆实数 FFT 合成应用波形。 | [分例表](error_by_case.csv)、[网格检查](mesh_check.csv)、[汇总](verification.txt) |
| [plot_review.py](plot_review.py) | 按分段坐标和原频点复算数据作图。 | [复核证据图](review_evidence.png) |

## 指标与证据边界

定义 $D=20\log_{10}|H/H_{\rm ref}|$、$\phi=\arg(H/H_{\rm ref})$，相位取包裹后的主值并换算为度。逐频 CSV 保留有符号差，汇总 MAE 取绝对值再算算术平均。无频率插值、无拟合、无频点权重优化。对移桥实验，先在各模型内部取 M4 减 M2 的 dB 变化，再与 FEKO 的变化求差。

original 是论文主计算的横向积分片中心。centroid 仅将该中心改到半距区间形心。station_only 仅保留同一轴向站内的横向互感与自感。centroid_station_only 同时施加上述两项改变。站内各片作相同的轴向平移，站内距离不变，因此后两种结果相同是预期现象。M1 在算例名中表示偏心单缝，在参考网格列中表示基准网格。

复核分为三个层次。第一层是独立推导、状态矩阵指数、S 参数到加载电压的转换、频域误差和 IFFT。第二层是在原求解器中固定其余条件，逐项更换支撑、网格、互感或取样定义。第三层是追溯存档的 FEKO 参考、局部电流及计时。后两层共享原方法或原始数据，不能等同于独立的电磁求解器验证。

本次没有重跑 FEKO，没有复测服务器速度，没有开展新实测。未取得全部 345 个频点的原始求解文件。主频扫和应用部分主要从已导出的复响应开始复算，细网格的 7 组新散射列和 6 份 100 MHz 负载输出可进一步回到原始导出数据。未验证真实紧固件接触阻抗、各向异性材料、混合介质或车辆抗扰度。报告中的替代离散用于敏感性检验，不能作为新参考真值。
