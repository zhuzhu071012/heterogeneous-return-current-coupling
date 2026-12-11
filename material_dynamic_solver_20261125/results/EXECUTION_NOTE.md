# 执行记录

首轮validate_solver.py完成核恒等和332未知量接头/守恒检查，并在第一频点首个加载求解后，因把场矩阵和完整材料矩阵的同名reciprocity_relative键同时传给dict构造而退出。源、启动、几何、核检查与日志保留。r1仅把前者记录为field_reciprocity_relative，使用新的smoke_r1输出前缀；未修改物理矩阵、数值积分或门槛。第一频点将重算，不启动FEKO。

r1完整粗网格计算保留：所有结果有限、最大功率不平衡2.89e-11，但完整/Schur系数差1.726e-7，未过原1e-7门槛，implementation_passed=false。r2保留原solver_r0_executed.py，在线性求解中增加带补偿复数残差的迭代改进及Schur乘积差的补偿计算，避免Windows longdouble可能等同double的问题。场矩阵、材料项、几何、积分与门槛均不变，使用smoke_r2新前缀。

r2通过原实现门槛：完整/Schur差9.886e-14，最大功率不平衡5.727e-12，加载物理矩阵未作参数调整。另在完全相同基函数下，体/面求积子划分1→2，弱式/远场辐射差从18.29%降为3.51%。此项仍未收敛，不能把implementation_passed当物理验收。后续只补充元数据和板内电流/电荷返回值，以最终API小检查核对输出契约。
