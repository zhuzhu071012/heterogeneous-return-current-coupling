# 加桥线网络后的完整结果

频率 1 MHz–2.5 GHz，100 个原始线性频点；AA 全铝、CC 全 CFRP、AC 铝→CFRP、CA CFRP→铝。三个主对照是 FEKO、DG-MTL + bridge L、GI-MTL + bridge L。

FEKO 使用原来已含桥线的 400 个直接解，本轮未新增 FEKO。新增 800 组加桥线 MTL，另算 800 组零桥线对照。未调参。

**适用性限制：四种板材共用上一轮 PEC 镜像近似桥线电感网络，不是材料相关端部网络的独立验证。100 点不能精确定位全部陷波；原 FEKO 的局部网格检查不等于全频段收敛。**

![完整幅度总览](figures/amplitude_overview.png)

![完整包裹相位总览](figures/phase_overview.png)

## 全 100 点误差

相差为包裹复比相差的平均绝对值。复数 L2 为 ||预测−FEKO||₂/||FEKO||₂。深谷点未删除；dB/相位误差应与复数误差一起判断。

| 板材 | 加桥线方法 | 通道 | 平均绝对幅差 dB | 平均绝对相差 ° | 相对复数 L2 |
|---|---|---|---:|---:|---:|
| AA | DG-MTL + bridge L | NEXT | 4.211 | 13.685 | 35.35% |
| AA | DG-MTL + bridge L | FEXT | 3.286 | 14.466 | 35.23% |
| AA | GI-MTL + bridge L | NEXT | 3.337 | 12.502 | 29.33% |
| AA | GI-MTL + bridge L | FEXT | 2.814 | 13.394 | 33.34% |
| AC | DG-MTL + bridge L | NEXT | 4.263 | 13.483 | 35.14% |
| AC | DG-MTL + bridge L | FEXT | 2.818 | 13.041 | 31.68% |
| AC | GI-MTL + bridge L | NEXT | 3.510 | 13.119 | 29.63% |
| AC | GI-MTL + bridge L | FEXT | 2.756 | 12.926 | 33.81% |
| CA | DG-MTL + bridge L | NEXT | 4.293 | 13.957 | 35.51% |
| CA | DG-MTL + bridge L | FEXT | 2.817 | 13.037 | 31.68% |
| CA | GI-MTL + bridge L | NEXT | 3.334 | 13.394 | 29.33% |
| CA | GI-MTL + bridge L | FEXT | 2.756 | 12.926 | 33.81% |
| CC | DG-MTL + bridge L | NEXT | 4.439 | 14.716 | 35.56% |
| CC | DG-MTL + bridge L | FEXT | 2.308 | 11.780 | 28.55% |
| CC | GI-MTL + bridge L | NEXT | 3.345 | 13.634 | 29.79% |
| CC | GI-MTL + bridge L | FEXT | 2.533 | 12.313 | 33.83% |

## 验证与数据来源

服务器证据 817 项哈希通过；原 FEKO 400 份加载数据逐项核验来源哈希，并复算观测量，最大复差 1.351e-16。

数值检查：

```json
{
  "zero_bridge": {
    "NEXT": {
      "max_absolute": 5.444847267588977e-14,
      "relative_L2": 4.334493050478223e-12
    },
    "FEXT": {
      "max_absolute": 5.444332685971979e-14,
      "relative_L2": 9.762055782099569e-12
    },
    "drive_V": {
      "max_absolute": 2.025922647787432e-13,
      "relative_L2": 1.650409683316909e-14
    }
  },
  "implementation_max_relative": 2.340547747428485e-13,
  "max_boundary_residual": 1.758664766483143e-13,
  "all_finite": true
}
```

零桥线检查覆盖全部 800 组响应，模态/状态指数交叉检查覆盖四板材、两方法的 0/49/99 索引。已有 GI complex tanh 警告保留；所有输出有限，不能把这些代数检查当作物理模型验证。

主 PDF：four_boards_complete.pdf（四页，每板材 NEXT/FEXT 幅相四图）。前后比较 PDF：four_boards_before_after.pdf（四页，包含原理想端接）。

完整数据 comparison_complex.csv 共 1200 行，含实部、虚部、dB 和包裹相位。comparison_before_after_complex.csv 共 2000 行，另含原模型。Zin 的 dB 列表示 20log10(|Zin|/1Ω)，不作传输系数解释。四板材另有独立 CSV。

统计见 error_summary.csv、before_after_error_summary.csv、NEXT_FEXT_before_after_summary.csv、pointwise_errors.csv。800 组桥线节点状态保存在 evidence/states。

服务器目录 F:/CodexResearch/heterogeneous_bridge_full_20261123。本轮计算已结束。
