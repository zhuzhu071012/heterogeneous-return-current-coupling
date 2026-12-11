"""Read direct FEKO pilot evidence; no new local solve."""
from pathlib import Path
import json,re,hashlib
import numpy as np
import pandas as pd
P=Path(__file__).resolve().parent;E=P/'evidence_full'
manifest=json.loads((E/'manifest.json').read_text());bad=[k for k,h in manifest.items() if hashlib.sha256((E/k).read_bytes()).hexdigest()!=h];assert not bad,bad
d=pd.concat([pd.read_csv(E/'attempt2/responses.csv'),pd.read_csv(E/'regular_mesh/responses.csv')],ignore_index=True)
d.to_csv(P/'all_pilot_responses.csv',index=False)
summary=[];currents=[];results=[]
for folder in ('field','attempt2/field','regular_mesh/field'):
    for path in (E/folder).glob('*_result.json'):results.append(json.loads(path.read_text()))
for _,r in d.iterrows():
    sub='regular_mesh' if r.level=='M2' else 'attempt2';path=E/sub/'field'/(r['name']+'.out');raw=path.read_text(errors='replace')
    ns=int(re.search(r'Number of metallic segments:\s+(\d+)',raw).group(1));conn=int(re.search(r'Number of connection points:\s+(\d+)',raw).group(1))
    a=[];active=False
    for line in raw.splitlines():
        if 'VALUES OF THE CURRENT IN THE SEGMENTS' in line:active=True;continue
        if not active:continue
        try:v=[float(s) for s in line.split()]
        except ValueError:continue
        if len(v)==10:a.append(v)
        if len(a)==ns:break
    a=np.array(a);assert len(a)==ns and conn==4
    for side,x in [('near',.02),('far',.22)]:
        for pair,y in [('aggressor',-.01),('victim',.01)]:
            ix=(abs(a[:,1]-x)<1e-6)&(abs(a[:,2]-y)<1e-6)&(a[:,3]>.003)&(a[:,3]<.004)
            assert ix.sum()==1;v=a[ix][0];current=v[8]*np.exp(1j*np.deg2rad(v[9]))
            currents.append(dict(kind=r.kind,mode=r['mode'],level=r.level,side=side,pair=pair,x_m=x,y_m=y,z_m=v[3],I_ground_sample_real_A=current.real,I_ground_sample_imag_A=current.imag,I_ground_sample_abs_A=abs(current),sample_type='native .out segment center, not exact junction current'))
    zi=complex(r.Zin_real,r.Zin_imag)
    j=[c for c in currents if c['kind']==r.kind and c['mode']==r['mode'] and c['level']==r.level and c['side']=='near' and c['pair']=='aggressor'][0]
    summary.append(dict(kind=r.kind,mode=r['mode'],level=r.level,Zin_real_ohm=zi.real,Zin_imag_ohm=zi.imag,I_ground_near_abs_A=j['I_ground_sample_abs_A'],native_wire_surface_connections=conn))
pd.DataFrame(summary).to_csv(P/'input_and_ground_current.csv',index=False);pd.DataFrame(currents).to_csv(P/'ground_wire_current_samples.csv',index=False)
changes=[]
for kind in ('AA','AC'):
    for mode in ('DM','CM'):
        a=d[(d.kind==kind)&(d['mode']==mode)&(d.level=='M0')].iloc[0];b=d[(d.kind==kind)&(d['mode']==mode)&(d.level=='M2')].iloc[0]
        for k in ('drive_d','drive_c','Zin','NEXT_d','NEXT_c','FEXT_d','FEXT_c'):
            va=complex(a[k+'_real'],a[k+'_imag']);vb=complex(b[k+'_real'],b[k+'_imag'])
            changes.append(dict(kind=kind,mode=mode,channel=k,M2_minus_M0_dB=float(20*np.log10(abs(vb/va))),phase_delta_deg=float(np.angle(vb/va,deg=True)),absolute_complex_delta=abs(vb-va)))
pd.DataFrame(changes).to_csv(P/'M0_M2_changes.csv',index=False)
v=dict(hash_verified=len(manifest),bad=bad,attempts=len(results),field_solutions=sum(x['finished'] and x['returncode']==0 for x in results),
    failed_prefeko=sum(x['returncode']!=0 for x in results),warning_field_cases=sum(bool(x['warnings']) and x['finished'] for x in results),
    regular_mesh_warning_cases=sum(bool(x['warnings']) for x in results if x['level']=='M2'))
(P/'verification.json').write_text(json.dumps(v,indent=2))
lines=['# 中心接地双50Ω端接：1MHz先导','',
 '用户指定拓扑已落实：每对两根线各经50Ω臂接共同点N，再用一根4mm长、55μm半径的竖直导线接板。四个端部均如此。主扰近端由两个独立源激励，其余三端仅有50Ω双臂。旧悬浮100Ω数据不覆盖，也不作为本拓扑预测。','',
 '![端接与模态](center_grounded_topology.png)','',
 'DM源为−0.5/+0.5 V，CM源为+0.5/+0.5 V；每臂串联50Ω，理想电阻的差模阻抗100Ω、共模阻抗25Ω。两种激励在FEKO峰值相量约定下的理想可用源功率均为1.25mW；早期协议将其写成2.5mW有误，源幅相未改变。','',
 '## 实际核对结果','',
 'AA全铝和AC铝→CFRP各计算DM/CM；原M0/M1及新增规则M2，每组仅1MHz。所有成功原生输出均识别4个线—面连接点。地线端点是板面共享三角形顶点，真实导电连接已建立。','',
 '| 板材 | 激励 | 网格 | 输入阻抗 Ω | 主扰近端地线电流幅值 A |','|---|---|---|---:|---:|']
for r in summary:lines.append(f"| {r['kind']} | {r['mode']} | {r['level']} | {r['Zin_real_ohm']:.6f}+j{r['Zin_imag_ohm']:.6f} | {r['I_ground_near_abs_A']:.4e} |")
lines+=['','地线电流来自原生.out在z≈3.33333mm的线段中心值，输出有效位有限；不是精确节点端电流。不能将加载段中心电流简单相加、忽略分布电荷后当作高精度节点KCL验收。','',
 '## 输出定义','',
 '差模Vd=V上−V下，Id=(I上−I下)/2；共模Vc=(V上+V下)/2，Ic=I上+I下。当前电压以各端部共同点N为参考。NEXT/FEXT同时给出差模/共模输出，因此DM激励可看DM→DM和DM→CM，CM激励可看CM→DM和CM→CM。','',
 '共同点N通过真实地线连接板，不是理想全局零电位。相对N的共模电压，不等于已经取得相对板面的共模电压；后者需要地线电压/一致参考路径另行提取。','',
 '## 失败、警告与精度边界','',
 f'共保留{v["attempts"]}次尝试，{v["field_solutions"]}个场解；首次8次在PREFEKO因CFM续行格式错误退出，未进入场解，后在attempt2修复。',
 f'原M1有{v["warning_field_cases"]}个场解触发WARNING2757（局部三角形横向尺寸与板厚的SK3适用性）；没有隐去警告。规则M2为4mm×2mm网格、7200三角形，警告案例数{v["regular_mesh_warning_cases"]}。',
 'M0/M2响应变化见M0_M2_changes.csv。本轮仅确认接地拓扑及低频差/共模基本行为，不能称完整接触区/全频网格收敛，不能以此替代1MHz–2.5GHz的完整新参考。没有自动提交400点FEKO扫频，也没有将旧GI/DG端部网络直接套用到新接地回路。','',
 '旧WireCurrents的.os/.ol导出仅有文件头，未据此虚构电流；所用线电流取自原生.out，板面.os文件保留。','',
 f'完整来源证据{len(manifest)}项哈希验证通过；原始源代码、失败输入与场解在evidence_full内，顶层PROTOCOL.md保留修正后的功率约定。服务器目录F:/CodexResearch/heterogeneous_center_grounded_20261123，所有本轮任务已结束。']
(P/'REPORT.md').write_text('\n'.join(lines)+'\n',encoding='utf8')
print(json.dumps(v));print(pd.DataFrame(summary).to_string(index=False))
