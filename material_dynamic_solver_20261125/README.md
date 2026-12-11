# 材料—全长动态耦合求解器：首个可执行原型

对应[新推导](../material_dynamic_derivation_20261125/DERIVATION.md)的有限板路线：A=K+M，同一电流空间组装材料与自由空间迟滞耦合，直接加载八个50Ω源隙。没有PEC镜像、旧端部L外加、GI/DG端口增量或FEKO拟合。

当前是**三维体电流/细线接头的低阶离散原型**，不是已经取得四板精度、网格收敛或加速比的生产算法。原有输出保持原样。请先阅读IMPLEMENTATION.md中的近似和数值积分边界。

**已知未通过项：** 首轮取回后，1MHz、CC、共模的积分加密原型与既有FEKO仍相差约20.6dB，且同基函数积分加密的部分响应变化超过10dB。实现恒等检查通过不等于物理预测可用；当前不可替代旧算法或作为论文精度证据。实测数值与完整限制见REPORT.md及results/implementation_summary.json。

代码入口：

- `geometry.py`：板内RT0面通量基，真实材料界面保留独立半面电流及界面电荷；四个线—板接触通过复合基映射连接。
- `wire_basis.py`：原四线、加载臂、竖直接地线及全长基；只复用几何和基，不复用PEC场解。
- `materials.py`：标量/互易张量导电性及介电对比的体本构积分，接头材料项经同一基映射进入系统。
- `kernels.py`：完整自由空间迟滞反应；静态体/面自项积分；反应虚部与远场辐射Gram恒等式的分开求积。
- `solver.py`：完整加载求解、同系统Schur核对、八端口S、DM/CM NEXT/FEXT、板通量、电荷/功率诊断。
- `layered.py`：独立的均匀无限板TE/TM反射谱核及明确标注的准静态GI极限；不拿它代替有限板接地求解。
- `run_project.py` / `validate_solver.py`：用户入口和服务器冒烟/物理恒等检查，配置`config_smoke.json`。
- `server.ps1`：授权服务器上传/后台运行/取回辅助。所有新数值组装和求解均限制在DESKTOP-730NDTB。

服务器命令：

```powershell
python -X utf8 -u run_project.py --config config_smoke.json --output my_first_run
```

此命令仅检查粗网格实现，输出文件带`my_first_run_`前缀，已启动则拒绝覆盖。修改数值配置时使用新输出标签，保留失败记录。不要在本地绕过server_only保护来运行电磁组装。已执行版本以smoke_r1/smoke_r2等前缀和各自源清单记录，最终入口修复了记录字段冲突；旧执行源码保留为r0_executed等文件。

新配置可改变板厚度方向网格、横向网格、场求积子划分、线模式和辐射角向阶数。高电导铝的趋肤层、接头扩散及有限板边缘可能需要远高于smoke的分辨率；完整稠密矩阵也会迅速增加成本。当前默认配置不能当作1MHz–2.5GHz可靠物理解。

已执行结果以最终报告及`smoke_r2_complete.json`等文件为准。`implementation_passed`只代表实现检查，不能改称FEKO验证通过。`config_quadrature.json`/`run_quadrature_check.py`用于相同基函数下的场求积加密，不等于板体/接头空间收敛。
