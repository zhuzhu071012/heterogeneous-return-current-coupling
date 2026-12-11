"""Local postprocessing of the width intervention; no new physical solves."""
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
COLORS={60:'#0072B2',120:'#000000',240:'#D55E00'}
STYLES={'FEKO':dict(color='black',lw=1.5,ls='-'),'DG-MTL':dict(color='#0072B2',lw=1.4,ls='--'),'GI-MTL':dict(color='#D55E00',lw=1.4,ls='-.')}
WINDOWS=[('first',.45,.90),('second',1.10,1.85),('third',1.90,2.50)]
def z(d,k):return d[k+'_real'].to_numpy()+1j*d[k+'_imag'].to_numpy()
def db(a):return 20*np.log10(np.maximum(abs(a),1e-16))
def phase(a):
    x=np.angle(a,deg=True);x[np.flatnonzero(abs(np.diff(x))>180)+1]=np.nan;return x
def finish(fig,name):
    fig.savefig(F/(name+'.png'),bbox_inches='tight');fig.savefig(F/(name+'.pdf'),bbox_inches='tight');plt.close(fig)
def main():
    manifest=json.loads((R/'manifest.json').read_text(encoding='utf8'))
    for name,h in manifest.items():assert (R/name).exists() and hashlib.sha256((R/name).read_bytes()).hexdigest()==h,name
    provenance=json.loads((R/'baseline_provenance.json').read_text())
    for name,r in provenance.items():assert hashlib.sha256((R/name).read_bytes()).hexdigest()==r['sha256'],name
    f=pd.read_csv(R/'feko_width_responses.csv');m=pd.read_csv(R/'mtl_width_responses.csv')
    assert np.isfinite(f.select_dtypes(include=np.number).to_numpy()).all()
    assert np.isfinite(m.select_dtypes(include=np.number).to_numpy()).all()
    base=f[(f.variant=='M2')|f.variant.str.endswith('_base')].copy();fine=f[~f.index.isin(base.index)].copy()
    assert len(base)==600 and len(fine)==10 and len(m)==1200
    allrows=pd.concat([base,m],ignore_index=True);allrows.to_csv(P/'comparison_complex.csv',index=False)
    for mode,out in [('CM','c'),('DM','d')]:
        # Full-wave width intervention alone.
        fig,axs=plt.subplots(2,2,figsize=(10,6.4),sharex=True)
        for col,ch in enumerate(('NEXT','FEXT')):
            for width in (60,120,240):
                d=base[(base.width_mm==width)&(base['mode']==mode)].sort_values('index');v=z(d,ch+'_'+out)
                axs[0,col].plot(d.f_Hz/1e9,db(v),label=f'{width} mm',color=COLORS[width],lw=1.45)
                axs[1,col].plot(d.f_Hz/1e9,phase(v),color=COLORS[width],lw=1.45)
            axs[0,col].set_title(f'{mode} to {mode} | {ch}');axs[0,col].set_ylabel('Transfer (dB)');axs[1,col].set_ylabel('Phase (deg)');axs[1,col].set_xlabel('Frequency (GHz)')
            for row in (0,1):axs[row,col].grid(alpha=.25);axs[row,col].set_xlim(0,2.5)
        axs[0,0].legend(title='Al plate width');fig.tight_layout();finish(fig,'FEKO_'+mode+'_width')
        # Three methods at each physical width.
        fig,axs=plt.subplots(3,4,figsize=(14,8),sharex=True)
        for row,width in enumerate((60,120,240)):
            for col,(ch,ph) in enumerate((('NEXT',False),('FEXT',False),('NEXT',True),('FEXT',True))):
                ax=axs[row,col]
                for meth in STYLES:
                    d=allrows[(allrows.width_mm==width)&(allrows['mode']==mode)&(allrows.method==meth)].sort_values('index');v=z(d,ch+'_'+out)
                    ax.plot(d.f_Hz/1e9,phase(v) if ph else db(v),label=meth,**STYLES[meth])
                ax.set_title(f'{width} mm | {ch}'+(' phase' if ph else ' magnitude'));ax.set_ylabel('Phase (deg)' if ph else 'Transfer (dB)');ax.grid(alpha=.25);ax.set_xlim(0,2.5)
                if row==2:ax.set_xlabel('Frequency (GHz)')
        h,l=axs[0,0].get_legend_handles_labels();fig.legend(h,l,ncol=3,loc='upper center',frameon=False);fig.subplots_adjust(top=.92,bottom=.08,left=.06,right=.99,hspace=.42,wspace=.32);finish(fig,'three_methods_'+mode+'_width')
    # Fixed first-feature window was specified before response export.
    fig,axs=plt.subplots(1,2,figsize=(10,3.5))
    for col,ch in enumerate(('NEXT','FEXT')):
        for width in (60,120,240):
            d=base[(base.width_mm==width)&(base['mode']=='CM')&(base.f_Hz>=.45e9)&(base.f_Hz<=.90e9)].sort_values('index')
            axs[col].plot(d.f_Hz/1e6,db(z(d,ch+'_c')),color=COLORS[width],marker='o',ms=3,label=f'{width} mm')
        axs[col].set_title('CM to CM | '+ch);axs[col].set_xlabel('Frequency (MHz)');axs[col].set_ylabel('Transfer (dB)');axs[col].grid(alpha=.25)
    axs[0].legend();fig.tight_layout();finish(fig,'FEKO_CM_first_feature')
    # Same input-gap voltage definition at all widths.
    fig,axs=plt.subplots(2,2,figsize=(10,6.4),sharex=True)
    for width in (60,120,240):
        d=base[(base.width_mm==width)&(base['mode']=='CM')].sort_values('index');zz=z(d,'Zin');vc=z(d,'drive_c')
        for ax,value in zip(axs.ravel(),(zz.real,zz.imag,abs(vc),phase(vc))):ax.plot(d.f_Hz/1e9,value,color=COLORS[width],label=f'{width} mm')
    for ax,title in zip(axs.ravel(),('Re(Zin) [ohm]','Im(Zin) [ohm]','Input gap Vc magnitude [V]','Input gap Vc phase [deg]')):ax.set_title(title);ax.grid(alpha=.25)
    axs[0,0].legend()
    for ax in axs[1]:ax.set_xlabel('Frequency (GHz)')
    fig.tight_layout();finish(fig,'FEKO_CM_input_width')
    # Equal real 50-ohm port references: a=e/(2 sqrt(R)), b=(2v-e)/(2 sqrt(R)).
    # This separates power returning through all eight ports from geometry loss+radiation;
    # it does not separate ohmic dissipation from radiation.
    power=[]
    for (mode,width,meth),d0 in allrows.groupby(['mode','width_mm','method']):
        d=d0.sort_values('index');src=np.r_[[-.5,.5] if mode=='DM' else [.5,.5],np.zeros(6)]
        vv=np.column_stack([z(d,f'port{k}') for k in range(1,9)])
        deficit=1-np.sum(abs(2*vv-src)**2,axis=1)/np.sum(abs(src)**2)
        for i,q in enumerate(deficit):power.append(dict(mode=mode,width_mm=width,method=meth,index=int(d['index'].iloc[i]),f_Hz=float(d.f_Hz.iloc[i]),geometry_loss_plus_radiation_fraction=float(q),available_source_power_W=.00125,geometry_loss_plus_radiation_W=float(q*.00125)))
    pp=pd.DataFrame(power);pp.to_csv(P/'port_power_balance.csv',index=False)
    fig,axs=plt.subplots(3,1,figsize=(8,7),sharex=True)
    for row,width in enumerate((60,120,240)):
        for meth in STYLES:
            d=pp[(pp['mode']=='CM')&(pp.width_mm==width)&(pp.method==meth)].sort_values('index');axs[row].plot(d.f_Hz/1e9,100*d.geometry_loss_plus_radiation_fraction,label=meth,**STYLES[meth])
        axs[row].set_title(f'{width} mm | CM excitation');axs[row].set_ylabel('Geometry power (%)');axs[row].grid(alpha=.25)
    axs[0].legend();axs[-1].set_xlabel('Frequency (GHz)');fig.tight_layout();finish(fig,'CM_port_power_balance')
    features=[];extrema=[];errors=[];changes=[]
    for meth in STYLES:
        for width in (60,120,240):
            d=allrows[(allrows.method==meth)&(allrows.width_mm==width)&(allrows['mode']=='CM')].sort_values('index').reset_index(drop=True)
            for ch in ('NEXT','FEXT'):
                mag=db(z(d,ch+'_c'))
                for label,lo,hi in WINDOWS:
                    inds=np.flatnonzero((d.f_Hz>=lo*1e9)&(d.f_Hz<=hi*1e9))
                    for typ,sgn in [('peak',1),('valley',-1)]:
                        k=int(inds[np.argmax(sgn*mag[inds])]);local=0<k<99 and sgn*mag[k]>sgn*mag[k-1] and sgn*mag[k]>sgn*mag[k+1]
                        features.append(dict(method=meth,width_mm=width,channel=ch,window=label,type=typ,index=k,f_MHz=float(d.f_Hz.iloc[k]/1e6),magnitude_dB=float(mag[k]),is_local_extremum=bool(local),is_window_boundary=bool(k in (inds[0],inds[-1]))))
                for typ,sgn in [('peak',1),('valley',-1)]:
                    kk,props=find_peaks(sgn*mag,prominence=3)
                    for k,prom in zip(kk,props['prominences']):extrema.append(dict(method=meth,width_mm=width,channel=ch,type=typ,index=int(k),f_MHz=float(d.f_Hz.iloc[k]/1e6),magnitude_dB=float(mag[k]),prominence_dB=float(prom)))
    feat=pd.DataFrame(features);feat.to_csv(P/'window_features.csv',index=False);pd.DataFrame(extrema).to_csv(P/'local_extrema.csv',index=False)
    shifts=[]
    for _,r in feat[(feat.method=='FEKO')&(feat.width_mm!=120)].iterrows():
        old=feat[(feat.method=='FEKO')&(feat.width_mm==120)&(feat.channel==r.channel)&(feat.window==r.window)&(feat.type==r.type)].iloc[0]
        delta=float(r.f_MHz-old.f_MHz)
        shifts.append(dict(width_mm=r.width_mm,channel=r.channel,window=r.window,type=r.type,baseline_f_MHz=old.f_MHz,new_f_MHz=r.f_MHz,delta_MHz=delta,delta_magnitude_dB=float(r.magnitude_dB-old.magnitude_dB),both_local=bool(r.is_local_extremum and old.is_local_extremum),both_interior=bool(not r.is_window_boundary and not old.is_window_boundary),at_least_two_steps=abs(delta)>=(2*(2.5e9-1e6)/99/1e6-1e-6)))
    pd.DataFrame(shifts).to_csv(P/'feature_shifts.csv',index=False)
    for mode,out in [('CM','c'),('DM','d')]:
        ref=base[(base.width_mm==120)&(base['mode']==mode)].sort_values('index');vin=z(ref,'drive_'+out)
        for width in (60,240):
            d=base[(base.width_mm==width)&(base['mode']==mode)].sort_values('index');vi=z(d,'drive_'+out)
            for ch in ('NEXT','FEXT'):
                a=z(d,ch+'_'+out);b=z(ref,ch+'_'+out);dd=db(a)-db(b)
                changes.append(dict(mode=mode,width_mm=width,reference_width_mm=120,channel=ch,relative_complex_L2=float(np.linalg.norm(a-b)/np.linalg.norm(b)),median_abs_dB=float(np.median(abs(dd))),max_abs_dB=float(max(abs(dd))),max_at_MHz=float(d.f_Hz.iloc[np.argmax(abs(dd))]/1e6),median_abs_phase_deg=float(np.median(abs(np.angle(a*np.conj(b),deg=True)))),max_absolute_complex=float(max(abs(a-b))),source_normalized_output_relative_L2=float(np.linalg.norm(a*vi-b*vin)/np.linalg.norm(b*vin)),input_voltage_relative_L2=float(np.linalg.norm(vi-vin)/np.linalg.norm(vin))))
        for width in (60,120,240):
            rr=base[(base.width_mm==width)&(base['mode']==mode)].sort_values('index')
            for meth in ('DG-MTL','GI-MTL'):
                d=m[(m.width_mm==width)&(m['mode']==mode)&(m.method==meth)].sort_values('index')
                for ch in ('NEXT','FEXT'):
                    a=z(d,ch+'_'+out);b=z(rr,ch+'_'+out);err=db(a)-db(b)
                    errors.append(dict(mode=mode,width_mm=width,method=meth,channel=ch,relative_complex_L2=float(np.linalg.norm(a-b)/np.linalg.norm(b)),median_abs_dB=float(np.median(abs(err))),max_abs_dB=float(max(abs(err))),median_abs_phase_deg=float(np.median(abs(np.angle(a*np.conj(b),deg=True))))))
    pd.DataFrame(changes).to_csv(P/'width_changes.csv',index=False);pd.DataFrame(errors).to_csv(P/'method_errors.csv',index=False)
    mesh=[]
    for _,r in fine.iterrows():
        old=base[(base.width_mm==r.width_mm)&(base['mode']==r['mode'])&(base['index']==r['index'])].iloc[0]
        for ch in ('NEXT_c','FEXT_c','NEXT_d','FEXT_d'):
            a=complex(r[ch+'_real'],r[ch+'_imag']);b=complex(old[ch+'_real'],old[ch+'_imag'])
            mesh.append(dict(width_mm=r.width_mm,mode=r['mode'],index=r['index'],f_Hz=r.f_Hz,channel=ch,delta_dB=float(db(a)-db(b)),delta_phase_deg=float(np.angle(a*np.conj(b),deg=True)),absolute_complex_difference=float(abs(a-b))))
    pd.DataFrame(mesh).to_csv(P/'mesh_changes.csv',index=False)
    native=[]
    for r in json.loads((R/'field_results.json').read_text()):
        stem=R/'field'/r['name'];text=stem.with_suffix('.out').read_text(errors='replace')
        con=int(re.search(r'Number of connection points:\s*(\d+)',text).group(1));seg=int(re.search(r'Number of metallic segments:\s*(\d+)',text).group(1));assert con==4 and seg==292
        ss=np.zeros((8,2),complex)
        for row in csv.DictReader(Path(str(stem)+'_sp.csv').open()):
            i,j=map(int,re.findall(r'\d+',row['parameter']));ss[i-1,j-1]=complex(float(row['real']),float(row['imag']))
        native.append(dict(name=r['name'],contacts=con,segments=seg,max_power_eigenvalue=float(np.linalg.eigvalsh(ss.conj().T@ss)[-1]),S12_S21_absolute=float(abs(ss[0,1]-ss[1,0]))))
    pd.DataFrame(native).to_csv(P/'native_checks.csv',index=False)
    mc=pd.DataFrame(mesh);cm=mc[(mc['mode']=='CM')&mc.channel.isin(('NEXT_c','FEXT_c'))]
    summary=dict(manifest_items=len(manifest),baseline_provenance_items=len(provenance),all_hashes_valid=True,all_numeric_results_finite=True,mtl_max_boundary_residual=float(m.boundary_residual.max()),new_field=json.loads((R/'feko_complete.json').read_text()),geometry=json.loads((R/'geometry_audit.json').read_text()),mtl_checks=json.loads((R/'mtl_checks.json').read_text()),CM_mesh_max_abs_dB=float(cm.delta_dB.abs().max()),CM_mesh_max_abs_phase_deg=float(cm.delta_phase_deg.abs().max()),all_channels_mesh_max_abs_dB=float(mc.delta_dB.abs().max()),max_partial_S_power_eigenvalue=max(r['max_power_eigenvalue'] for r in native),max_partial_reciprocity_absolute=max(r['S12_S21_absolute'] for r in native),frequency_step_MHz=(2.5e9-1e6)/99/1e6)
    (P/'verification.json').write_text(json.dumps(summary,indent=2),encoding='utf8');print(json.dumps(summary,indent=2))
if __name__=='__main__':main()
