# 参考求解数值加速的独立检查

本机MPI启动失败，serial BLAS环境设置未提速。阶段2原串行B2已完成全部91个新解；原控制器在B2结束后暂停，已启动B3场解继续运行，不影响已得数据。

为避免细网格参考的直接LU成本，尝试标准ACA矩阵压缩。早期FM:2与FM:3实际选择MLFMM，均在场求解前因近区矩阵过大退出，不能称ACA场结果。随后通过已安装CADFEKO2020官方API选择ACA并RunPREFEKO，原生导出FM:4:::0，格式以native_ACA_cards.json记录，不再猜数值标志。

真正ACA先导在12个预定频点分别算PEC/CC，同M2几何/网格对照已有直接LU。CM NEXT/FEXT最大幅差须≤0.02dB、相差≤0.2°，无原生警告，才允许将ACA用于M3/M4。DM全部保留但非本轮CM主门槛。若通过，再检查更细网格ACA误差设置稳定性；不能以低精度矩阵压缩代替空间收敛。若不通过，不拿它作参考。

来源：[Altair ACA说明](https://help.altair.com/feko/topics/feko/user_guide/solver_solution_methods/aca_feko_c.htm)。改动只涉及全波参考的数值解法，不改变几何、源/负载、材料、模型预测或原科学验收门槛。

最终结果：24个真正ACA先导均已导出，但默认ACA在同网格CM弱通道的最大幅差约40–41dB，ACA_final_gate.json passed=false。因此全部ACA结果排除出科学参考，没有以提速为由放宽门槛。最终B2/B3比较使用直接LU。B3直接LU全部完成；B4依保守否定停止规则未执行。
