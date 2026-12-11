# 全铝板宽60 / 120 / 240 mm：共同点接地CM对照

2026-11-23。用户要求保持导线与端接完全不动，仅改变全铝板宽。全部计算及后处理已完成。**结论：板宽明显影响CM幅度及谷深，但三组主导峰谷在本轮100点网格中最多只移动一个频步（25.2424 MHz），未观察到预先定义的至少两个频步的大频移。三档板宽下MTL与FEKO的主要共模错位都仍存在，板宽变化不足以解释原来的主要频率偏差。**

这个结果不支持将首个约76–101 MHz的CM谷位偏差主要归咎于板宽。它也不能排除固定板长、端部连接或其它有限板回流效应，不能据此宣布整个有限板模型无关。

## 控制变量与输入证据

![板宽示意](<E:/Document_E/我的论文/Heterogeneous Material Interface Return-Current Coupling/aluminum_width_scan_20261123/figures/geometry_widths.png>)

三档板宽60/120/240 mm，均以y=0居中；板长240 mm固定。四根主线的长度200 mm、半径0.55 mm、离板高度4 mm、间距及空间位置完全不变。四个N、八个50 Ω加载臂、四根4 mm接地线、线半径、加载段、源幅相全部相同。只有板面沿y方向扩展或截断。铝σ=3.5×10⁷ S/m、SK3厚度参数1.3 mm不变。

1 MHz–2.5 GHz，100个等间隔直接频点。120 mm基准复用旧结果：新生成的120 mm CFM与旧版逐字节相同，PRE除CFM文件名外完全相同。新增板宽同样核对导线、端接、源/负载、材料、求解卡片全部相同。[输入差分核对](<E:/Document_E/我的论文/Heterogeneous Material Interface Return-Current Coupling/aluminum_width_scan_20261123/results/geometry_audit.json>)、[冻结基准逐项来源](<E:/Document_E/我的论文/Heterogeneous Material Interface Return-Current Coupling/aluminum_width_scan_20261123/results/baseline_provenance.json>)。

新增200个板材宽度—频率直接FEKO解，另5个板网格控制；每个解计算两个独立源基向量，得到DM/CM。120 mm旧基准100个直接解复用，未以频率插值补点。

DG地导体数46/92/184随板宽改变，直径及间距仍1.3 mm，对应离散宽度59.8/119.6/239.2 mm。GI没有有限板宽参数，明确使用同一条GI曲线。三种宽度的12×12端部几何电感矩阵冻结不变，未拟合任何LC、材料、端部、幅度或延时。DG/GI的板面回流和端部近似限制仍适用。

## 先看FEKO的宽度效应

![CM全频宽度对照](<E:/Document_E/我的论文/Heterogeneous Material Interface Return-Current Coupling/aluminum_width_scan_20261123/figures/FEKO_CM_width.png>)

![首组CM峰谷直接点](<E:/Document_E/我的论文/Heterogeneous Material Interface Return-Current Coupling/aluminum_width_scan_20261123/figures/FEKO_CM_first_feature.png>)

![DM附带对照](<E:/Document_E/我的论文/Heterogeneous Material Interface Return-Current Coupling/aluminum_width_scan_20261123/figures/FEKO_DM_width.png>)

[CM输入阻抗及输入间隙电压](<E:/Document_E/我的论文/Heterogeneous Material Interface Return-Current Coupling/aluminum_width_scan_20261123/figures/FEKO_CM_input_width.png>)。NEXT/FEXT均为受扰端相应模态加载间隙电压除以主扰端实际模态加载间隙电压，三个宽度使用完全相同定义；不是主线对板绝对电压。

## 首组峰谷位置与高度

固定窗口为0.45–0.90 GHz。表内频率是100点粗扫中的最强峰和最深谷，频步25.2424 MHz；不是连续精确谐振/陷波频率。

| 通道 | 板宽 mm | 峰 MHz | 峰 dB | 谷 MHz | 谷 dB |
|---|---:|---:|---:|---:|---:|
| NEXT | 60 | 682.545 | -28.69 | 783.515 | -55.01 |
| NEXT | 120 | 682.545 | -30.54 | 758.273 | -56.26 |
| NEXT | 240 | 657.303 | -31.54 | 758.273 | -51.37 |
| FEXT | 60 | 682.545 | -29.56 | 783.515 | -54.33 |
| FEXT | 120 | 657.303 | -31.41 | 758.273 | -63.72 |
| FEXT | 240 | 657.303 | -32.42 | 758.273 | -52.04 |



第二组固定窗口1.10–1.85 GHz、第三组1.90–2.50 GHz，所有窗口的峰谷及边界标记见[window_features.csv](<E:/Document_E/我的论文/Heterogeneous Material Interface Return-Current Coupling/aluminum_width_scan_20261123/window_features.csv>)，逐个局部极值见[local_extrema.csv](<E:/Document_E/我的论文/Heterogeneous Material Interface Return-Current Coupling/aluminum_width_scan_20261123/local_extrema.csv>)。窗口最强峰或最深谷的变化未必属于同一个物理模态，不把它直接当作单一谐振模态的连续轨迹。

相对120 mm基准、至少两个频步（50.485 MHz）作为本轮粗扫中明确可辨频移的工作判据；这不是统计显著性检验。低于一个频步的频移不作精确结论。完整[feature_shifts.csv](<E:/Document_E/我的论文/Heterogeneous Material Interface Return-Current Coupling/aluminum_width_scan_20261123/feature_shifts.csv>)保留全部变化，包括窗口边界极值。

三组主导特征相对120 mm基准的24项位置差均为0或±25.2424 MHz，均为窗口内局部极值，没有达到50.485 MHz判据。第三组峰在三档宽度下都落于2070.879 MHz；第三组FEXT谷都落于2323.303 MHz，但60 mm谷比120 mm深约13.20 dB。因而“幅度变化明显”和“主导峰谷大幅移频”在本结构中并不等价。

## 全频宽度差异：CM

以下均相对同频120 mm FEKO，使用全部100点，不删谷点。复数相对L2=||H宽度−H120||₂/||H120||₂。谷附近dB差可很大，需结合完整复数差。

| 板宽 mm | 通道 | 绝对dB差中位数 | 最大dB差 | 相差中位数 ° | 复数相对L2 |
|---|---|---:|---:|---:|---:|
| 60 | NEXT | 1.499 | 9.59 | 2.30 | 0.369 |
| 60 | FEXT | 1.055 | 14.26 | 2.95 | 0.384 |
| 240 | NEXT | 0.830 | 4.89 | 4.08 | 0.193 |
| 240 | FEXT | 0.435 | 11.67 | 2.96 | 0.201 |



[width_changes.csv](<E:/Document_E/我的论文/Heterogeneous Material Interface Return-Current Coupling/aluminum_width_scan_20261123/width_changes.csv>)另列DM控制、最大差频率、绝对复数差、固定源幅值下输出电压差以及输入电压差，以免把输入归一化变化误判成输出耦合变化。

## 两种MTL是否跟随板宽效应

![三方法CM比较](<E:/Document_E/我的论文/Heterogeneous Material Interface Return-Current Coupling/aluminum_width_scan_20261123/figures/three_methods_CM_width.png>)

[三方法DM比较](<E:/Document_E/我的论文/Heterogeneous Material Interface Return-Current Coupling/aluminum_width_scan_20261123/figures/three_methods_DM_width.png>)。下表为各板宽相对其对应FEKO的全频复数相对L2和幅相绝对误差中位数。

三档DG首个CM谷都落于682.545 MHz；FEKO为758.273–783.515 MHz。板宽变化没有把FEKO谷移到DG位置。GI的首个NEXT/FEXT谷分别为682.545/657.303 MHz，同样没有因本轮板宽控制而获得吻合。当前应继续分离端部动态耦合、纵向回流及固定板长相关效应，而不是拟合一个板宽或界面修正量。

| 板宽 mm | 通道 | 方法 | 复数相对L2 | 幅差中位数 dB | 相差中位数 ° |
|---|---|---|---:|---:|---:|
| 60 | NEXT | DG-MTL | 0.884 | 3.31 | 10.23 |
| 60 | FEXT | DG-MTL | 0.895 | 2.73 | 2.30 |
| 60 | NEXT | GI-MTL | 1.046 | 4.40 | 19.55 |
| 60 | FEXT | GI-MTL | 1.056 | 3.39 | 3.02 |
| 120 | NEXT | DG-MTL | 0.915 | 3.13 | 15.15 |
| 120 | FEXT | DG-MTL | 0.916 | 2.67 | 2.73 |
| 120 | NEXT | GI-MTL | 1.020 | 3.13 | 22.80 |
| 120 | FEXT | GI-MTL | 1.018 | 2.77 | 3.17 |
| 240 | NEXT | DG-MTL | 0.945 | 3.57 | 20.19 |
| 240 | FEXT | DG-MTL | 0.949 | 2.61 | 4.51 |
| 240 | NEXT | GI-MTL | 1.033 | 3.43 | 27.19 |
| 240 | FEXT | GI-MTL | 1.034 | 2.97 | 5.00 |



## 辅助端口功率检查

![CM端口功率差额](<E:/Document_E/我的论文/Heterogeneous Material Interface Return-Current Coupling/aluminum_width_scan_20261123/figures/CM_port_power_balance.png>)

所有端口为实数50 Ω。根据全部八个端口的已知出射波，计算未从端口返回的源可用功率比例：1−Σ|2Vp−e|²/Σ|e|²。源峰值e=(0.5,0.5,0,…)，可用源功率1.25 mW。FEKO差额包括板损耗与向外辐射，不能仅凭这个量把两者分开；它也不是全部源功率都注入几何后的效率。MTL差额包含其已建模的损耗。完整数据见[port_power_balance.csv](<E:/Document_E/我的论文/Heterogeneous Material Interface Return-Current Coupling/aluminum_width_scan_20261123/port_power_balance.csv>)。

## 数值核验与结论边界

- 新增205个场解正常退出；原生警告案例数0；本轮结果2192项哈希与503项基准来源哈希核验通过。

- DG新板宽独立实现及120 mm回放检查最大端口相对差4.798e-14。GI无宽度变量，未声称它进行了有限板宽求解。

- 240 mm在657.303/758.273 MHz及2.5 GHz将新增外侧y网格4→2 mm；中央120 mm区域和全部导线分段始终不变。60 mm在657.303 MHz/2.5 GHz将板面x4→2 mm，全部导线仍不变。

- 上述五点CM→CM NEXT/FEXT最大幅值变化0.3061 dB、最大相位变化1.2282°；所有模式通道最大幅值变化0.3061 dB。只说明选点网格敏感性，不能声称全频已空间收敛。

- 新增原生输出均核验4个线—面连接点、292根金属线段；两个已算S源列的最大必要功率特征值0.999996442，S12/S21最大绝对互易缺口4.247e-05。不是完整八端口S互易、无源验收。

- 宽度变化同时改变静态截面参数、边缘回流和动态场，不能只凭峰谷移动唯一认定为辐射。宽度不敏感也不能排除固定板长、固定接地结构产生的有限板效应。



全部本轮求解已结束。服务器独立目录F:/CodexResearch/heterogeneous_aluminum_width_20261123。完整[三方法复数数据](<E:/Document_E/我的论文/Heterogeneous Material Interface Return-Current Coupling/aluminum_width_scan_20261123/comparison_complex.csv>)、[验证摘要](<E:/Document_E/我的论文/Heterogeneous Material Interface Return-Current Coupling/aluminum_width_scan_20261123/verification.json>)、[原始归档](<E:/Document_E/我的论文/Heterogeneous Material Interface Return-Current Coupling/aluminum_width_scan_20261123/results.zip>)。