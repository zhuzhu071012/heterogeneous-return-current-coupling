"""Local verification and plotting of the three direct 100-point responses."""
from pathlib import Path
import csv,json,hashlib,zipfile
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parent

def read(path):
    return list(csv.DictReader(path.open()))

def value(row,channel):
    return complex(float(row[channel+'_real']),float(row[channel+'_imag']))

def csv_write(path,rows):
    with path.open('w',newline='',encoding='utf-8') as handle:
        writer=csv.DictWriter(handle,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)

def main():
    archive=ROOT/'evidence.zip'
    expected=json.loads((ROOT/'archive_hash.json').read_text())
    assert hashlib.sha256(archive.read_bytes()).hexdigest()==expected['sha256']
    evidence=ROOT/'evidence'
    with zipfile.ZipFile(archive) as bundle:bundle.extractall(evidence)
    manifest=json.loads((evidence/'manifest.json').read_text())
    for name,digest in manifest.items():
        assert hashlib.sha256((evidence/name).read_bytes()).hexdigest()==digest,name
    mtl=read(evidence/'mtl_responses.csv')
    field=read(evidence/'feko_responses.csv')
    records={name:sorted([row for row in mtl if row['method']==name],key=lambda row:int(row['index']))
             for name in ('DG-MTL','GI-MTL')}
    records['FEKO']=sorted([row for row in field if row['level']=='M1'],key=lambda row:int(row['index']))
    frequencies=np.linspace(1e6,250e6,100)
    for rows in records.values():
        assert len(rows)==100
        assert np.allclose([float(row['f_Hz']) for row in rows],frequencies,rtol=1e-13,atol=1e-7)
    raw=[]
    for name,rows in records.items():
        for row in rows:
            raw.append({key:row[key] for key in ['method','index','f_Hz','NEXT_real','NEXT_imag','FEXT_real','FEXT_imag','drive_V_real','drive_V_imag']})
    csv_write(ROOT/'comparison_complex.csv',raw)
    errors=[];summary=[]
    for name in ('DG-MTL','GI-MTL'):
        for channel in ('NEXT','FEXT'):
            predicted=np.array([value(row,channel) for row in records[name]])
            reference=np.array([value(row,channel) for row in records['FEKO']])
            magnitude=20*np.log10(abs(predicted/reference))
            phase=np.angle(predicted/reference,deg=True)
            relative=abs(predicted-reference)/abs(reference)
            for index,frequency in enumerate(frequencies):
                errors.append(dict(method=name,channel=channel,index=index,f_Hz=frequency,
                    magnitude_error_dB=magnitude[index],phase_error_deg=phase[index],
                    complex_absolute_error=abs(predicted[index]-reference[index]),complex_relative_error=relative[index]))
            summary.append(dict(method=name,channel=channel,points=100,
                mean_absolute_magnitude_error_dB=float(np.mean(abs(magnitude))),
                max_absolute_magnitude_error_dB=float(np.max(abs(magnitude))),
                mean_absolute_phase_error_deg=float(np.mean(abs(phase))),
                max_absolute_phase_error_deg=float(np.max(abs(phase))),
                normalized_complex_L2_error=float(np.linalg.norm(predicted-reference)/np.linalg.norm(reference)),
                pass_1dB_10deg_count=int(np.sum((abs(magnitude)<=1)&(abs(phase)<=10)))))
    csv_write(ROOT/'errors.csv',errors)
    controls=[]
    for row in field:
        if row['level']!='M0':continue
        fine=records['FEKO'][int(row['index'])]
        for channel in ('NEXT','FEXT'):
            coarse_value,fine_value=value(row,channel),value(fine,channel)
            difference=abs(coarse_value-fine_value)
            magnitude=float(20*np.log10(abs(coarse_value/fine_value)))
            phase=float(np.angle(coarse_value/fine_value,deg=True))
            controls.append(dict(index=int(row['index']),f_Hz=float(row['f_Hz']),channel=channel,
                magnitude_change_dB=magnitude,phase_change_deg=phase,complex_change=difference,
                relative_change=difference/abs(fine_value),
                pass_local_gate=bool(abs(magnitude)<=.2 and difference<=max(2e-7,.02*abs(fine_value)))))
    csv_write(ROOT/'mesh_controls.csv',controls)
    numerical=json.loads((evidence/'mtl_checks.json').read_text())
    uniform=json.loads((evidence/'gi_uniform_checks.json').read_text())
    diagnostics=dict(hash_verified_files=len(manifest),feko_completed=len(field),
        feko_warning_count=sum(len(row['warnings']) for row in json.loads((evidence/'field_results.json').read_text())),
        mesh_checks=len(controls),mesh_passes=sum(row['pass_local_gate'] for row in controls),
        max_mesh_magnitude_change_dB=max(abs(row['magnitude_change_dB']) for row in controls),
        max_mesh_phase_change_deg=max(abs(row['phase_change_deg']) for row in controls),
        max_mtl_V_crosscheck=max(row['V_relative'] for row in numerical),
        max_mtl_I_crosscheck=max(row['I_relative'] for row in numerical),
        max_gi_uniform_V_crosscheck=max(row['V_relative'] for row in uniform))
    (ROOT/'summary.json').write_text(json.dumps(dict(errors=summary,diagnostics=diagnostics),indent=2))
    figures=ROOT/'figures';figures.mkdir(exist_ok=True)
    plt.rcParams.update({'font.family':'Times New Roman','font.size':8,'mathtext.fontset':'stix',
                         'axes.linewidth':.6,'lines.linewidth':1.2})
    fig,axes=plt.subplots(2,2,figsize=(7.1,5.1))
    styles={'FEKO':('#222222','-'),'DG-MTL':('#0072B2','--'),'GI-MTL':('#D55E00','-.')}
    for column,channel in enumerate(('NEXT','FEXT')):
        for name,(colour,style) in styles.items():
            response=np.array([value(row,channel) for row in records[name]])
            label='GI-MTL (cascaded)' if name=='GI-MTL' else name
            axes[0,column].plot(frequencies/1e6,20*np.log10(abs(response)),color=colour,ls=style,label=label)
            axes[1,column].plot(frequencies/1e6,np.unwrap(np.angle(response))*180/np.pi,color=colour,ls=style)
        axes[0,column].set_ylabel(channel+' (dB)')
        axes[1,column].set_ylabel(channel+' phase (deg)')
    axes[0,0].legend(frameon=False,fontsize=7)
    for index,axis in enumerate(axes.ravel()):
        axis.set_xlabel('Frequency (MHz)');axis.set_xlim(1,250)
        axis.grid(True,lw=.35,alpha=.3);axis.spines[['top','right']].set_visible(False)
        axis.text(.5,-.31,'('+chr(97+index)+')',transform=axis.transAxes,ha='center')
    fig.subplots_adjust(left=.1,right=.98,bottom=.12,top=.98,wspace=.29,hspace=.62)
    fig.savefig(figures/'FEKO_DG_GI_1_250MHz_100points.png',dpi=300)
    fig.savefig(figures/'FEKO_DG_GI_1_250MHz_100points.pdf')
    plt.close(fig)
    fig,axes=plt.subplots(2,2,figsize=(7.1,5.1))
    for column,channel in enumerate(('NEXT','FEXT')):
        for name in ('DG-MTL','GI-MTL'):
            rows=[row for row in errors if row['method']==name and row['channel']==channel]
            colour,style=styles[name]
            axes[0,column].plot(frequencies/1e6,[row['magnitude_error_dB'] for row in rows],color=colour,ls=style,label=name)
            axes[1,column].plot(frequencies/1e6,[row['phase_error_deg'] for row in rows],color=colour,ls=style)
        axes[0,column].set_ylabel(channel+' magnitude error (dB)')
        axes[1,column].set_ylabel(channel+' phase error (deg)')
    axes[0,0].legend(frameon=False,fontsize=7)
    for index,axis in enumerate(axes.ravel()):
        axis.set_xlabel('Frequency (MHz)');axis.set_xlim(1,250);axis.axhline(0,color='.5',lw=.5)
        axis.grid(True,lw=.35,alpha=.3);axis.spines[['top','right']].set_visible(False)
        axis.text(.5,-.31,'('+chr(97+index)+')',transform=axis.transAxes,ha='center')
    fig.subplots_adjust(left=.1,right=.98,bottom=.12,top=.98,wspace=.29,hspace=.62)
    fig.savefig(figures/'errors_relative_to_FEKO.png',dpi=300)
    fig.savefig(figures/'errors_relative_to_FEKO.pdf')
    print(json.dumps(dict(errors=summary,diagnostics=diagnostics),indent=2))

if __name__=='__main__':main()
