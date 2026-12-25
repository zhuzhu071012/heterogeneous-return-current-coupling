# E7 金属–CFRP 异质材料拼缝串扰实验数据总目录与各轮实验条件说明

本目录统一归档了 2026 年 12 月 14 日至 12 月 21 日期间完成的**全部四轮实物 VNA 实验原始数据**（原始目录 `ZY20261214/`、`Measurement20261218/`、`1221/`、`ZY1/` 保留未动，确保既有脚本路径不受影响）。

---

## 一、公用试件几何与端口定义

- **参考底板**：
  - `C1`（全铝整板）：$240 \times 120 \times 1.5\text{ mm}$，5052 铝合金，本色无表面处理（$\sigma \approx 2.0 \times 10^7\text{ S/m}$）。
  - `C2 / C3 / C4`（异质拼缝板）：左侧 $119 \times 120 \times 1.5\text{ mm}$ 5052 铝合金半板 + 中间 **2.0 mm 绝缘拼缝** + 右侧 $119 \times 120 \times 1.5\text{ mm}$ 3K T300 全碳实心 CFRP 半板。
- **拼缝连接构型**：
  - `C2`：无跨缝短接条（纯 2 mm 缝隙）。
  - `C3`：边缘双铝短接条（$14 \times 5 \times 1.5\text{ mm}$ 5052 铝条，M3 螺钉/螺母/弹垫紧固，位置 **$y = -40\text{ mm}, +40\text{ mm}$**）。
  - `C4`：中间双铝短接条（实际加工孔位 **$y = 0\text{ mm}, +10\text{ mm}$**）。
- **上方传输线**：两根 QA155 漆包铜单导线（直径 $1.0\text{ mm}$，半径 $r = 0.5\text{ mm}$，有效长度 $L = 200\text{ mm}$，中心间距 $s = 20.0\text{ mm}$），端部去漆直接缠绕于 4 个垂直安装 SMA 母座中心针；经 Round 3 全铝四通道交叉复核并确认，实际导线中心离板高度为 **$h \approx 3.9\text{ mm}$**（Round 2 记录的 6.0 mm 系前期量测误差）。
- **仪器与支撑**：Ceyear 3656D 双端口矢量网络分析仪，试件架设于镂空白色 EPS 泡沫箱上方（远离金属实验台）。
- **端口编号**：
  - 铝板侧（近端）：主扰线近端 **SMA 1**、受扰线近端 **SMA 3**。
  - CFRP 侧（远端）：主扰线远端 **SMA 2**、受扰线远端 **SMA 4**。
  - 测量映射：`Thru1` (1→2)、`Thru2` (3→4 或复测)、`NEXT` (1→3)、`FEXT` (1→4)。

---

## 二、四轮实验条件演变与数据质量总览

| 目录名（原目录） | 实验时间 | 文件数 | 扫频与 VNA 校准条件 | 空闲端口 | 同轴磁环 | 接触工艺（拼缝与 SMA 法兰） | 数据质量与核心结论 |
| :--- | :---: | :-: | :--- | :---: | :---: | :--- | :--- |
| **`Round1_20261214_OpenPort_Raw/`**<br>*(原 `ZY20261214/`)* | 2026-12-14 | 8 份 `.s2p` | 300 kHz–300 MHz，**未校准（Raw）** | **开路（悬空）** | 无 | 局部打磨干压紧（无银浆） | 预实验验证：仅含 C1、C3；确认去漆直绕 SMA 方案可行，摸清树脂绝缘与开路边界特征。 |
| **`Round2_20261218_50Ohm_DryClamp_NoFerrite/`**<br>*(原 `Measurement20261218/`)* | 2026-12-18 | 16 份 `.s2p`<br>+ 1 `.jpg` | 300 kHz–300 MHz，**201 点线性扫频**；双端口 SOLT（**未扣 SMA-KK ~80 ps 延迟**） | **50 Ω 负载帽** | 无 | 局部打磨 + M3 干压紧（无银浆） | 暴露三大问题：① 未扣直通延迟致 $\sigma_{\max}=1.065$；② 无磁环致 C2 屏蔽旁路；③ 干压松接触阻达 $10\text{–}49\ \Omega/\text{条}$（C3 NEXT 停在 −15.6 dB）。 |
| **`Round3_20261221PM_50Ohm_StrapPaste_10Ferrite/`**<br>*(原 `1221/`)* | 2026-12-21<br>13:51–16:15 | 17 份 `.s2p`<br>+ 1 `.cst` | 300 kHz–300 MHz，**401 点对数扫频**，IFBW 100 Hz，0 dBm；双端口 SOLT（**已补偿 SMA-KK 延迟**，300 MHz 相位 −8.44°） | **50 Ω 负载帽**<br>*(注：C2 快检疑似未接负载)* | **10 颗** `2436-1330`（内径 13 mm，每线 5 颗） | **仅短接条**刮磨 + 涂导电银浆；CFRP 侧 SMA 法兰未涂银浆 | ① 校准质控达标（16/17 文件 $\sigma_{\max}\le 1.005$，互易 $<0.19\text{ dB}$）；<br>② **C1 全铝基准四通道完全过关**（$h=3.9\text{ mm}$：`Thru1` 0.019 dB、`NEXT` 0.68 dB、`FEXT` 0.78 dB）；<br>③ 拼缝阻降至 ~2 Ω/条，但暴露 CFRP 侧 SMA 法兰串联阻（8–14 Ω，致 Thru 损 0.8–1.2 dB）。 |
| **`Round4_20261221Eve_50Ohm_DualPaste_10Ferrite/`**<br>*(原 `ZY1/`)* | 2026-12-21<br>20:00–20:46 | **11 份 `.s2p`** | 300 kHz–300 MHz，**401 点对数扫频**，IFBW 100 Hz，0 dBm；双端口 SOLT（**已补偿 SMA-KK 延迟**，300 MHz 相位 −7.91°） | **50 Ω 负载帽** | **10 颗** `2436-1330`（每线 5 颗） | **双涂导电银浆**（短接条压接区 + CFRP 侧 SMA 法兰接地底面均彻底降阻紧固） | **🏆 论文正文推荐正式数据集（配 Round 3 C1 基准）**：<br>① **11/11 文件全数通过无源性**（$\sigma_{\max}\le 1.0024$）；<br>② **4 组重复性全部 $\le 0.11\text{ dB} / 0.30^\circ$**；<br>③ `03_Thru / 04_Thru` 10 MHz 回升至 **−0.12 / −0.10 dB**（全频 MAE **0.03–0.05 dB**），法兰寄生阻彻底清除；<br>④ 共享接触阻压至 **$0.42\text{–}0.87\ \Omega/\text{条}$**；`C4` ≥30 MHz 误差仅 **0.16–0.23 dB**；`C3−C4` 实测 $+4.7\sim +5.7\text{ dB}$，直接证实 TC-DG-MTL（MAE 1.7–1.8 dB）显著优于 Legacy_DG（MAE 3.7 dB）！ |

---

## 三、推荐用于论文正文的正式文件组合（共 14 份 `.s2p`）

| 论文角色 | 对应文件位置 | 备注 |
| :--- | :--- | :--- |
| **校准直通核验** | `Round4_20261221Eve_50Ohm_DualPaste_10Ferrite/00_Thru.s2p`<br>`Round3_20261221PM_50Ohm_StrapPaste_10Ferrite/00_cal_thru.s2p` | 两个同日轮次起测直通均满足 $|S_{21}| \approx 0.00 \pm 0.02\text{ dB}$、$\sigma_{\max} \le 1.0020$ |
| **C1 全铝整板基准** | `Round3_20261221PM_50Ohm_StrapPaste_10Ferrite/01Thru1.s2p`<br>`Round3_20261221PM_50Ohm_StrapPaste_10Ferrite/01next.s2p`<br>`Round3_20261221PM_50Ohm_StrapPaste_10Ferrite/01Cext.s2p` | 注：`01Cext.s2p` 经幅相确认为 C1 FEXT；与 Round 4 同日同 401 点对数网格 |
| **C3 边缘双短接条** | `Round4_20261221Eve_50Ohm_DualPaste_10Ferrite/03_Thru.s2p`<br>`Round4_20261221Eve_50Ohm_DualPaste_10Ferrite/03_Next1.s2p` & `03_Next2.s2p`<br>`Round4_20261221Eve_50Ohm_DualPaste_10Ferrite/03_Fext1.s2p` & `03_Fext2.s2p` | 两次重复测量 MAE 仅 0.070 / 0.074 dB |
| **C4 中间双短接条** | `Round4_20261221Eve_50Ohm_DualPaste_10Ferrite/04_Thru.s2p`<br>`Round4_20261221Eve_50Ohm_DualPaste_10Ferrite/04_Next1.s2p` & `04_Next2.s2p`<br>`Round4_20261221Eve_50Ohm_DualPaste_10Ferrite/04_Fext1.s2p` & `04_Fext2.s2p` | 两次重复测量 MAE 仅 0.049 / 0.106 dB |

> **配套各轮分析报告索引**：
> - Round 1 报告：`../e7_pilot_2wire_open_20261214/E7_PILOT_ANALYSIS_REPORT.md`
> - Round 2 报告：`../e7_2wire_50ohm_cal_20261218/REPORT.md`
> - Round 3 报告：`../e7_analysis_20261221/E7_1221_ANALYSIS_REPORT.md`
> - Round 4 报告：`../e7_analysis_20261221_zy1/E7_ZY1_FINAL_ANALYSIS_REPORT.md`
