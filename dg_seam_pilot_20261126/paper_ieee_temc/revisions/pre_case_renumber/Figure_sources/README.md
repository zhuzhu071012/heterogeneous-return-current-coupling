# TC-DG-MTL 论文图件

本目录与 main_10page.tex 中的图号对应。修改数据或曲线时打开 Origin 工程，修改版式、箭头、端口和文字时打开 Visio。各目录里的 PDF 是送入 LaTeX 的原图，PNG 供快速查看。请先解压整个文件夹。

| 图号 | 内容 | Origin 图页 | Visio | 论文原图 |
| --- | --- | --- | --- | --- |
| 1 | 金属与 CFRP 拼缝、三种回流路径表示 | 示意图 | [VSDX](Fig01/Fig01.vsdx) | [PDF](Fig01/Fig01.pdf) |
| 2 | TC-DG-MTL 等效电路 | 示意图 | [VSDX](Fig02/Fig02.vsdx) | [PDF](Fig02/Fig02.pdf) |
| 3 | 串扰幅值和相位，含 FEKO 对照 | [F3a–F3f](Fig03/Fig03.opju) | [VSDX](Fig03/Fig03.vsdx) | [PDF](Fig03/Fig03.pdf) |
| 4 | 100 MHz 表面电流密度 | [F4a–F4d](Fig04/Fig04.opju) | [VSDX](Fig04/Fig04.vsdx) | [PDF](Fig04/Fig04.pdf) |
| 5 | M2、M4 的 NEXT、差值和跨接电流 | [F5a–F5c](Fig05/Fig05.opju) | [VSDX](Fig05/Fig05.vsdx) | [PDF](Fig05/Fig05.pdf) |
| 6 | CFRP 电导率和跨接阻抗 | [F6a、F6b](Fig06/Fig06.opju) | [VSDX](Fig06/Fig06.vsdx) | [PDF](Fig06/Fig06.pdf) |
| 7 | 电源线对 CAN 线的耦合及周期波形 | [F7b、F7c、F7i](Fig07/Fig07.opju) | [VSDX](Fig07/Fig07.vsdx) | [PDF](Fig07/Fig07.pdf) |
| 8 | 测试台、样件、磁环和传输曲线 | [F8e](Fig08/Fig08.opju) | [VSDX](Fig08/Fig08.vsdx) | [PDF](Fig08/Fig08.pdf) |
| 9 | 实测与模型的 NEXT、FEXT 对照 | [F9a–F9f](Fig09/Fig09.opju) | [VSDX](Fig09/Fig09.vsdx) | [PDF](Fig09/Fig09.pdf) |

## Origin 的数据和图页

7 个工程共含 25 张独立数据图页。图页与工作表或矩阵保存在同一工程，图例、坐标和曲线可单独修改。Origin 的单页布局、字体、配色和刻度与论文拼版有差别。图 7(a)、图 8(a)–(d) 的非数据部分保存在对应 Visio 文件中。图 7(c) 的插图单列为 F7i。

- 例如在 Fig09.opju 中，F9a 是 NEXT 幅值图。DF9a 是作图用的成对 X、Y 列。RawF9a 保留所有 401 个实测频点及每条实测曲线的显示标记。Raw 表与 D 表分别保存，改动 Raw 表后需同步改动 D 表才能更新图。
- 各图 Data 目录的 panels.json 列出曲线名、顺序和坐标范围。曲线 CSV 中的 Display 为 1 时绘制该频点，为 0 时只保留数值。数据来自绘图程序实际读入并用于作图的数列。幅相、差值和时域波形是处理后的绘图量，独立的原始测量及求解文件继续保留在研究目录中。
- 图 4 以 (a) 为例，CellsF4a 保存计算单元边界、复数电流密度分量及幅值。UVF4a 保存论文箭头的位置与经相位对齐、缩放后的显示分量。MatF4a 保存 log10(|Js| / (1 A/m))。显示矩阵按原单元边界在 0.5 mm 网格中心取值，缺失处保留为空，线性幅值另存为 F4a_map.npy。定量读取请用 Cells 表。方向箭头在 Visio 中可编辑，Origin 的热图只显示幅值。
- 图 5(c) 的 Bridges 表用 Index 1–4 和 5–8 分别表示 M2 与 M4。每组前两项属于第一道拼缝，后两项属于第二道拼缝。CaseM、Seam、y_mm 给出对应工况、拼缝号和位置。
- 图 9(c)、(f) 表示同一频率下 C3 的幅值（dB）减去 C4 的幅值（dB）。保留自感模型、完整 TC-DG-MTL 和实测值。五种模型的误差见论文表 VII。
- 图 8(e) 中，C1、C3 和 C4 分别从第 1、17 和 33 个频点开始，每隔 50 点取一个，全都保留第 401 点（300 MHz）。每条实测曲线共 9 个标记。图 9 从第 1 点开始每隔 25 点显示一个，共 17 个。疏化只用于绘图。误差表仍使用 30–300 MHz 范围的全部 134 个频点。

## Visio 和照片

每个 VSDX 为一张完整的组合图。线段、曲线、符号、箭头和文字是独立对象。上下标等公式可能拆成多个文本框，虚线节距和字距也可能与 PDF 略有差异。Visio 曲线由论文矢量路径转换，和 Origin 工程之间没有自动链接。图 4 的热图和色条、图 8 的照片是独立位图对象。

图 8 上的材料、跨接条坐标、导电银浆、仪器、端口及磁环信息可以在 Visio 里修改。图 8 的三张原始 JPEG 放在 [photos](Fig08/photos/) 中。图 8(a) 和 (b) 取自同一张照片。(b) 依据可见板角做了透视校正，用于显示跨接位置。对照实验尺寸请使用文中报告的实测值。

- VNA 型号 Ceyear 3656D 来自实测 S2P 文件头。
- NiZn 磁环编号 2436-1330、内径 13 mm 来自 E7_Experimental_Data 目录中实验条件说明的第 3 和第 4 轮记录。未根据编号推定厂牌。数量采用作者针对本文实验确认的每根同轴线 4 个，与图 8(d) 特写对应。

## 核验范围

由论文绘图脚本重新生成图 3–9，并按 108 dpi 与稿中各幅 PDF 图逐像素比对。使用 Origin 重新加载工程，核查图页、曲线数量、坐标范围、工作表及矩阵的数值。使用 Visio 打开各文件、核对对象数量并导出 PDF 校样。核验记录见 [validation.json](validation.json)。这些核验针对图件与数据的一致性，不替代物理模型或实验方法的验证。

