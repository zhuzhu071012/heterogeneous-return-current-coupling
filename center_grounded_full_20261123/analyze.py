"""Local postprocessing only: no EM/MTL solves or parameter fitting."""
from pathlib import Path
import csv,json,hashlib,re
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.signal import find_peaks
P=Path(__file__).resolve().parent;R=P/'results';F=P/'figures';F.mkdir(exist_ok=True)
plt.rcParams.update({'font.family':'Times New Roman','mathtext.fontset':'stix','font.size':9,'axes.labelsize':10,'axes.titlesize':10,'legend.fontsize':8,'savefig.dpi':220})
KINDS=('AA','CC','AC','CA');TITLES={'AA':'Al / Al','CC':'CFRP / CFRP','AC':'Al / CFRP','CA':'CFRP / Al'}
STYLES={'FEKO':dict(color='black',ls='-',lw=1.5),'DG-MTL':dict(color='#0072B2',ls='--',lw=1.4),'GI-MTL':dict(color='#D55E00',ls='-.',lw=1.4)}
def z(df,c):return df[c+'_real'].to_numpy()+1j*df[c+'_imag'].to_numpy()
def db(v):return 20*np.log10(np.maximum(abs(v),1e-16))
def phase(v):
    a=np.angle(v,deg=True);j=np.flatnonzero(abs(np.diff(a))>180)+1;a[j]=np.nan;return a
def finish(fig,name):
    fig.savefig(F/(name+'.png'),bbox_inches='tight');fig.savefig(F/(name+'.pdf'),bbox_inches='tight');plt.close(fig)
def main():
    manifest=json.loads((R/'manifest.json').read_text(encoding='utf8'))
    bad=[]
    for name,h in manifest.items():
        p=R/Path(name)
        if not p.exists() or hashlib.sha256(p.read_bytes()).hexdigest()!=h:bad.append(name)
    assert not bad,bad[:10]
    feko=pd.read_csv(R/'feko_responses.csv');mtl=pd.read_csv(R/'mtl_responses.csv')
    base=feko[feko.variant=='M2'];corrected=mtl[mtl.variant=='geometry_L'];ideal=mtl[mtl.variant=='ideal_endpoint']
    assert len(base)==800 and len(corrected)==1600 and len(ideal)==1600
    allrows=pd.concat([base,corrected],ignore_index=True);allrows.to_csv(P/'comparison_complex.csv',index=False)
    metrics=[];notches=[];board_changes=[]
    for mode in ('DM','CM'):
        for out in ('d','c'):
            target='DM' if out=='d' else 'CM';key=mode+'_to_'+target
            for isphase in (False,True):
                fig,ax=plt.subplots(4,2,figsize=(9,10.6),sharex=True)
                for row,kind in enumerate(KINDS):
                    for col,ch in enumerate(('NEXT','FEXT')):
                        a=ax[row,col]
                        for meth in STYLES:
                            d=allrows[(allrows.method==meth)&(allrows.kind==kind)&(allrows['mode']==mode)].sort_values('index');v=z(d,ch+'_'+out)
                            a.plot(d.f_Hz/1e9,phase(v) if isphase else db(v),label=meth,**STYLES[meth])
                        a.set_title(f'{kind}: {TITLES[kind]} | {ch}');a.grid(alpha=.25);a.set_xlim(0,2.5)
                        a.set_ylabel('Phase (deg)' if isphase else f'{mode} to {target} (dB)')
                        if row==0 and col==0:a.legend(loc='best')
                        a.text(.5,-.44 if row==3 else -.25,f'({chr(97+row*2+col)})',transform=a.transAxes,ha='center')
                        if row==3:a.set_xlabel('Frequency (GHz)')
                fig.subplots_adjust(hspace=.62,wspace=.28,bottom=.12,top=.95)
                fig.suptitle(f'{mode} excitation, {target} response | grounded 50-ohm center taps',y=.985)
                finish(fig,key+('_phase' if isphase else '_magnitude'))
            for kind in KINDS:
                ref=base[(base.kind==kind)&(base['mode']==mode)].sort_values('index')
                for ch in ('NEXT','FEXT'):
                    rr=z(ref,ch+'_'+out)
                    for meth in ('DG-MTL','GI-MTL'):
                        for variant,dataset in [('geometry_L',corrected),('ideal_endpoint',ideal)]:
                            d=dataset[(dataset.kind==kind)&(dataset['mode']==mode)&(dataset.method==meth)].sort_values('index');vv=z(d,ch+'_'+out)
                            mask=db(rr)>-100;err=db(vv)-db(rr);pe=np.angle(vv*np.conj(rr),deg=True)
                            metrics.append(dict(kind=kind,input=mode,output=target,channel=ch,method=meth,variant=variant,relative_complex_L2=float(np.linalg.norm(vv-rr)/np.linalg.norm(rr)),max_absolute_complex=float(max(abs(vv-rr))),full_median_abs_magnitude_dB=float(np.median(abs(err))),full_max_abs_magnitude_dB=float(max(abs(err))),full_median_abs_phase_deg=float(np.median(abs(pe))),full_max_abs_phase_deg=float(max(abs(pe))),above_minus100dB_count=int(sum(mask)),median_abs_magnitude_dB=float(np.median(abs(err[mask]))) if mask.any() else None,max_abs_magnitude_dB=float(max(abs(err[mask]))) if mask.any() else None,median_abs_phase_deg=float(np.median(abs(pe[mask]))) if mask.any() else None,max_abs_phase_deg=float(max(abs(pe[mask]))) if mask.any() else None))
                    for meth in STYLES:
                        d=allrows[(allrows.kind==kind)&(allrows['mode']==mode)&(allrows.method==meth)].sort_values('index');v=z(d,ch+'_'+out);ii,_=find_peaks(-db(v),prominence=3)
                        for i in ii:notches.append(dict(kind=kind,input=mode,output=target,channel=ch,method=meth,index=int(i),f_MHz=float(d.f_Hz.iloc[i]/1e6),magnitude_dB=float(db(v)[i]),note='sampled local minimum; 25.2424 MHz spacing, not a converged notch estimate'))
    pd.DataFrame(metrics).to_csv(P/'error_summary.csv',index=False);pd.DataFrame(notches).to_csv(P/'sampled_minima.csv',index=False)
    for isphase in (False,True):
        fig,axs=plt.subplots(4,4,figsize=(14,9),sharex=True)
        for row,kind in enumerate(KINDS):
            for col,(mode,out,ch) in enumerate((('DM','d','NEXT'),('DM','d','FEXT'),('CM','c','NEXT'),('CM','c','FEXT'))):
                ax=axs[row,col]
                for meth in STYLES:
                    d=allrows[(allrows.kind==kind)&(allrows['mode']==mode)&(allrows.method==meth)].sort_values('index');v=z(d,ch+'_'+out)
                    ax.plot(d.f_Hz/1e9,phase(v) if isphase else db(v),label=meth,**STYLES[meth])
                ax.grid(alpha=.25);ax.set_xlim(0,2.5)
                if row==0:ax.set_title(mode+' to '+mode+' | '+ch)
                if col==0:ax.set_ylabel(kind+'\n'+('Phase (deg)' if isphase else 'Transfer (dB)'))
                if row==3:ax.set_xlabel('Frequency (GHz)')
        h,l=axs[0,0].get_legend_handles_labels();fig.legend(h,l,ncol=3,loc='upper center',bbox_to_anchor=(.5,1),frameon=False)
        fig.subplots_adjust(top=.92,bottom=.07,left=.065,right=.99,hspace=.28,wspace=.28);finish(fig,'same_mode_overview'+('_phase' if isphase else ''))
    # Same full-wave calculation, board changes only.
    fig,axs=plt.subplots(2,2,figsize=(9,6),sharex=True)
    for row,(mode,out) in enumerate((('DM','d'),('CM','c'))):
        for col,ch in enumerate(('NEXT','FEXT')):
            a=axs[row,col]
            for kind in KINDS:
                d=base[(base.kind==kind)&(base['mode']==mode)].sort_values('index');a.plot(d.f_Hz/1e9,db(z(d,ch+'_'+out)),label=kind,lw=1.3)
            a.set_title(f'{mode} to {mode} | {ch}');a.set_ylabel('Transfer (dB)');a.grid(alpha=.25)
            if row==0 and col==0:a.legend(ncol=2)
            if row==1:a.set_xlabel('Frequency (GHz)')
    fig.tight_layout();finish(fig,'FEKO_material_comparison')
    mesh=[]
    for _,r in feko[feko.variant=='M3'].iterrows():
        old=base[(base.kind==r.kind)&(base['mode']==r['mode'])&(base['index']==r['index'])].iloc[0]
        for ch in ('NEXT_d','NEXT_c','FEXT_d','FEXT_c'):
            a=complex(r[ch+'_real'],r[ch+'_imag']);b=complex(old[ch+'_real'],old[ch+'_imag'])
            mesh.append(dict(kind=r.kind,mode=r['mode'],index=r['index'],f_Hz=r.f_Hz,channel=ch,delta_magnitude_dB=float(db(a)-db(b)),phase_difference_deg=float(np.angle(a*np.conj(b),deg=True)),absolute_complex_difference=float(abs(a-b)),relative_complex_difference=float(abs(a-b)/max(abs(a),1e-16))))
    pd.DataFrame(mesh).to_csv(P/'mesh_changes.csv',index=False)
    wire=[]
    if (R/'wire_responses.csv').exists():
        for _,r in pd.read_csv(R/'wire_responses.csv').iterrows():
            old=base[(base.kind==r.kind)&(base['mode']==r['mode'])&(base['index']==r['index'])].iloc[0]
            for ch in ('NEXT_d','NEXT_c','FEXT_d','FEXT_c'):
                a=complex(r[ch+'_real'],r[ch+'_imag']);b=complex(old[ch+'_real'],old[ch+'_imag'])
                wire.append(dict(kind=r.kind,mode=r['mode'],index=r['index'],f_Hz=r.f_Hz,channel=ch,delta_magnitude_dB=float(db(a)-db(b)),phase_difference_deg=float(np.angle(a*np.conj(b),deg=True)),absolute_complex_difference=float(abs(a-b))))
        pd.DataFrame(wire).to_csv(P/'wire_changes.csv',index=False)
    for mode in ('DM','CM'):
        for out in ('d','c'):
            for ch in ('NEXT','FEXT'):
                ref=base[(base.kind=='AA')&(base['mode']==mode)].sort_values('index');rr=z(ref,ch+'_'+out)
                for kind in ('CC','AC','CA'):
                    d=base[(base.kind==kind)&(base['mode']==mode)].sort_values('index');vv=z(d,ch+'_'+out);mask=(db(rr)>-100)&(db(vv)>-100)
                    delta=abs(db(vv)-db(rr))
                    board_changes.append(dict(kind=kind,reference='AA',input=mode,output='DM' if out=='d' else 'CM',channel=ch,relative_complex_L2=float(np.linalg.norm(vv-rr)/np.linalg.norm(rr)),max_absolute_complex=float(max(abs(vv-rr))),full_median_abs_dB=float(np.median(delta)),full_max_abs_dB=float(max(delta)),full_max_at_MHz=float(d.f_Hz.iloc[np.argmax(delta)]/1e6),median_abs_dB=float(np.median(abs(db(vv)[mask]-db(rr)[mask]))) if mask.any() else None,max_abs_dB=float(max(abs(db(vv)[mask]-db(rr)[mask]))) if mask.any() else None))
    pd.DataFrame(board_changes).to_csv(P/'material_changes.csv',index=False)
    # Isolate the consequence of the explicit geometry-L endpoint approximation.
    fig,axs=plt.subplots(2,2,figsize=(9,6),sharex=True)
    for row,(mode,out) in enumerate((('DM','d'),('CM','c'))):
        for col,ch in enumerate(('NEXT','FEXT')):
            a=axs[row,col];ref=base[(base.kind=='AA')&(base['mode']==mode)].sort_values('index');a.plot(ref.f_Hz/1e9,db(z(ref,ch+'_'+out)),label='FEKO',**STYLES['FEKO'])
            for meth in ('DG-MTL','GI-MTL'):
                for variant,dataset in [('geometry L',corrected),('ideal endpoint',ideal)]:
                    d=dataset[(dataset.kind=='AA')&(dataset['mode']==mode)&(dataset.method==meth)].sort_values('index');style=dict(STYLES[meth]);style['alpha']=1 if variant=='geometry L' else .4;style['ls']=style['ls'] if variant=='geometry L' else ':'
                    a.plot(d.f_Hz/1e9,db(z(d,ch+'_'+out)),label=meth+' '+variant,**style)
            a.set_title(f'AA | {mode} to {mode} | {ch}');a.set_ylabel('Transfer (dB)');a.grid(alpha=.25)
            if row==0 and col==0:a.legend(fontsize=7)
            if row==1:a.set_xlabel('Frequency (GHz)')
    fig.tight_layout();finish(fig,'AA_endpoint_control')
    for mode in ('DM','CM'):
        fig,axs=plt.subplots(4,2,figsize=(9,9.5),sharex=True)
        for row,kind in enumerate(KINDS):
            for meth in STYLES:
                d=allrows[(allrows.kind==kind)&(allrows['mode']==mode)&(allrows.method==meth)].sort_values('index');zz=z(d,'Zin')
                axs[row,0].plot(d.f_Hz/1e9,zz.real,label=meth,**STYLES[meth]);axs[row,1].plot(d.f_Hz/1e9,zz.imag,label=meth,**STYLES[meth])
            for col in (0,1):
                axs[row,col].set_title(f'{kind} | {mode} | '+('Re(Zin)' if col==0 else 'Im(Zin)'));axs[row,col].set_ylabel('Impedance (ohm)');axs[row,col].grid(alpha=.25)
                if row==3:axs[row,col].set_xlabel('Frequency (GHz)')
            if row==0:axs[row,0].legend()
        fig.tight_layout();finish(fig,mode+'_input_impedance')
    native_checks=[]
    for result in json.loads((R/'field_results.json').read_text()):
        stem=R/'field'/result['name'];text=stem.with_suffix('.out').read_text(errors='replace')
        contacts=int(re.search(r'Number of connection points:\s*(\d+)',text).group(1));segments=int(re.search(r'Number of metallic segments:\s*(\d+)',text).group(1))
        assert contacts==4 and segments==(420 if result['level']=='M3' else 292)
        ss=np.zeros((8,2),complex)
        for rr in csv.DictReader(Path(str(stem)+'_sp.csv').open()):
            i,j=map(int,re.findall(r'\d+',rr['parameter']));ss[i-1,j-1]=complex(float(rr['real']),float(rr['imag']))
        native_checks.append(dict(name=result['name'],contacts=contacts,segments=segments,power_gram_max_eigenvalue=float(np.linalg.eigvalsh(ss.conj().T@ss)[-1]),S12_S21_absolute_difference=float(abs(ss[0,1]-ss[1,0]))))
    pd.DataFrame(native_checks).to_csv(P/'native_port_checks.csv',index=False)
    checks=json.loads((R/'mtl_checks.json').read_text());complete=json.loads((R/'complete.json').read_text())
    summary=dict(manifest_items=len(manifest),manifest_valid=True,completion=complete,mtl_all_finite=checks['all_finite'],mtl_max_residual=checks['max_boundary_residual'],mtl_expm_max_port_relative=max(r['relative_port_difference'] for r in checks['expm_checks']),grid_spacing_MHz=(2.5e9-1e6)/99/1e6,mesh_max_abs_dB=max(abs(r['delta_magnitude_dB']) for r in mesh),mesh_max_abs_phase_deg=max(abs(r['phase_difference_deg']) for r in mesh),native_connection_checks=len(native_checks),max_partial_S_power_eigenvalue=max(r['power_gram_max_eigenvalue'] for r in native_checks),max_partial_reciprocity_absolute=max(r['S12_S21_absolute_difference'] for r in native_checks))
    (P/'verification.json').write_text(json.dumps(summary,indent=2));print(json.dumps(summary,indent=2))
if __name__=='__main__':main()
