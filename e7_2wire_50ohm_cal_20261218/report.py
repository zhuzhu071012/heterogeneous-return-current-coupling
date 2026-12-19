from gate import *
import pandas as pd
def read(n):return pd.read_csv(D/(n+'.csv'),encoding='utf-8-sig')
q=read('gate');qc=read('gate_points');a=read('formal_errors');r=read('contrast_errors');s=read('sensitivity');m=read('contrasts');v=read('port_consistency')
check=read('solver_quality');raw=np.load(D/'measured.npz');f=raw['f_Hz']/1e6;S=raw['S']
bb=['0.3-10','10-45','45-150','150-300']
def select(df,**kw):
 for k,w in kw.items():df=df[df[k].isin(w if isinstance(w,list) else [w])]
 return df
def one(df,**kw):
 d=select(df,**kw)
 assert len(d)==1,kw
 return d.iloc[0]
def fmt(z):return f'{z.mae_dB:.2f} / {z.mae_deg:.1f}°'
def table(head,rows):
 return '\n'.join(['| '+' | '.join(str(t) for t in row)+' |' for row in [head,['---']*len(head)]+rows])
def figure(k,cap):return f'![{cap}]({k}.png)\n\n[{cap} · 矢量版]({k}.pdf)'
doc=[]
def add(x):doc.append(x.strip())
add("""# E7 金属–CFRP 拼缝串扰｜50 Ω 双线实测与零拟合复核

**裁决 [C] 暂不可用于 IEEE T-EMC 正文定量验证。** 本裁决针对 2026-12-18 留存的 16 份文件。保留整批原始数据，用作实验诊断和补测设计。最有价值的观察是 45–150 MHz 中心双条相比边缘双条的串扰降低。当前测量的接线相关偏差、直通非无源和模型失配，均阻止把这一观察直接写成模型精度证据。

| 决策层次 | 可支持程度 |
|---|---|
| 文件能否解析 | 16/16 完整，频率网格一致，4 个复数通道均非零 |
| 端口数据能否直接合并 | 不通过。直通有系统性非无源，同一物理端口的反射随接线而变，部分跨文件功率和不成立 |
| 是否观察到位置相关性 | 有。45–150 MHz 的 70 个点两种串扰均为 C3 高于 C4，但本次没有独立重复和接触控制 |
| 是否验证完整模型的定量优势 | 没有。相对差和绝对响应都有反例，且相位误差不可忽略 |

**最短阅读路径**　[核心拓扑差图](topology_linear.pdf)　[逐文件门控](gate.csv)　[12 页复数幅相对比](comparison.pdf)　[正式误差](formal_errors.csv)　[差值误差](contrast_errors.csv)　[独立敏感性](sensitivity.csv)　[机器可读摘要](summary.json)

## 1　数据硬门控与校准

### 1.1　文件和端口

只读解析原始目录，照片不参与数值提取。文件头为 Ceyear 3656D，固件字段 1.3.6，Calibration ON (Full Solt 2-Port(Omit Isolation))。16 个文件均为 Hz、S、dB/度、实参考 50 Ω，按 S11、S21、S12、S22 顺序转换为复数。实读为 **201 点线性扫描，300 kHz 到 300 MHz，步长 1.4985 MHz**，逐点完全相同。下表按仪器时间排序，系统拷贝时间、精确文件名和标头另见 [metadata.csv](metadata.csv)。

SMA1/2 为 y=−10 mm 的近/远端，SMA3/4 为 y=+10 mm 的近/远端，按双线试验程序约定。Thru1、Thru2、NEXT、FEXT 的 VNA 正向传输依次为 S21、S43、S31、S41。两端口文件的 S11/S22 分别对应所接两个 SMA 的自反射。未测口名义负载为 50 Ω，实际匹配与接线须另证。

下表互易三列为全带最大值，分别为复差绝对值、正反传输 dB 差绝对值和主值相位差绝对值。σ 在每点按完整二阶矩阵计算。峰频列指 σ 的峰值位置。""")
tab=[]
for u in read('metadata').itertuples():
 t=one(q,case=u.case,path=u.path,band='all')
 tab.append([u.time[-5:],u.case+' '+u.path,f'{t.rec_max:.5f}',f'{t.dB_max:.3f}',f'{t.deg_max:.2f}',int(t.violations),f'{t.max_sigma:.6f}',f'{t.peak_MHz:.4f}'])
add(table(['时刻','接线','复差','dB','°','σ>1 点','峰值 σ','峰频 MHz'],tab))
add("""### 1.2　无源性和互易性

**8 个直通文件全部未通过严格无源性条件。** 1,608 个直通矩阵中有 1,600 个 σ>1，其中 1,533 个超过 1.001。全体 3,216 个二端口矩阵中，另外 1,608 个串扰矩阵均无 σ 超限。最大 σ=1.064758 对应 C1 Thru2 的 300 MHz，最大功率增益上界 σ²=1.134，约 +0.545 dB。该检验允许两口同时相干入射。仅按单口激励检查也有 83 个直通点至少一列输出功率和大于 1，峰值 1.00519。没有单独一条 S21 超过 0 dB 也不能推出网络无源。不能据此认定被测物有源，校准、接线移动、共模和扫描时变都可能使文件失真。未作无源化、互易平均、补偿或剔点。""")
rows=[]
for band,I in bands(f):
 if band=='all':continue
 x=select(q,band=band,path=names[:2]);z=select(q,band=band,path=names[2:])
 y=select(a,variant='TC-DG-MTL',band=band,entry='S21')
 rows.append([band,I.sum(),f'{x.violations.sum()}/{8*I.sum()}',f'{x.max_sigma.max():.6f}',f'{x.rec_max.max():.4g} / {z.rec_max.max():.4g}',fmt(y[y.path.isin(names[:2])].mean(numeric_only=True)),fmt(y[y.path.isin(names[2:])].mean(numeric_only=True))])
add(table(['MHz','每份点数','直通超限','峰值 σ','最大复差 直通 / 串扰','TC 直通 MAE dB / °','TC 串扰 MAE dB / °'],rows))
add("""后两列为四构型、各两条路径等权汇总的正式误差，不能当作仪器校准误差。分段采用左闭右开，300 MHz 计入最后一段。实际样本区间依次为 0.300–9.291、10.7895–43.7565、45.255–148.6515、150.150–300 MHz。低频首段只有 7 个点。lt45 与 ge45 是额外汇总，不参与重复计数。

**低频存在异常，未发现 45 MHz 是唯一分界。** 在 43.7565 与 45.255 MHz 两个相邻采样点，C1 Thru1 的 σ 从 1.006365 到 1.006783，C3 Thru2 从 1.004130 到 1.004574。异常随频率延伸，去掉低频仍不能通过。文件头没有校准件序列号、系数或验收残差。[Ceyear 机械校准件公开列表](https://ceyear.co.za/product/mechanical-calibration-kits/)中 31121 标为 DC–26.5 GHz。这一通用条目无法证明现场具体校准件的有效下限。若现场铭牌或证书给出 45 MHz，应按实物证书限制，先核对型号后缀和仪器实际调用的定义。[VNA 隔离校准说明](https://helpfiles.keysight.com/csg/m9485a/s3_cals/accurate.htm)所述的端口泄漏在本批未独立扣除。不能从 Omit Isolation 推出泄漏量，也不能仅凭文件头证明溯源。

**C3 Thru2 最异常。** 在 147.153–157.6425 MHz 连续 8 点正反幅值差超过 1 dB。151.6485 MHz 的 S21 为 −6.919 dB，S12 为 −3.879 dB，相位差 10.256°，复差 0.21194。同频出现的局部谷无法直接解释为互易无源接触电阻。静态接触电阻可以引起损耗，不能独自解释该方向差。此处应查接触随时间变化、扫频瞬态、缆线弯折或方向校准。C1 在 300 kHz 的 NEXT/FEXT 只有约 −81/−80 dB，FEXT 正反差 2.51 dB。低电平时相对误差显著，实际噪底与端口隔离需用双负载另测。

图中金色风险区为正向低于 −70 dB、正反差超过 1 dB 或 10°、相对邻点均值突变超过 3 dB，或谷突出度至少 3 dB 且位于谷底上方 1 dB 范围内的采样区。阈值仅用于看图，不是厂家规格。gate_points.csv 的 flag 为前四项快速筛查，图和正式表另纳入谷区。详见 [逐点检查](gate_points.csv)、[谷值表](dips.csv) 与 [分段汇总](gate.csv)。""")
add(figure('quality','直通文件的奇异值和正反向差'))
add("""### 1.3　直通基准、反射与重测

单根圆线在理想无限导电平面上方、空气介质且忽略第二根线时，阻抗近似 60 arcosh(h/r)=190.58 Ω。以 200 mm 无损线接 50 Ω 算得 300 MHz 直通 −5.85 dB，反射 −1.31 dB。C1 两条实测分别为 −5.59/−5.09 dB，近端反射 −1.43/−1.64 dB，远端反射 −1.43/−1.65 dB。高频强反射的量级合理，不能直接计作欧姆损耗。两条直通全带平均幅值差 0.270 dB，最大 0.501 dB，最大相位差 1.029°。该量级检验不抵消无源性失败。[独立单线计算](C1_line.csv)

- **C4 Thru1** 在 15:16 留存，300 kHz 直通 −0.144 dB，S11/S22 约 −27.76/−27.81 dB。正反幅值差最大 0.107 dB。未看到足以指认开路的异常，但全带 201 点 σ 均超限。再以正式模型分别让两闲置口开路或匹配，S21 的全带幅值 MAE 分别为 0.953 与 0.946 dB，差异太小。无法据此确认实际接了两只负载，也无法恢复旧版或重测顺序。
- **C2 FEXT** 在 15:48 留存。S22 在 300 kHz 为 −26.23 dB，全带最高 −3.33 dB，明确脱离所述接近 0 dB 状态。该文件本身 σ 最高 0.953，仍无法单凭一个文件证明它是最后重测版或边界正确。
- 只保留单次结果，仪器时间仅精确到分钟。正反向差、同口重接差、不同频点的散布均不能作为独立拆装重复性估计。""")
add('直通逐路复查如下。首点三项分别为 300 kHz 的 S21、S11、S22 幅值。最小值及相邻跳变针对正向 S21，跳变频率为相邻点中的高频点。')
rows=[]
for c in range(4):
 for j in (0,1):
  z=db(S[c,j]);w=z[:,1,0];k=w.argmin();p=abs(np.diff(w)).argmax()+1
  rows.append([cases[c]+' '+names[j],f'{w[0]:.3f} / {z[0,0,0]:.2f} / {z[0,1,1]:.2f}',f'{w[k]:.2f} @ {f[k]:g}',f'{abs(w[p]-w[p-1]):.2f} @ {f[p]:g}',f'{z[:,0,0].max():.2f} / {z[:,1,1].max():.2f}'])
add(table(['接线','首点 dB','谷底 dB @ MHz','最大跳变 dB @ MHz','全带最大 S11 / S22 dB'],rows))
add('C3 Thru2 首点插损约 1.11 dB，近端反射约 −17.89 dB。同构型 Thru1 仅损失 0.049 dB。C2 两直通最深处相隔约 6 MHz。当前记录缺少仪器内部切换日志，不能把局部突变确认为波段切换，也无法由 1.4985 MHz 的步长排除更窄的异常。')
add(figure('through_linear','四构型直通和反射'))
add("""### 1.4　同一物理端口能否跨文件复用

若四次测量来自同一线性四端口，且两个闲置口始终严格匹配、外部参考路径不变，同一口的复反射应相同。下表是 45–150 MHz 下复反射差绝对值的中位数与最大值。即便允许任意选择共同真值，两个读数偏离该真值的较大者至少是两读数差的一半。""")
add(table(['构型','SMA1 直通1 / NEXT','SMA1 直通1 / FEXT','SMA3 直通2 / NEXT','SMA4 直通2 / FEXT'],[[c]+[f'{x.med:.3f} / {x.max:.3f}' for x in select(v,case=c,band='45-150').itertuples()] for c in cases]))
add("""C4 的 SMA1 在 Thru1/FEXT 间差值峰值 0.457，至少一份与任何共同复反射值相差 0.229 左右。测量边界或校准误差不能忽略。还可完全去掉反射，仅检查同一入射口在三种接线下的传输功率和。若可拼接，则 |S21|²+|S31|²+|S41|² ≤ 1。C2 在 0.300 和 1.7985 MHz 分别得到 **1.21084 和 1.10556**。反向行和在首点达 1.20383。C3 首点也达 1.01603。该矛盾表明记录按原值不能同时代表一个无源四端口。不能解释成同一时刻真实发出了额外功率。高频通过这个必要条件也不充分。[功率检验](power_bound.pdf) · [逐点数据](power_points.csv) · [同口检查](port_consistency.csv)""")
add(figure('consistency','重接后同一 SMA 的反射差'))
add("""## 2　拓扑效应与实测对照

取前者与后者复传输之比，dB 为有符号差，相位为包裹相位，表中相位均值用圆均值。C3、C4 是设计上的等面积对照。C1 同时改变材料与拼缝，C2 改变导电拓扑和仪器可能提供的返回路径，不能将相对 C1 的变化全部称为拼缝效应。""")
add(table(['C3−C4','MHz','均值 dB','范围 dB','平均相位 °','正差点','风险点'],[[x.path,x.band,f'{x.mean:.2f}',f'{x.minimum:.2f} 至 {x.maximum:.2f}',f'{x.phase_mean:.2f}',f'{x.positive}/{x.n}',x.risk] for x in select(m,contrast='C3-C4',path=names[2:],band=bb).itertuples()]))
add("""**优先复测 45–150 MHz，先看 45.255–145.6545 MHz，另对 147–160 MHz 加密。** 该段正向 NEXT 与 FEXT 在所有 70 点同向，反向计算的两差值均值为 10.31 与 5.72 dB，与正向差值逐点最大偏离 0.096 和 0.061 dB。方向与较近桥位缩短绕流路径的预期相容。频点高度相关，不能把 70 个点当作 70 次独立实验。接触差异、参考路径和校准共同影响，尚不能认定为纯拓扑因果效应。

高频出现反转。NEXT 在 255.045–285.015 MHz 为负，C3 在 274.5255 MHz 下探到 −46.23 dB。FEXT 从 280.5195 MHz 开始为负。300 kHz 时 C3 NEXT 已有 −15.69 dB、C4 为 −26.98 dB，低频差值近乎恒定，须警惕公共阻抗而非简单归于互感。C1 的微弱串扰令低频基准比值放大，C2 FEXT 在 114.186 MHz 有 −17.03 dB 局部谷。以上点全部保留。""")
add(figure('xtalk_log','四构型实测串扰'))
add(figure('contrast_linear','实测差值及相对相位'))
add('[串扰线性轴](xtalk_linear.pdf) · [差值对数轴](contrast_log.pdf) · [直通对数轴](through_log.pdf) · [全部实测差值分段统计](contrasts.csv)')
add("""## 3　正式零拟合检验

### 3.1　固定模型与验证方法

- 从 generate_e7_cad.py 静态提取尺寸，[cad.json](cad.json) 记录孔位。板 240 × 120 mm，分板段各 119 mm。C1 整板横向覆盖 240 mm。C2–C4 覆盖 238 mm。C2 不放金属桥，跨缝两根线继续传播。C3 取孔位 −40、+40 mm，C4 取 **0、+10 mm**。两块 14 × 5 mm 的条各跨 2 mm，模型只把悬跨段作为 5 mm 宽桥，未显式离散覆盖区、螺丝和孔壁。
- 现场尺寸优先。两根线分别位于 ±10 mm，x=20–220 mm，h=6.0 mm，标称半径 0.5 mm、板和桥厚 1.5 mm。铝及桥 20 MS/m、CFRP 16.5 kS/m、每桥附加 Rc=0、法兰理想接地、无外部回路、无独立缝隙电容。沿用双线参考的空气、理想导线、半径 0.635 mm 的垂直中心针自感近似（约 2.33 nH），未加漆层、绕线、实测接头或时延修正。名义参数不等于试件标定值。
- [model.py](model.py) 只从测量包读取频率，调用原 tc_dg_mtl.py 的截面 L/C、单侧薄片阻抗、横向部分电感、MTL 端口导纳。48 条、20 个站，片心为实际中点控制区几何中心，SMA 下等势宽 5 mm。完整、仅外端 1 mΩ 星形连接、仅横向面阻抗三组均保持其余参数一致。以内部节点 Schur 消元复用相同子矩阵。各端口用 50 Ω 戴维宁源，四列逐一施加单位电压，其余为零，按 S=I−2×50×端口电流矩阵取波量。比较真实传输 Sij，不使用受载电压比。原始表和复数输出均未强制互易、无源或平滑。
- 4×3×201=2,412 个完整四端口矩阵，最大复互易残差 3.50×10⁻¹¹ 以下。按严格 σ>1 有 10 个数值超限，峰值超量约 2.54×10⁻¹⁰，超过 1+10⁻⁶ 的点为零。详细见 [solver_quality.csv](solver_quality.csv)、[每点全部矩阵](full_matrix.csv) 和 [12 个 S4P](s4p/)。
- 用另一条求解路径交叉检查。复用双线开路参考的直接解 Z4，加上相同的桥索引与控制区，再按 Yunused=0.02 S 消去闲置口。参考保留微欧法兰近似。抽检 176 个二端口子矩阵，最大元素绝对差 3.35×10⁻⁸。固定 48 条，另对 0.3、45.255、105.195、150.15、300 MHz 加密到 28 个站，4 构型 4 路传输变化最大 0.187 dB、0.456° 以内。这检查实现和有限网格敏感性，不证明模型包含全部夹具物理。[Z4 交叉检验](pilot_check.csv) · [加密对照](grid_check.csv)

### 3.2　绝对响应误差

下表为全体采样点的幅值 MAE（dB） / 相位 MAE（°），无筛除。复数比值相位取主值。每份文件 S11/S22 分开计算，反射行在后面的附表列出。""")
def errtab(d,labels,entry):
 return table(['构型或差值','路径']+bb,[[c,k]+[fmt(one(d,case=c,path=k,entry=entry,band=h,variant='TC-DG-MTL')) for h in bb] for c in labels for k in names])
add(errtab(a,cases,'S21'))
add("""C1 是最合适的夹具排查基准。即便 C1 也不能只凭直通量级接近宣布验证通过。45–150 MHz 下，C3 NEXT 的幅相 MAE 为 8.14 dB / 89.36°，C4 为 2.00 dB / 68.57°。C3 的 FEXT 幅值 MAE 为 3.51 dB，优于 Legacy 的 9.43 dB，但相位 MAE 为 25.83°，劣于 Legacy 的 6.83°。C1 的高频表现不能转移给拼缝样件。

### 3.3　控制变量是否能区分模型

下表用实测的 C3−C4 作为被预测量。在每一频点先做复数比，再比较模拟比值与测量比值。表内模型列为幅相 MAE，不按绝对曲线的两项 MAE 相减。""")
rows=[]
for t in names[2:]:
 for h in bb+['all']:
  xs=[one(r,case='C3-C4',path=t,band=h,variant=k) for k in ['TC-DG-MTL','Legacy_DG','Zs_only']]
  rows.append([t,h,f'{xs[0].meas_dB:.2f}',f'{xs[0].sim_dB:.2f}']+[fmt(x) for x in xs]+[f'{xs[0].r_dB:.2f}'])
add(table(['路径','MHz','实测均值 dB','TC 均值 dB','TC 误差','Legacy 误差','仅 Zs 误差','TC 幅值 r'],rows))
add("""**现有证据无法证明完整模型有稳定的定量优势。** 在核心 45–150 MHz，NEXT 的实测差为 +10.25 dB，完整模型仅 +3.76 dB，低估 6.49 dB。Legacy 平均预测 +6.54 dB，在此项上反而更接近。FEXT 的实测差为 +5.71 dB，完整模型预测 +3.92 dB。完整模型比 Legacy 相位误差小，幅值误差略大。纠正名义模型的绝对量级也未必能解释差值随频率的形状。相关系数反映共同变化，不能代替幅相误差或显著性检验。高频反转也没有被完整模型再现。""")
add(figure('topology_linear','正式零拟合 C3−C4'))
add('[对数轴](topology_log.pdf) · [逐构型、反射和四组差值图](comparison.pdf) · [全部绝对误差](formal_errors.csv) · [全部差值误差](contrast_errors.csv)')
add("""正式误差 CSV 均保留点数、均值、MAE、RMSE、峰值、幅值 Pearson r 和展开相位 r，并提供复差 MAE、RMSE、相对 L2 及归一化复内积模。误差相位直接取复数比主值，仅相位形状相关系数用各自展开角。窄动态范围、深谷和仅 7 点的结果应谨慎解释。""")

add("""## 4　旁路和接触诊断

本节改变模型边界，全部结果与第 3 节隔离。只做单因素前向试验，不反演参数，不以最接近某个频点的情形替换固定模型。

### 4.1　C2 能否用无桥双线解释

即使不加桥，两根导线与两端 50 Ω 负载仍可构成差模回路。理想低频极限下，四个电阻串联分压，单位戴维宁电压源在任一非激励口产生约 1/4 V，参考入射电压为 1/2 V。传输模约 1/2（−6.02 dB），FEXT 符号相反。若另有低阻抗通路跨接两板，跨板直通趋近 0 dB，FEXT 可大幅减小。NEXT 两个 VNA 口都在近端，外导体未必跨缝，因而仍可能接近 −6 dB。

下表列出 C2 在 300 kHz 的幅值 dB / 相位 °。缝隙测试把 1 或 10 pF 总电容均分到 48 对相向条带。旁路测试只在当次 VNA 两根电缆的法兰节点间并接 0.1 Ω + jωL，L 分别取 0.1、1、3、10 μH。该范围用于考察近似短接到电抗显著的过渡，未从线长、磁环或实测阻抗定标。每行的四列对应四次接线。""")
h=np.load(D/'stress.npz');Y=h['T'];L=list(h['labels'])
def amp(x):return f'{db(x):.3f} / {ph(x):.1f}°'
add(table(['接线条件']+names,[['实测']+[amp(x) for x in S[1,:,0,1,0]]]+[[L[i]]+[amp(x) for x in Y[i,0,:,0]] for i in [0,9,10,11,12,13,14]]))
add("""实测跨板两路 Thru 接近 0 dB，FEXT 约 −28.7 dB，同侧 NEXT 仍约 −6.7 dB。10 pF 在 300 kHz 的容抗约 53 kΩ，不能单独解释这种分离。引入低阻抗返回支路能同时产生三类低频特征。结合第 1.4 节功率矛盾，**存在随接线变化的公共回流是优先排查的解释**。仅凭这些结果无法排除其他接地路径或校准误差，也不能确定屏蔽回路的电感。

集中支路无法解释完整频带。C2 Thru1 和 Thru2 分别在 18.282、24.276 MHz 下探至 −8.72、−6.89 dB。四档电感下 Thru1 在前一频点约为 −6.04 至 −4.05 dB。105.195 MHz 实测 Thru1 约 −2.34 dB，四档约 −8.0 至 −7.4 dB。FEXT 在 114.186 MHz 也有局部谷。电缆电长度、磁环频散、多路径和先后接线的不确定性限制了高频集中参数外推。""")
add(figure('shield','C2 外部回流支路试验'))
add("""### 4.2　C3、C4 与接触损耗

300 kHz 时 C3、C4 的 NEXT 分别为 −15.69 和 −26.98 dB，固定模型约为 −64.73 和 −64.82 dB。两种接线都有金属桥。在 45–150 MHz，假设 1 μH 支路引起的 C3、C4 FEXT 平均变化仅约 −0.02、−0.04 dB，NEXT 变化接近零。在这一理想接触假设下，C2 的旁路解释不能直接推广到 C3/C4。该测试没有同时改变接触阻抗和屏蔽支路，不能排除两者相互作用。

用同一路 C1 插损作参照，定义附加插损 ΔIL=20 log₁₀|T₁/Tᵢ|。若仅作两侧 50 Ω、无反射串联电阻的量级换算，则 R表观=100(10^(ΔIL/20)−1) Ω。下列范围用于确定扰动档位，不作为接触电阻测量。""")
rows=[]
for c in (2,3):
 for k in (0,1):
  x=db(S[0,k,:,1,0]/S[c,k,:,1,0]);scale=lambda a:100*(10**(a/20)-1)
  rows.append([cases[c],names[k],f'{scale(x[0]):.2f}']+[f'{x[i].mean():.3f} / {scale(x[i].mean()):.1f}' for b,i in bands(f) if b in bb])
add(table(['构型','直通','首点 Ω']+[x+' dB / Ω' for x in bb],rows))
add("""10–45 MHz 内 C3 两路平均附加损耗均超过 2.6 dB，C4 仅为约 0.68 和 1.26 dB。首点 C3 两路表观值相差超过 10 Ω，C4 高频还能出现负附加损耗。失配、回流位置、材料和连接状态均能改变插损，不能据此把全部超额损耗指定给某个触点。即使电阻很大，静态互易电阻网络也无法产生 C3 Thru2 的正反差。

每桥总附加串联电阻取 0.05、0.5、5、20 Ω，两桥相同，等效均匀分布于 2 mm 跨段。另将远端两个法兰各自回流串联电阻取 0.1、1、10、30 Ω，采用端口串联近似。高值是严重接触劣化的压力测试。CFRP 用标量 5、16.5、40 kS/m，在原网格 29 个频点比较，覆盖四个频段。其余扫描保留 201 点。下表给出 **C3−C4 相对固定模型的平均有符号幅值变化 / 平均绝对相位变化**，不代表对实测的误差。""")
rows=[]
for k in L[1:]+['sigma5k','sigma16k5','sigma40k']:
 z=[one(s,scenario=k,case='C3-C4',path=t,band='45-150') for t in names[2:]]
 rows.append([k,int(z[0].n)]+[f'{u.mean_change_dB:+.3f} / {u.mean_abs_change_deg:.2f}°' for u in z])
add(table(['单因素','45–150 MHz 点数','NEXT dB / °','FEXT dB / °'],rows))
add("""在所选标量电导率范围内，核心差值对电导率的平均响应很小。极高的桥接电阻会明显改变差值。两桥对称扰动未覆盖 C3 与 C4 分别拆装引起的不等接触，不能据此消除混杂因素。没有独立阻抗数据，无法鉴别接触、各向异性、参考面和夹具分别贡献了多少。""")
add(figure('contacts','接触与材料扰动'))
add('[分段附加损耗](loss_scale.csv) · [敏感性分段统计](sensitivity.csv) · [敏感性复数数据](sensitivity_points.csv)')
add("""## 5　总体裁决

**[C] 暂不可用于正文定量验证。** 直接阻塞项为直通非无源与局部不互易、相同物理端口跨文件不一致、C2 的传输功率矛盾、缺失独立校验和拆装重复性。即使舍弃 C2 和 45 MHz 以下数据，C3/C4 的同口变化、接触差异及核心幅相误差依然存在。当前没有可以独立批准的定量子集。物理模型的失配是单独的问题，不能用它反推数据必然错误，也不能把所有失配推给测试系统。

## 6　论文可陈述范围

可在实验记录中写明特定接线下观察到的方向、幅度和频率范围，并把它列为下一轮待检验假设。若必须在论文中提及本轮，建议使用以下限定性表述。

> In a preliminary measurement with two nominally matched unused ports, the edge-bond configuration exhibited higher NEXT and FEXT than the center-bond configuration at all 70 sampled frequencies from 45.255 to 148.6515 MHz. The mean differences were 10.25 and 5.71 dB, respectively. Inconsistencies between port connections and the lack of independent remounting trials precluded quantitative model validation.

不能声称已证实纯拓扑因果效应、宽带稳定抑制、完整模型显著优于消融项、实测与模型定量吻合、外导体旁路已被唯一识别或已排除、已知真实接触电阻与电导率、拆装可重复、全带校准可溯源或已验证噪底。不能将频点数量当作独立样本数，也不要用敏感性曲线替换正式预测。

## 7　最小代价补测顺序

1. **先验证仪器和线缆**。留存校准件实物型号、序列号、证书及仪器调用系数，核实 45 MHz 下限。记录功率、IF 带宽、平均次数、扫频方向与端口延迟。校准后及测量结束用独立已知直通或衰减器做双向幅相、反射与无源性检查。两端分别接独立匹配负载测隔离，复现测量时的线缆摆位和弯折。若前后校验漂移超过独立标准及仪器不确定度预算，先排除漂移再测样件。
2. **先复现异常，少量接线即可**。复查 SMA 编号、线高、端接和 C4 的 0、+10 mm 朝向。逐次记录接线照片，使用经核验的独立 50 Ω 负载，避免给闲置口引入共同接地。保持线缆位置固定，复测 C1 两直通和 C3 Thru2，后者加密 140–165 MHz，正反扫和对调端口检查异常跟随哪一侧。C4 Thru1、C2 FEXT 保留每次重测，检查 S22。以复数同口反射与功率必要条件复验接线一致性。
3. **辨认旁路**。优先测 C2 的 Thru1、NEXT、FEXT，分别改变磁环配置与外导体走线，每次只改一项并重做校验。保留 300 kHz、18–25 MHz、100–120 MHz 等特征区，条件允许时同步测外导体共模电流。对 C3/C4 复验同样操作，若方向或差值随屏蔽布置大幅改变，需先固定或独立表征该边界。
4. **复测核心对照**。同一组桥条、螺钉、扭矩和线位，按 C3–C4–C4–C3 交替，建议每构型至少 3 次独立拆装，每次记录四种接线的全部复参数和前后检查。另做不拆装重复扫频，分离仪器漂移与拆装离散。优先覆盖 45–150 MHz 并查高频反转。报告各次配对差、离散和不确定度，确认效应大于重复与布线扰动后再讨论方向稳定性。
5. **恢复定量验证前独立定参**。Kelvin 四线测每个搭接面与 CFRP 侧法兰，记录紧固前后和拆装变化。对同批 CFRP 试片实测厚度、铺层方向，采用适合各向异性试片的四探针或经修正的范德堡法，区分纵横电导率与射频面阻抗。独立记录参数及其区间后冻结预测，再用未用于定参的样件数据比较三模型的全带幅相和复数误差。直流导通不等于射频回流阻抗已知。

## 附表　TC-DG-MTL 分段 MAE（dB / °）

### 各对照的复传输比""")
add(errtab(r,['C3-C4','C3-C1','C4-C1','C2-C1'],'ratio'))
for e in ['S11','S22']:
 add('### 各次接线的 '+e)
 add(errtab(a,cases,e))
add("""## 数据、脚本和复核

在本分析目录下按下列顺序执行。原数据、CAD、核心求解器和双线参考保持在原有相邻目录。先运行门控脚本，确认异常记录，再执行模型。使用 Python、NumPy、SciPy、pandas、Matplotlib、scikit-rf 与 Markdown。运行中间矩阵放在本目录 cache 下。脚本不修改输入。""")
doc.append('\n'.join('    python -B '+n+'.py' for n in ['gate','plots','crosscheck','power_check','model','stress','compare','diagnostics','verify','readback','report']))
add("""scikit-rf 独立回读 16 份实测 S2P 及 12 份仿真 S4P，频率和参考阻抗一致。相对于本分析各自保存的复数数组，最大元素绝对差分别为 2.36×10⁻¹⁶ 与 7.11×10⁻¹⁶。此项只核对格式和通道顺序。[独立读取记录](touchstone_check.json)

[输入 SHA-256](inputs.json) · [CAD 参数](cad.json) · [实测复矩阵](measured.npz) · [正式四端口复矩阵](formal.npz) · [接触和外部回路](stress.npz) · [电导率抽样](sigma_only.npz) · [摘要](summary.json)

实测数组 S 的维度依次为构型、接线、频率、接收口、激励口。正式数组 S 的维度为模型、构型、频率、接收口、激励口。构型顺序 C1 至 C4，接线为 Thru1、Thru2、NEXT、FEXT，模型为 TC-DG-MTL、Legacy_DG、Zs_only。所有表中的小数舍入仅用于显示。""")
assert fingerprint()==json.loads((D/'inputs.json').read_text())
def records(df):return json.loads(df.to_json(orient='records',force_ascii=False,double_precision=15))
out=dict(decision='C',quantitative_use=False,acquisition='2026-12-18',reason=['through passivity violations','reciprocity anomaly','connection-dependent reflections','power inconsistency','no independent repeatability or verification'],input_sha256=fingerprint(),metadata=records(read('metadata')),gate=records(q),topology=records(select(m,contrast='C3-C4')),transmission_power=records(read('power_bound')),solver=records(check),formal_error=records(select(a,band=bb)),contrast_error=records(select(r,band=bb)),diagnostic_only=records(select(s,case='C3-C4',band='45-150')),fixed=dict(sigma_Al_S_m=2e7,sigma_CFRP_S_m=16500,Rc_ohm=0,shield=False,height_mm=6,spacing_mm=20,bridge_y_mm={'C3':[-40,40],'C4':[0,10]}))
(D/'summary.json').write_text(json.dumps(out,ensure_ascii=False,allow_nan=False,indent=2),encoding='utf-8')
import markdown,re
md='\n\n'.join(doc)+'\n'
(D/'REPORT.md').write_text(md,encoding='utf-8')
body=markdown.markdown(md,extensions=['tables','sane_lists'])
html="""<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>E7 | 50 Ω 双线实测与零拟合复核</title><style>
body{font:16px/1.74 "Microsoft YaHei",sans-serif;max-width:1100px;margin:3% auto;padding:0 3%;color:#1d3040}h1,h2,h3{line-height:1.4;color:#104861}h2{margin-top:2em;border-top:2px solid #297883;padding-top:.6em}a{color:#005e89}blockquote{margin:1em;padding:1em;background:#f4f7f8;border-left:4px solid teal}table{font-size:13px;border-collapse:collapse;width:100%;font-variant-numeric:tabular-nums}th{background:#1e5269;color:white}td,th{text-align:right;padding:.28em .6em;border-bottom:1px solid #dee7e9}tr:nth-child(even){background:#f0f6f8}td:first-child,th:first-child{text-align:left}img{max-width:100%}li{margin:.6em 0}tr,img{break-inside:avoid}h2,h3{break-after:avoid}@media(max-width:770px){table{display:block;overflow:auto;white-space:nowrap}}</style><body>"""+body+'</body></html>'
(D/'REPORT.html').write_text(html,encoding='utf-8')
for u in re.findall('(?:href|src)="([^"]+)"',body):
 if not u.startswith('https://'):assert (D/u).exists(),u
print('Report OK',len(md),'chars',body.count('<table>'),'tables',body.count('<img'),'images')

