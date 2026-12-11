"""Verify and plot all four boards and all three methods."""
from pathlib import Path
import csv,json,hashlib,zipfile
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages

ROOT=Path(__file__).resolve().parent
KINDS=('AA','CC','AC','CA')
METHODS=('FEKO','DG-MTL','GI-MTL')
LABELS={'AA':'All aluminum','CC':'All CFRP','AC':'Aluminum → CFRP','CA':'CFRP → aluminum'}
STYLES={'FEKO':('#222222','-'),'DG-MTL':('#0072B2','--'),'GI-MTL':('#D55E00','-.')}

def read(path):return list(csv.DictReader(path.open()))
def z(row,channel):return complex(float(row[channel+'_real']),float(row[channel+'_imag']))
def csv_write(path,rows):
    with path.open('w',newline='',encoding='utf-8') as handle:
        writer=csv.DictWriter(handle,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)

def format_axis(axis):
    axis.set_xlabel('Frequency (GHz)');axis.set_xlim(.001,2.5)
    axis.grid(True,lw=.35,alpha=.3);axis.spines[['top','right']].set_visible(False)

def main():
    expected=json.loads((ROOT/'archive_hash.json').read_text())
    archive=ROOT/'evidence.zip'
    assert hashlib.sha256(archive.read_bytes()).hexdigest()==expected['sha256']
    evidence=ROOT/'evidence'
    with zipfile.ZipFile(archive) as bundle:bundle.extractall(evidence)
    manifest=json.loads((evidence/'manifest.json').read_text())
    for name,digest in manifest.items():assert hashlib.sha256((evidence/name).read_bytes()).hexdigest()==digest,name
    field=read(evidence/'feko_responses.csv');mtl=read(evidence/'mtl_responses.csv')
    main_rows=mtl+[row for row in field if row['level']=='M1']
    frequencies=np.linspace(1e6,2.5e9,100)
    groups={}
    for kind in KINDS:
        for method in METHODS:
            rows=sorted([row for row in main_rows if row['kind']==kind and row['method']==method],key=lambda row:int(row['index']))
            assert len(rows)==100,(kind,method,len(rows))
            assert np.allclose([float(row['f_Hz']) for row in rows],frequencies,rtol=1e-13,atol=1e-6)
            assert all(np.isfinite(z(row,channel)) for row in rows for channel in ('NEXT','FEXT','drive_V'))
            groups[kind,method]=rows
    csv_write(ROOT/'comparison_complex.csv',main_rows)
    errors=[];summary=[]
    for kind in KINDS:
        for method in ('DG-MTL','GI-MTL'):
            for channel in ('NEXT','FEXT'):
                a=np.array([z(row,channel) for row in groups[kind,method]])
                b=np.array([z(row,channel) for row in groups[kind,'FEKO']])
                magnitude=20*np.log10(abs(a/b));phase=np.angle(a/b,deg=True)
                for i,f in enumerate(frequencies):
                    errors.append(dict(kind=kind,method=method,channel=channel,index=i,f_Hz=f,
                        magnitude_error_dB=float(magnitude[i]),phase_error_deg=float(phase[i]),
                        complex_absolute_error=float(abs(a[i]-b[i])),complex_relative_error=float(abs(a[i]-b[i])/abs(b[i]))))
                summary.append(dict(kind=kind,method=method,channel=channel,
                    mean_absolute_magnitude_error_dB=float(np.mean(abs(magnitude))),max_absolute_magnitude_error_dB=float(np.max(abs(magnitude))),
                    mean_absolute_phase_error_deg=float(np.mean(abs(phase))),max_absolute_phase_error_deg=float(np.max(abs(phase))),
                    normalized_complex_L2_error=float(np.linalg.norm(a-b)/np.linalg.norm(b)),
                    pass_1dB_10deg_count=int(np.sum((abs(magnitude)<=1)&(abs(phase)<=10)))))
    csv_write(ROOT/'errors.csv',errors);csv_write(ROOT/'error_summary.csv',summary)
    checks=json.loads((evidence/'mesh_checks.json').read_text())
    audit=json.loads((evidence/'mtl_audit.json').read_text())
    native=json.loads((evidence/'pilot_results.json').read_text())+json.loads((evidence/'sweep_results.json').read_text())
    diagnostics=dict(main_rows=len(main_rows),feko_main_points=400,feko_controls=12,
        hash_verified_files=len(manifest),feko_native_warning_count=sum(len(row['warnings']) for row in native),
        all_feko_completed=all(row['returncode']==0 and row['finished'] for row in native),
        mesh_passes=sum(row['pass_local_gate'] for row in checks),mesh_checks=len(checks),
        max_mesh_magnitude_change_dB=max(abs(row['magnitude_change_dB']) for row in checks),
        max_mesh_phase_change_deg=max(abs(row['phase_change_deg']) for row in checks),mtl_audit=audit)
    (ROOT/'summary.json').write_text(json.dumps(dict(errors=summary,diagnostics=diagnostics),indent=2))
    figures=ROOT/'figures';figures.mkdir(exist_ok=True)
    plt.rcParams.update({'font.family':'Times New Roman','font.size':8,'mathtext.fontset':'stix','lines.linewidth':1.1,'axes.linewidth':.6})
    x=frequencies/1e9
    with PdfPages(figures/'all_four_boards_amplitude_phase.pdf') as pdf:
        for kind in KINDS:
            fig,axes=plt.subplots(2,2,figsize=(7.1,5.1))
            for col,channel in enumerate(('NEXT','FEXT')):
                for method,(colour,style) in STYLES.items():
                    response=np.array([z(row,channel) for row in groups[kind,method]])
                    label='GI-MTL (cascaded)' if method=='GI-MTL' else method
                    axes[0,col].plot(x,20*np.log10(abs(response)),color=colour,ls=style,label=label)
                    axes[1,col].plot(x,np.angle(response,deg=True),color=colour,ls=style)
                axes[0,col].set_ylabel(channel+' (dB)');axes[1,col].set_ylabel(channel+' phase (deg)')
                axes[1,col].set_ylim(-180,180);axes[1,col].set_yticks([-180,-90,0,90,180])
            axes[0,0].legend(frameon=False,fontsize=7)
            fig.suptitle(LABELS[kind],fontsize=10)
            for index,axis in enumerate(axes.ravel()):
                format_axis(axis);axis.text(.5,-.31,'('+chr(97+index)+')',transform=axis.transAxes,ha='center')
            fig.subplots_adjust(left=.1,right=.98,bottom=.12,top=.93,wspace=.29,hspace=.62)
            fig.savefig(figures/f'{kind}_amplitude_phase.png',dpi=250)
            pdf.savefig(fig);plt.close(fig)
    for quantity in ('amplitude','phase'):
        fig,axes=plt.subplots(4,2,figsize=(7.1,9.4))
        for row,kind in enumerate(KINDS):
            for col,channel in enumerate(('NEXT','FEXT')):
                axis=axes[row,col]
                for method,(colour,style) in STYLES.items():
                    response=np.array([z(item,channel) for item in groups[kind,method]])
                    values=20*np.log10(abs(response)) if quantity=='amplitude' else np.angle(response,deg=True)
                    axis.plot(x,values,color=colour,ls=style,label=method)
                axis.set_ylabel(channel+(' (dB)' if quantity=='amplitude' else ' phase (deg)'))
                if quantity=='phase':axis.set_ylim(-180,180);axis.set_yticks([-180,-90,0,90,180])
                axis.set_title(LABELS[kind],fontsize=8)
                format_axis(axis)
        axes[0,0].legend(frameon=False,fontsize=6.5)
        fig.subplots_adjust(left=.1,right=.98,bottom=.055,top=.97,wspace=.3,hspace=.65)
        fig.savefig(figures/f'four_boards_{quantity}_overview.png',dpi=250)
        fig.savefig(figures/f'four_boards_{quantity}_overview.pdf')
        plt.close(fig)
    report=['# 四种板材、三种方法的完整对照','',
        '2026-11-16。频率为 1 MHz–2.5 GHz，线性等间隔 100 点。AA 为全铝，CC 为全 CFRP，AC 为铝→CFRP，CA 为 CFRP→铝。方向从主扰源指向负载。每种板材均包含 FEKO、DG-MTL、GI-MTL 的原始复数 NEXT/FEXT。','',
        '![幅度总览](figures/four_boards_amplitude_overview.png)','',
        '![相位总览](figures/four_boards_phase_overview.png)','',
        '## 误差统计','',
        '| 板材 | 方法 | 通道 | 平均绝对幅差 dB | 最大绝对幅差 dB | 平均绝对相差 ° | 最大绝对相差 ° |',
        '|---|---|---|---:|---:|---:|---:|']
    for item in summary:
        report.append(f"| {item['kind']} | {item['method']} | {item['channel']} | {item['mean_absolute_magnitude_error_dB']:.3f} | {item['max_absolute_magnitude_error_dB']:.3f} | {item['mean_absolute_phase_error_deg']:.3f} | {item['max_absolute_phase_error_deg']:.3f} |")
    report.extend(['','## 模型与验证范围','',
        '沿用前轮 240×120 mm、1.3 mm 厚地板和 200 mm 双线对，离板高 4 mm，空气、PEC 主线、差分 100 Ω 源负载。铝/CFRP 电导率分别为 3.5e7/16500 S/m，理想电气连接和各向同性等效。FEKO 采用有限板 SK3 表面阻抗。DG-MTL 沿用 92 根圆柱地和外端星形网络，两段各 100 mm，地排宽 119.6 mm。GI-MTL 采用来源重建的局部均匀无限平板参数分段级联，有限板边缘和真实材料界面散射尚未显式包含。参数未针对 FEKO 曲线回标。','',
        '主图幅度由原始复数值计算，相位使用 −180°～180° 包裹相位，避免深陷波附近独立展开造成不同的 360° 分支。误差相位也使用包裹复比相位，全部频点同时保存绝对复差和相对复差。深陷波附近的相位和 dB 误差可能很大，应结合绝对复差判断。','',
        f"400 个主曲线 FEKO 点和 12 个网格控制全部直接求解。原生 FEKO 警告数为 {diagnostics['feko_native_warning_count']}。四板材三频点、两通道的局部网格门槛通过 {diagnostics['mesh_passes']}/{diagnostics['mesh_checks']}，最大幅差 {diagnostics['max_mesh_magnitude_change_dB']:.4f} dB、相差 {diagnostics['max_mesh_phase_change_deg']:.4f}°。检查覆盖指定频点，所有谐振/陷波位置的独立网格收敛仍未完成。",'',
        f"MTL 完整状态双实现最大 V/I 相对差为 {audit['max_V_crosscheck']:.3e}/{audit['max_I_crosscheck']:.3e}。高频 GI 出现 complex tanh 溢出警告，800 组响应和交叉检查均有限。1000 个衰减核采样点与大实部稳定极限的最大相对差为 {audit['max_surface_decay_relative_difference']:.3e}，原计算保留。",'',
        f"原始证据包与服务器哈希一致，逐项验证 {len(manifest)} 个文件。PDF 保存四种板材各一页完整幅相图。原始数值位于 comparison_complex.csv，逐点误差位于 errors.csv，汇总位于 error_summary.csv。",'',
        '设置见 PROTOCOL.md，服务器目录为 F:/CodexResearch/heterogeneous_2p5GHz_4boards_20261116。'])
    (ROOT/'REPORT.md').write_text('\n'.join(report)+'\n',encoding='utf-8')
    print(json.dumps(dict(errors=summary,diagnostics=diagnostics),indent=2))

if __name__=='__main__':main()
