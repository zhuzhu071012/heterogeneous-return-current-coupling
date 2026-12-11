"""Postprocess saved HFSS Touchstone + frozen FEKO/MTL; no new solves."""
from pathlib import Path
import re,json,csv,hashlib
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).parent
BASE=ROOT.parent/'gassab_skin_proximity_20261113'
RISER=ROOT.parent/'gassab_riser_20261113'


def read_s4(path):
    t=path.read_text();order=re.findall(r'! Port\[\d+\] = (\S+)',t)
    assert order==['P1','P2','P3','P4'],order
    header=next(line.upper().split() for line in t.splitlines() if line.startswith('#'))
    assert header[2:5]==['S','MA','R'] and float(header[5])==100
    a=np.array([float(v) for line in t.splitlines() if line.strip() and line.lstrip()[0] not in '!#' for v in line.split('!')[0].split()])
    assert len(a)==33, 'Expected exactly one directly solved frequency'
    pairs=a[1:].reshape(4,4,2);S=pairs[:,:,0]*np.exp(1j*np.deg2rad(pairs[:,:,1]))
    return a[0]*{'GHZ':1e9,'MHZ':1e6,'HZ':1}[header[1]],S


def feko7(index):
    with (RISER/'field'/f'copper_{index:03d}_b7_loads.csv').open() as h:rows=list(csv.DictReader(h))
    by={int(r['label'].replace('LZLoad','')):r for r in rows}
    I=np.array([float(by[j]['current_real_A'])+1j*float(by[j]['current_imag_A']) for j in range(1,5)])
    s=-200*I;s[0]+=1;return s


def db(x):return 20*np.log10(np.maximum(abs(x),1e-300))


def main():
    base=np.load(BASE/'S_comparison.npz');rows=[];cases={};summary=[];hashes={};pass_rows=[]
    data_root=ROOT/'evidence' if (ROOT/'evidence/evidence_manifest.json').exists() else ROOT
    reference_files=[BASE/'S_comparison.npz']
    for folder in sorted(data_root.iterdir()):
        if not folder.is_dir() or not (folder/'network.s4p').exists():continue
        f,S=read_s4(folder/'network.s4p');index=int(np.argmin(abs(base['f_Hz']-f)))
        assert abs(base['f_Hz'][index]-f)<.01
        mtl=base['tf_increment'][index];copper=base['S_FEKO_copper'][list(base['indices_FEKO_copper']).index(index)]
        variants={'MTL_TF':mtl,'FEKO_original':copper,'FEKO_bridge7':feko7(index)}
        reference_files.append(RISER/'field'/f'copper_{index:03d}_b7_loads.csv')
        passes={}
        for path in sorted(folder.glob('pass_*.s4p')):
            _,sp=read_s4(path);passes[int(path.stem.split('_')[1])]=sp
            hashes[str(path)]=hashlib.sha256(path.read_bytes()).hexdigest()
            for j in range(4):
                pass_rows.append(dict(case=folder.name,pass_number=int(path.stem.split('_')[1]),Sij=f'S{j+1}1',
                    real=float(sp[j,0].real),imag=float(sp[j,0].imag),magnitude_dB=float(db(sp[j,0])),
                    phase_relative_MTL_deg=float(np.angle(sp[j,0]/mtl[j],deg=True))))
        ct=(folder/'convergence.txt').read_text()
        convergence=[dict(pass_number=int(m[0]),solved_elements=int(m[1]),delta_s=None if m[2]=='N/A' else float(m[2]))
                     for m in re.findall(r'^\s*(\d+)\|\s*(\d+)\|\s*(N/A|[0-9.eE+\-]+)\|',ct,re.M)]
        last_pass=convergence[-1]['pass_number']
        np.testing.assert_allclose(passes[last_pass],S,rtol=1e-12,atol=1e-14)
        changed=len(passes)<2 or any(np.linalg.norm(passes[j]-passes[last_pass])>1e-10 for j in passes if j!=last_pass)
        assert changed,'Adaptive pass exports appear identical despite nonzero convergence; inspect export semantics'
        last_change=abs(passes[last_pass][:,0]-passes[last_pass-1][:,0]) if last_pass-1 in passes else None
        for name,vec in dict(variants,HFSS=S[:,0]).items():
            for j in range(4):
                rows.append(dict(case=folder.name,frequency_Hz=f,model=name,Sij=f'S{j+1}1',real=float(vec[j].real),imag=float(vec[j].imag),
                    magnitude_dB=float(db(vec[j])),phase_relative_MTL_deg=float(np.angle(vec[j]/mtl[j],deg=True)),
                    complex_difference_MTL=float(abs(vec[j]-mtl[j]))))
        sg=dict(case=folder.name,f_Hz=f,convergence=convergence,solver_converged='Converged : Yes' in ct,
            reciprocity_relative=float(np.linalg.norm(S-S.T)/np.linalg.norm(S)),max_singular_value=float(np.linalg.svd(S,compute_uv=False)[0]),
            S21_dB=float(db(S[1,0])),S21_phase_relative_MTL_deg=float(np.angle(S[1,0]/mtl[1],deg=True)),
            last_pass_complex_change=None if last_change is None else [float(v) for v in last_change],
            S21_last_pass_phase_change_deg=float(np.angle(passes[last_pass][1,0]/passes[last_pass-1][1,0],deg=True)) if last_pass-1 in passes else None,
            S21_last_pass_magnitude_change_dB=float(db(passes[last_pass][1,0])-db(passes[last_pass-1][1,0])) if last_pass-1 in passes else None,
            physical_validation=False)
        summary.append(sg);cases[folder.name]=dict(f=f,S=S,passes=passes,reference=variants,convergence=convergence)
        hashes[str(folder/'network.s4p')]=hashlib.sha256((folder/'network.s4p').read_bytes()).hexdigest()
    assert cases
    for path in set(reference_files):hashes[str(path)]=hashlib.sha256(path.read_bytes()).hexdigest()
    with (ROOT/'comparison.csv').open('w',newline='',encoding='utf-8') as h:
        w=csv.DictWriter(h,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    with (ROOT/'adaptive_passes.csv').open('w',newline='',encoding='utf-8') as h:
        w=csv.DictWriter(h,fieldnames=list(pass_rows[0]));w.writeheader();w.writerows(pass_rows)
    (ROOT/'comparison_summary.json').write_text(json.dumps(dict(cases=summary,input_hashes=hashes),indent=2))
    np.savez_compressed(ROOT/'parsed_networks.npz',**{k:v['S'] for k,v in cases.items()})
    plt.rcParams.update({'font.family':['Microsoft YaHei','Times New Roman'],'font.size':11,'mathtext.fontset':'stix',
                         'axes.unicode_minus':False,'savefig.dpi':220,'pdf.fonttype':42})
    figs=ROOT/'figures';figs.mkdir(exist_ok=True)
    # Only compare actual identical frequency points. No invented sweep.
    for freq in sorted(set(v['f'] for v in cases.values())):
        selected={k:v for k,v in cases.items() if v['f']==freq};first=next(iter(selected.values()))
        fig,axes=plt.subplots(2,2,figsize=(11.6,8.2))
        colors=['#0072B2','#CC79A7','#009E73','#56B4E9']
        for color,(case,data) in zip(colors,selected.items()):
            p=sorted(data['passes']);ss=np.array([data['passes'][j][:,0] for j in p]);mtl=data['reference']['MTL_TF']
            axes[0,0].plot(p,db(ss[:,1]),'o-',color=color,label='HFSS '+case)
            # Unwrap only integer 360-degree branches across adaptive passes.
            # No fitted phase offset, delay, or polarity change is applied.
            axes[0,1].plot(p,np.rad2deg(np.unwrap(np.angle(ss[:,1]/mtl[1]))),'o-',color=color,label='HFSS '+case)
            axes[1,0].plot(p,db(ss[:,0]),'o-',color=color,label='HFSS '+case)
            axes[1,1].semilogy(p[1:],[float(np.max(abs(ss[j]-ss[j-1]))) for j in range(1,len(p))],'o-',color=color,label='HFSS '+case)
        ref=first['reference'];mtl=ref['MTL_TF']
        for name,col,ls in [('MTL_TF','#D55E00','--'),('FEKO_bridge7','#222222',':')]:
            s=ref[name];label='趋肤＋邻近 MTL' if name=='MTL_TF' else '铜 FEKO：桥线7段'
            axes[0,0].axhline(db(s[1]),color=col,ls=ls,label=label)
            axes[0,1].axhline(np.angle(s[1]/mtl[1],deg=True),color=col,ls=ls,label=label)
            axes[1,0].axhline(db(s[0]),color=col,ls=ls,label=label)
        titles=[r'主线传输 $S_{21}$',r'$S_{21}$ 相对 MTL 的相差',r'输入反射 $S_{11}$',r'HFSS 四个输出的最大末步变化']
        ylabels=['幅值（dB）','沿自适应轮次展开的相差（°）','幅值（dB）',r'$\max_i |S_{i1}^{(n)}-S_{i1}^{(n-1)}|$']
        for ax,title,ylabel in zip(axes.flat,titles,ylabels):
            ax.set_title(title);ax.set_xlabel('HFSS 自适应轮次');ax.set_ylabel(ylabel);ax.grid(alpha=.2);ax.set_xticks([1,2,3,4]);ax.legend(fontsize=8)
        fig.suptitle(f'完整 1.8 m 铜线束：HFSS / FEKO / MTL，{freq/1e9:.6f} GHz',fontsize=16)
        fig.tight_layout(rect=[0,.09,1,.94]);fig.text(.5,.025,'HFSS 采用有限端口间隙与材料表面阻抗地层；各档未通过独立数值验收前，曲线只用于诊断。\n不调整材料、端接、相位或延时；本图不是宽频扫描。',ha='center',fontsize=10,color='#555555')
        for ext in ['png','pdf']:fig.savefig(figs/f'comparison_{freq/1e9:.6f}GHz.{ext}',bbox_inches='tight')
        plt.close(fig)
    print(json.dumps(summary,indent=2))


if __name__=='__main__':main()
