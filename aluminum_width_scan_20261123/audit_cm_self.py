"""Existing-data audit only: common-mode reflection/through/coupling, no new solves."""
from pathlib import Path
import csv,re,json
import numpy as np,pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
P=Path(__file__).resolve().parent;O=P/'cm_self_audit';O.mkdir(exist_ok=True)
plt.rcParams.update({'font.family':'Times New Roman','mathtext.fontset':'stix','font.size':9,'savefig.dpi':220})
STYLES={'FEKO':dict(color='black',lw=1.5,ls='-'),'DG-MTL':dict(color='#0072B2',lw=1.4,ls='--'),'GI-MTL':dict(color='#D55E00',lw=1.4,ls='-.')}
def z(d,k):return d[k+'_real'].to_numpy()+1j*d[k+'_imag'].to_numpy()
def db(a):return 20*np.log10(np.maximum(abs(a),1e-16))
def phase(a):
    x=np.angle(a,deg=True);x[np.flatnonzero(abs(np.diff(x))>180)+1]=np.nan;return x
def main():
    data=pd.read_csv(P/'comparison_complex.csv');data=data[data['mode']=='CM'];rows=[];checks=[]
    for (width,method),d0 in data.groupby(['width_mm','method']):
        d=d0.sort_values('index');values={}
        for j in range(4):values[f'Scc{j+1}1']=2*(z(d,f'port{2*j+1}')+z(d,f'port{2*j+2}'))-(1 if j==0 else 0)
        for i in range(len(d)):
            r=dict(width_mm=int(width),method=method,index=int(d['index'].iloc[i]),f_Hz=float(d.f_Hz.iloc[i]))
            for ch,v in values.items():r[ch+'_real']=float(v[i].real);r[ch+'_imag']=float(v[i].imag)
            rows.append(r)
            if method=='FEKO':
                path=(P/'results/baseline/field'/f'AA_M2_i{i:03d}_sp.csv') if width==120 else (P/'results/field'/f'W{width:03d}_base_i{i:03d}_sp.csv')
                S=np.zeros((8,2),complex)
                for rr in csv.DictReader(path.open()):
                    a,b=map(int,re.findall(r'\d+',rr['parameter']));S[a-1,b-1]=complex(float(rr['real']),float(rr['imag']))
                for j in range(4):checks.append(abs(values[f'Scc{j+1}1'][i]-.5*S[2*j:2*j+2,:].sum()))
    result=pd.DataFrame(rows);result.to_csv(O/'mixed_mode_Scc.csv',index=False);assert max(checks)<1e-12
    errors=[]
    for width in (60,120,240):
        ref=result[(result.width_mm==width)&(result.method=='FEKO')].sort_values('index')
        for method in ('DG-MTL','GI-MTL'):
            d=result[(result.width_mm==width)&(result.method==method)].sort_values('index')
            for channel in ('Scc11','Scc21','Scc31','Scc41'):
                for band,lo,hi in [('full',1e6,2.5e9),('first_feature',.45e9,.9e9)]:
                    ii=(d.f_Hz>=lo)&(d.f_Hz<=hi);a=z(d,channel)[ii];b=z(ref,channel)[ii];phaseerr=abs(np.angle(a*np.conj(b),deg=True));magerr=abs(db(a)-db(b))
                    errors.append(dict(width_mm=width,method=method,channel=channel,band=band,points=len(a),relative_complex_L2=float(np.linalg.norm(a-b)/np.linalg.norm(b)),max_absolute_complex=float(max(abs(a-b))),median_abs_magnitude_dB=float(np.median(magerr)),max_abs_magnitude_dB=float(max(magerr)),median_abs_phase_deg=float(np.median(phaseerr)),max_abs_phase_deg=float(max(phaseerr)),reference_min_magnitude_dB=float(min(db(b)))))
    err=pd.DataFrame(errors);err.to_csv(O/'errors.csv',index=False)
    for width in (60,120,240):
        fig,axs=plt.subplots(2,2,figsize=(10,6),sharex=True)
        for col,ch in enumerate(('Scc11','Scc21')):
            for method in STYLES:
                d=result[(result.width_mm==width)&(result.method==method)].sort_values('index');v=z(d,ch)
                axs[0,col].plot(d.f_Hz/1e9,db(v),label=method,**STYLES[method]);axs[1,col].plot(d.f_Hz/1e9,phase(v),**STYLES[method])
            axs[0,col].set_title(f'{width} mm | '+ch+(' reflection' if col==0 else 'through'));axs[0,col].set_ylabel('Magnitude (dB)');axs[1,col].set_ylabel('Phase (deg)');axs[1,col].set_xlabel('Frequency (GHz)')
            for row in (0,1):axs[row,col].grid(alpha=.25);axs[row,col].set_xlim(0,2.5)
        axs[0,0].legend();fig.tight_layout()
        for ext in ('png','pdf'):fig.savefig(O/f'CM_self_{width}mm.{ext}',bbox_inches='tight')
        plt.close(fig)
    checks=dict(native_Scc_voltage_reconstruction_max_absolute=float(max(checks)),reconstructed_Feko_cases=300,source_emf_per_wire_peak_V=.5,single_ended_reference_ohm=50.,modal_common_voltage_current_reference_ohm=25.,new_physical_solves=0)
    (O/'checks.json').write_text(json.dumps(checks,indent=2))
    sel=err[(err.width_mm==120)&(err.band=='full')]
    report=['# 现有数据：CM主通道与串扰分开核查','没有新增FEKO、MTL或参数提取。使用已完成的三板宽、100频点数据。',
    '每根线50 Ω端口、共模源e=(0.5,0.5)V。以加载间隙电压Vp重构：Scc11=2(Vp1+Vp2)−1；Scc21=2(Vp3+Vp4)；受扰近端Scc31=2(Vp5+Vp6)，远端Scc41=2(Vp7+Vp8)。这是相同50 Ω单端参考下的单位功率混模变换，按Vc/Ic定义的共模参考为25 Ω。未改用主线对板绝对电压。',
    f'300个FEKO案例均直接由原生两列S独立核对上述四个Scc，最大绝对差{checks["native_Scc_voltage_reconstruction_max_absolute"]:.3e}。',
    '| 通道 | 方法 | 复数相对L2 | 幅差中位数 dB | 相差中位数 ° | 最大相差 ° |','|---|---|---:|---:|---:|---:|']
    for _,r in sel.iterrows():report.append(f'| {r.channel} | {r.method} | {r.relative_complex_L2:.3f} | {r.median_abs_magnitude_dB:.3f} | {r.median_abs_phase_deg:.3f} | {r.max_abs_phase_deg:.3f} |')
    report+=['','主通道比串扰通道接近，但不等于主通道已独立验证。反射接近零时其相位本身不稳健；即使主通道只有小幅相差，也可能显著改变弱串扰的抵消条件。各通道范数不同，不能把各自归一化的L2当作相同绝对误差来比较。完整errors.csv保留绝对复数差、最大误差与首组窗口统计。',
    f'![120mm主通道](<{(O/"CM_self_120mm.png").as_posix()}>)']
    # Keep Markdown tables contiguous.
    text=[]
    for i,line in enumerate(report):
        if i and not (line.startswith('|') and report[i-1].startswith('|')):text.append('')
        text.append(line)
    (O/'REPORT.md').write_text('\n'.join(text),encoding='utf8')
    print(json.dumps(checks));print(sel.round(4).to_string(index=False))
if __name__=='__main__':main()
