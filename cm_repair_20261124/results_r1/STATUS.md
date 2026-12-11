# 本轮状态

2026-11-24。全铝CM主峰问题的物理控制、修正及比较完成。119个新FEKO场解（含先导）、完整100点静态/动态Green、DG/GI自参考校正及9点收敛控制均已完成。不要重跑已有campaign。全部新数值求解均在10.193.7.34独立目录heterogeneous_cm_repair_20261124，本地仅后处理。

最终结果使用wire_sweep_r1.csv、matched_sweep_r1.csv；图为figures/CM_before_after.png和CM_corrected_magnitude_phase.png，报告REPORT.md，模型定义MODEL.md。r0各种原始中间结果保留，但hybrid_sweep.csv含已纠正的PEC参考坐标基错误，不得用于最终图；早期wire_sweep.csv动态核有微小内部辐射缺口，最终用r1。

三个CM主峰高度误差约1dB以内，峰位差0或25.2424MHz；剩余有限板深谷最大约5/10dB及31°相差。方法已超出原分段MTL，加入全长非局部动态Green反应网络；不是单端部LC，也没有FEKO拟合。仅全铝，未验证CFRP/接缝，未公平比较运行速度。

SSH导出中断已恢复，核实118主对照全部完成，无重复FEKO场解。最终能量检查无特征值裁剪。原始归档、哈希与进程结束状态见verification.json及结果包。
