# 独立审查任务：材料—全长动态耦合模型为何未通过有限 PEC 对照

请作为电磁场数值方法与传输线建模审查者，独立检查下面的理论、代码和已有结果。先做静态审查及数据复核，不要直接调参拟合 FEKO，也不要默认上一位 agent 的推导、修复或误差归因正确。

## 1. 这是什么问题

项目最初希望用 MTL-DG / GI 快速预测金属—CFRP 拼接地板上方线缆的 NEXT/FEXT。普通分段 MTL 在 GHz 共模下出现较大偏差，因此尝试引入全长迟滞场耦合，同时让材料本构在建立方程时进入，避免“先算 PEC 端口结果，再加 GI/DG 端口经验增量”。

当前新实现已经采用显式细线电流与板体电流联立的线—体积分方程原型。请独立判断它与普通 MTL 的关系，不要因为项目背景就默认它仍是标准 DG-MTL 或天然具有 MTL 的速度优势。

物理结构：240×120×1.3mm 有限板，顶面 z=0；四根 200mm 主线构成两对线，线高 4mm。每对线在每端各经一个 50Ω 加载臂汇入共同点，再通过一根竖直导线直接接板，共四个接地点。研究差模/共模输入及 NEXT/FEXT，目标频段 1MHz–2.5GHz。具体尺寸、端口方向与归一化以生成代码和原生 FEKO 输入核对，不能只依赖文字描述。

用户要求的顺序是：先让新程序通过同几何有限 PEC 对照，再冻结几何、基函数、积分规则和求解流程，仅改变材料电导率。最新这一轮 PEC 仍未通过，所以新的冻结配对材料阶段没有启动；旧目录中存在的材料试算不能当作新版本已验证的证据。

## 2. 推导在哪里

完整母方程与理论边界：

`E:\Document_E\我的论文\Heterogeneous Material Interface Return-Current Coupling\material_dynamic_derivation_20261125\DERIVATION.md`

重点看第2–5节的式(8)–(21)：Maxwell 母方程、Galerkin 场矩阵、材料矩阵、接头和端口加载；第8节：Schur 消元、事后端口增量及重复计数；第9–10节：PEC 极限、稳定性、板厚近似与效率。第6–7节的无限层状核/GI 极限是另一条理论分支，不要未经核对就认为其全部已经进入有限板代码。

采用 e^(+jωt)，核心写法是：

    chi = sigma + jω(epsilon - epsilon0 I)
    g0(r,r') = exp(-jk0 R)/(4πR)
    K_ab = jω mu0 ∫∫ f_a(r)·f_b(r') g0 dV dV'
           + 1/(jω epsilon0) ∫∫ div(f_a)(r) div(f_b)(r') g0 dV dV'
    M_ab = ∫ f_a · chi^(-1) f_b dV
    [K + M + 50 P P^T] c = P e

代码还通过接头映射把板材料质量矩阵投影为 B^T M_plate B。PEC 分支直接令 M=0。请独立检查符号、4π、单位、分布散度、表面/端点电荷及这一离散 PEC 极限是否成立。

推导目录中的 symbolic_checks.json 只是符号恒等检查，不是物理验证。若需核对原 GI 来源，查 DERIVATION.md 第12节，以及：

`E:\Document_E\我的论文\Heterogeneous Material Interface Return-Current Coupling\code\rotgerink2021\EQUATION_TABLE.md`

`E:\Document_E\我的论文\Heterogeneous Material Interface Return-Current Coupling\code\rotgerink2021\PAPER_AUDIT.md`

如引用外部文献，请核实原文和适用条件，区分已有理论、项目近似和未经验证的推断。

## 3. 最新代码在哪里

当前工作目录是：

`E:\Document_E\我的论文\Heterogeneous Material Interface Return-Current Coupling\finite_pec_gate_20261125`

以下文件均位于该目录，必须沿实际 import 链检查：

| 文件 | 作用 |
|---|---|
| run_plate_finer_pec.py | 最新 3456 未知量的两个 GHz 点运行入口；读取基线配置后修改 mesh/wire，因此实际配置应看运行输出 |
| run_plate_cached_pec.py | 1648 未知量的前一层加密，四个诊断频点 |
| refined_geometry.py | RT0 体电流、面通量、界面半迹、四个线—板接头映射、散度与电荷 |
| legacy/wire_basis.py | 全长主线、加载臂和竖直接地线的真实几何及电流模式 |
| averaged_static_cached.py | 分布矩形子单元的静电 Coulomb 积分及等价缓存 |
| repaired_field.py | static_grams、dynamic_gram、assemble_repaired；静态与迟滞场矩阵 |
| legacy/kernels.py | 薄线核、旧自项核验、动态自余项及 radiation_matrix |
| legacy/materials.py | chi^(-1)、材料质量矩阵及 PEC 时 M=0 的分支 |
| legacy/solver.py | 加载、缩放求解、补偿残差、端口提取、CM/DM 与 NEXT/FEXT 归一化 |
| material_pairing.py | PEC 通过后才允许材料配对；核对配置、基函数、代码和 K 的哈希 |
| run_feko_slab.py / run_feko_isolation.py / run_feko_m4.py | 同厚度闭合 PEC 板的 FEKO 几何、导线/板面离散分离及 M4 参照 |
| feko_ref/frozen_campaign.py / topology.py / sp_export.py | FEKO 端口、S 参数导出、激励叠加和归一化，需要追踪其 dependencies |

旧原型在下面目录，仅用于追溯，不要把它误当最新修复版本：

`E:\Document_E\我的论文\Heterogeneous Material Interface Return-Current Coupling\material_dynamic_solver_20261125`

其中 IMPLEMENTATION.md 解释早期实现与推导的对应，但其中“近邻中点积分”等描述已被新静电实现部分替代。当前目录的 legacy 文件仍有部分被实际 import，不能因名字是 legacy 就跳过。

## 4. 已有证据及尚未解决的问题

先读当前目录的 REPORT.md、NUMERICAL_FIX.md、RUN_ROLES.md 和 PROTOCOL.md，再复核原始数据，不要仅复述报告。

历史诊断称：旧代码只积分自项、近邻互项却用中心点 1/R，导致互项违反 Cauchy–Schwarz 上界，电荷势能矩阵出现显著负特征值。新实现改用 Gaussian 变换计算分布子单元互作用后，负特征值降至舍入误差量级。请核查这一诊断和修复是否真实、充分，尤其是否真的积分了线性 RT0 密度，还是只准确积分了均匀子单元核。

最新两个 GHz 点，3456 未知量模型相对 FEKO M4 的 CM 差异（新程序减参考）：

| 频率 | 指标 | 幅差 | 相差 |
|---|---|---:|---:|
| 1.5GHz | NEXT | +0.72dB | -10.61° |
| 1.5GHz | FEXT | +2.36dB | -16.90° |
| 2.5GHz | NEXT | +2.70dB | -8.05° |
| 2.5GHz | FEXT | -0.92dB | -0.80° |

模型从1648→3456未知量仍可变化约8.46dB、27.28°；固定导线的 FEKO M3→M4 共模变化最大约0.36dB、2.38°。两边都不能视为已达到严格收敛门槛。此前控制导线离散的 FEKO 实验显示 CM 变化不足约0.07dB、0.5°，但这不自动证明新程序的导线基已经收敛。

数据入口：GHz_M4_comparison.csv、reference_isolation_comparison.csv、pilot_comparison.csv、final_PEC_status.json。模型实际配置/几何/残差检查见 plate_cached、plate_finer 及 results 中相应子目录。原生 FEKO 的 .pre/.cfm/.out、全部代码、配置和日志在 results 解压目录；manifest.json 可核对文件哈希，较大的服务器保留数组见 remote_retained_arrays.json。

目前只有四个初始诊断点、两个进一步加密的 GHz 点，没有新版本完整100点扫频，不能据此判定峰谷位置。旧零厚度 PEC 面不能当作本轮1.3mm实体的同几何参照。另有 CFIE 检查无告警但不收敛，与 EFIE 严重冲突，不能挑选更贴近新程序的参考来宣布通过。

## 5. 重点审查问题

1. **连续理论与 PEC 极限：** 母方程是否正确？固定粗体网格直接令 M=0 能否合理逼近 PEC 表面电流？是否有非物理解、内部模式、极限次序或未分辨的薄层问题？请不要直接将所有问题归于“网格不够”。
2. **离散与积分：** RT0 电流、体/面电荷、薄线核的源/测试是否一致？静态近邻积分、线性权重、动态余项和自项分别有何误差？如何在固定基函数时单独检验积分精度？
3. **辐射实部：** repaired_field.py 使用 K = R_rad + j*Im(K_weak)。连续 Maxwell 恒等式能否在当前离散层面成立？这个做法会否在电流/电荷求积不一致时掩盖问题？请把正确的解析恒等式与离散误差分开评价，不能把必要无源性或功率平衡当作独立精度证明。
4. **接头与界面：** 55μm线端平均到等面积方片的近似与 FEKO 线—面连接是否等效？联合基散度和接触电荷是否正确抵消？均匀 PEC 内仍保留拼缝半迹会否产生多余自由度或伪电荷？
5. **端口与参考：** 50Ω 加载位置、源方向、SP激励叠加、CM/DM定义、受扰端电压与归一化是否一致？FEKO参考的体厚、网格、连接、警告和收敛证据是否可靠？小线性残差是否掩盖了场算子错误？
6. **材料与效率：** 若 PEC 通过，冻结同一空间仅改电导率能否合理分辨 AA/CFRP 的趋肤与回流？当前方案到底是全波积分方程、MTL约化，还是混合方法？有哪些速度优势已验证，哪些尚无证据？

## 6. 希望你交付什么

- 先给独立结论：最优先排查的1–3个问题是什么，分别属于理论、实现、离散、参考还是模型等效性问题。
- 给“公式/假设 → 实际代码函数/行号 → 证据 → 影响”的对应表，明确区分已证实错误、合理怀疑和证据不足。
- 提出最少、可区分原因的对照实验。优先固定基函数改变积分精度，或固定积分规则改变基函数；同时改变多个因素不能证明单一原因。
- 若发现确定的小错误，可给出具体补丁建议；先说明依据，不要直接覆盖历史代码、数据或改变验收阈值。
- 明确判断当前是否有资格进入材料验证，并用通俗中文解释原因。不要求你为现有方案辩护，也不要为了让曲线吻合加入经验参数、任意端部元件、时延或阻尼。

初始任务以审查为主，不要重跑完整扫频。项目要求新增电磁装配/求解在授权服务器进行，本地仅做阅读、数据复核和绘图；如确需最小数值验证，先读当前目录 server.ps1 与 PROTOCOL.md，复用既有结果和缓存，不要重复启动旧作业。请不要把旧报告中的归因直接写成自己的审查结论。
