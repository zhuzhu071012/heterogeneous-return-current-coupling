# 非理想结构地：Rotgerink 2021 共同基线

**2026-11-12最新：** PEC输入审查完成，地材料增量仍未通过网格可靠性检查。实体HFSS初始网格60分钟预算停止，未得到场解，实际曲面控制报告2→18 µm；暂停当前全波路线，DG/GI与原门槛不变。[本轮最终报告](pec_solid_20261112/REPORT.md)。全部作业退出，78个证据文件已核验。

2026-11-11 晚更新。**DG完整电压交叉缺口已闭合，GI完整四导体端接已检查；完成35点DG/GI/PEC小频扫及12个两频点FEKO算例。独立场联合验收仍未通过：1 MHz主线电流通过本轮门槛，阻抗及31.08 MHz响应未全部通过，停止当前薄线网格加密。** 来源重建的GI仍不是作者勘误；有限板与局部接地尚未运行。

[本轮数值诊断与曲线](p0_terminal_validation_20261111/REPORT.md) · [独立FEKO最终结果与限制](feko_baseline_20261111/REPORT.md)。旧报告及下方初始执行文字是历史记录，接续以[STATUS](STATUS.md)为准。

本目录不继承旧 Gate 1/Gate 1.5 的材料和端接。旧 15 MHz 铜管端到端基准已经按独立验收未通过收尾，A/Zt/旧 MTL 冻结；本目录新程序不覆盖这些模块。

| 内容 | 入口 |
|---|---|
| 整个平台的简短技术总结 | [TECHNICAL_SUMMARY](../TECHNICAL_SUMMARY_20261111.md) |
| 主文逐节、图1–13、参数与缺项 | [PAPER_AUDIT](PAPER_AUDIT.md) |
| 引用[9]全文、n₁定义和GI来源重建 | [WEDEPOHL1966_AUDIT](WEDEPOHL1966_AUDIT.md)、[GI服务器核验](gi_retrieved/gi_results/checks.json) |
| 原式1–14、单位、代码映射、补充推导 | [EQUATION_TABLE](EQUATION_TABLE.md) |
| 候选科学问题、近邻、实验与停止条件 | [RESEARCH_PLAN](RESEARCH_PLAN.md)、[机器可读计划](research_plan.json) |
| 首轮服务器数值检查与未通过项 | [REPORT](REPORT.md)、[原始结果](retrieved/results_v4/implementation_checks.json) |
| 代码与冻结输入 | [baseline.py](baseline.py)、[config.json](config.json) |
| 多窗口接续 | [STATUS](STATUS.md)、[EVIDENCE_MANIFEST](EVIDENCE_MANIFEST.json) |

程序只允许在 `DESKTOP-730NDTB` 上进行数值求解。服务器工作目录 `F:/CodexResearch/nonideal_ground_rotgerink2021_20261111`。首次的源代码版本和全部失败日志位于 `retrieved/`。

后续修复必须新建版本/输出目录，不能直接重复 `server.ps1 -Action Run`：它会拒绝已启动的历史 campaign。执行新的数值检查前先读 STATUS。`baseline.py results_newname` 会在实现门槛未过时主动退出；现有81频点配置是待执行设计，不是已经生成的曲线。

GI明确假设下的来源问题已解决，原印公式及作者代码未知状态保留；`gi_source.py` 是有来源的重建版本，不是作者勘误。GI新作业目录为`F:/CodexResearch/rotgerink_gi_source_20261111`，本轮已结束。当前优先依赖为DG浮置参考的数值条件检查；不因此重开旧E2E大模型。
