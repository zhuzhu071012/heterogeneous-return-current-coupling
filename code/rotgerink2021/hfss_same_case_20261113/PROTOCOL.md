# HFSS 同结构控制：预定方案与边界

2026-11-13；用户新授权“HFSS仿真同情况看下”。旧31.08 MHz失败工程不重启，新建独立服务器目录。所有新场计算在 DESKTOP-730NDTB。

## 固定物理输入

完整1.8 m四导体；半径0.55 mm；高度4 mm；横向坐标−11.1、−8.9、8.9、11.1 mm；铜σ=5.81e7 S/m；εr=2.5、μr=1；地层σ=16500 S/m、厚1.3 mm。四条PEC横向端部桥线半径55 μm。四个100 Ω浮置差分端口，端口1驱动近端、2驱动远端、3受扰近端、4受扰远端。输出S第一列，与冻结铜FEKO和tf_increment MTL比较。

先计算3.018059416240315 GHz（原index161），可用后再计算9.964258157022757 GHz（index185）；不自动展开200点扫描。第一频点若预算内没有场解，则第二频点不启动。

## 必须披露的表示差异

- HFSS用真实CAD圆柱及曲面FEM，铜不体积网格化，采用求解器内置有限电导率表面边界；没有输入本项目MTL矩阵或拟合阻抗。
- 地层用σ、μ、厚度定义的有限电导率边界；在上述频点为厚导体近似。记录趋肤深度及厚度比例，不声称精确复现有限厚层的全谱Green函数。
- HFSS FEM底面接触五个开放外边界；“Infinite Ground Plane”复选项主要作用于辐射后处理，不能用它代替实际计算域检查。
- 端部中心使用0.10 mm间隙的100 Ω lumped port，桥线实体路径与中心位置保持，间隙为FEKO线段电压源的数值替代，不宣称端口完全等价。端口不额外叠加100 Ω实体电阻，无去嵌入。
- M0开放域距导体约λ/4，D1改为λ/2。只改变数值域，地仍以底面延伸到开放边界表示，不把它误称为独立有限物理地板。

## 预算、验证和停止规则

M0采用AnsoftClassic、开启curvilinear，主线曲面请求40 μm/45°，桥线5 μm/30°，端口局部长度0.025 mm。这是初始求解成本选择，不是已经验证的网格精度；必须检查实际执行日志，不把保存值当实际值。

每例单个8核HFSS进程；初始网格最多20分钟，完整作业最多60分钟、进程树内存合计160 GiB；初始网格若超过200万体单元，不进入场求解。最多4次自适应，MaxDeltaS=0.002（求解器目标，不是替代原物理验收门槛）；导出各档完整S及网格、profile、消息。

若M0取得响应，才安排必要的M1曲面/网格控制、D1域控制和第二频点。结果只作为初步独立对照，除非同时满足既有阻抗/电流网格门槛，否则不宣称物理通过。保留有限端口间隙及地表面阻抗近似的限制。失败API输入可修复并独立命名重试；不为追求曲线一致改材料、主线长度、半径、载荷、相位或延时。

所有已启动作业保留launch；只在核对PID、命令路径及创建时间后停止本例进程树，不影响其他研究。

## 官方边界依据

- https://ansyshelp.ansys.com/public/Views/Secured/Electronics/v242/en/Subsystems/HFSS/Content/HFSS/AssigningFiniteConductivityBoundaries.htm
- https://ansyshelp.ansys.com/public/Views/Secured/Electronics/v252/en/Subsystems/HFSS/Content/HFSS/DesignatingInfiniteGroundPlanes.htm
- https://ansyshelp.ansys.com/public/Views/Secured/Electronics/v251/en/Subsystems/HFSS/Content/HFSS/SurfaceApproximationSettings.htm
