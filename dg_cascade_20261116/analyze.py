"""Post-process frozen DG predictions against existing FEKO complex data."""
from pathlib import Path
import csv
import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parent

def complex_value(row, channel):
    return complex(float(row[channel+'_real']),float(row[channel+'_imag']))

def db(value):
    return float(20*np.log10(abs(value)))

def error(a,b):
    magnitude=db(a)-db(b)
    phase=float(np.angle(a/b,deg=True))
    return dict(predicted_dB=db(a),reference_dB=db(b),magnitude_error_dB=magnitude,
                phase_error_deg=phase,complex_absolute_error=abs(a-b),
                complex_relative_error=abs(a-b)/abs(b),
                pass_1dB_10deg=bool(abs(magnitude)<=1 and abs(phase)<=10))

def write_csv(path, rows):
    with path.open('w',newline='',encoding='utf-8') as handle:
        writer=csv.DictWriter(handle,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)

def main():
    data=list(csv.DictReader((ROOT/'evidence/responses.csv').open()))
    reference=list(csv.DictReader((ROOT.parent/'feko_small_20261116/responses.csv').open()))
    ref={(row['kind'],float(row['f_Hz'])):row for row in reference if row['level']=='M1'}
    pred={(row['model'],row['kind'],float(row['f_Hz'])):row for row in data}
    frequencies=sorted({float(row['f_Hz']) for row in data})
    errors=[]
    increments=[]
    for row in data:
        model,kind,frequency=row['model'],row['kind'],float(row['f_Hz'])
        for channel in ('NEXT','FEXT'):
            a=complex_value(row,channel)
            b=complex_value(ref[kind,frequency],channel)
            errors.append(dict(model=model,kind=kind,f_Hz=frequency,channel=channel,**error(a,b)))
            if kind!='AA':
                abase=complex_value(pred[model,'AA',frequency],channel)
                bbase=complex_value(ref['AA',frequency],channel)
                da,dbase=a-abase,b-bbase
                ratio_error=error(a/abase,b/bbase)
                increments.append(dict(model=model,kind=kind,f_Hz=frequency,channel=channel,
                    predicted_material_change_dB=db(a/abase),reference_material_change_dB=db(b/bbase),
                    material_change_error_dB=ratio_error['magnitude_error_dB'],
                    material_phase_change_error_deg=ratio_error['phase_error_deg'],
                    complex_increment_error=abs(da-dbase),complex_increment_relative_error=abs(da-dbase)/abs(dbase)))
    write_csv(ROOT/'absolute_errors.csv',errors)
    write_csv(ROOT/'material_increment_errors.csv',increments)
    checks=json.loads((ROOT/'evidence/checks.json').read_text())
    summaries=[]
    for model in ('legacy','overhang'):
        for kind in ('AA','CC','AC','CA'):
            group=[row for row in errors if row['model']==model and row['kind']==kind]
            summaries.append(dict(model=model,kind=kind,pass_count=sum(row['pass_1dB_10deg'] for row in group),count=len(group),
                max_magnitude_error_dB=max(abs(row['magnitude_error_dB']) for row in group),
                max_phase_error_deg=max(abs(row['phase_error_deg']) for row in group),
                max_complex_relative_error=max(row['complex_relative_error'] for row in group)))
    summary=dict(groups=summaries,solver_seconds=checks['seconds'],
        max_numerical_V_relative=max(row['V_relative'] for row in checks['numerical']),
        max_numerical_I_relative=max(row['I_relative'] for row in checks['numerical']),
        max_uniform_split_V_relative=max(row['V_relative_to_unsplit'] for row in checks['uniform']),
        max_uniform_P0_V_relative=max(row['V_relative_to_P0'] for row in checks['uniform']),
        max_dummy_NEXT_relative=max(row['NEXT_relative'] for row in checks['dummy_sensitivity']),
        max_dummy_FEXT_relative=max(row['FEXT_relative'] for row in checks['dummy_sensitivity']))
    (ROOT/'summary.json').write_text(json.dumps(summary,indent=2))
    figures=ROOT/'figures';figures.mkdir(exist_ok=True)
    plt.rcParams.update({'font.family':'Times New Roman','font.size':8,'mathtext.fontset':'stix','lines.linewidth':1.1})
    fig,axes=plt.subplots(2,2,figsize=(7.1,5.2))
    x=np.array(frequencies)/1e6
    for column,channel in enumerate(('NEXT','FEXT')):
        for kind,colour in [('AA','#0072B2'),('CC','#D55E00'),('AC','#009E73')]:
            fe=np.array([complex_value(ref[kind,f],channel) for f in frequencies])
            dg=np.array([complex_value(pred['legacy',kind,f],channel) for f in frequencies])
            axes[0,column].semilogx(x,20*np.log10(abs(fe)),color=colour,marker='o',ms=3,label=kind+' FEKO')
            axes[0,column].semilogx(x,20*np.log10(abs(dg)),color=colour,ls='--',marker='x',ms=3,label=kind+' DG')
            axes[1,column].semilogx(x,np.unwrap(np.angle(fe))*180/np.pi,color=colour,marker='o',ms=3)
            axes[1,column].semilogx(x,np.unwrap(np.angle(dg))*180/np.pi,color=colour,ls='--',marker='x',ms=3)
        axes[0,column].set_ylabel(channel+' (dB)')
        axes[1,column].set_ylabel(channel+' phase (deg)')
    axes[0,0].legend(frameon=False,fontsize=6.5,ncol=2)
    for index,axis in enumerate(axes.ravel()):
        axis.set_xlabel('Frequency (MHz)');axis.grid(True,which='both',lw=.35,alpha=.3)
        axis.spines[['top','right']].set_visible(False)
        axis.text(.5,-.31,'('+chr(97+index)+')',transform=axis.transAxes,ha='center')
    fig.subplots_adjust(left=.1,right=.98,bottom=.12,top=.98,wspace=.29,hspace=.62)
    fig.savefig(figures/'legacy_DG_vs_FEKO.png',dpi=220)
    fig.savefig(figures/'legacy_DG_vs_FEKO.pdf')
    print(json.dumps(summary,indent=2))
    print('AC absolute errors')
    for row in errors:
        if row['kind']=='AC':print(row['model'],row['f_Hz'],row['channel'],row['magnitude_error_dB'],row['phase_error_deg'])
    print('AC increment errors')
    for row in increments:
        if row['kind']=='AC':print(row['model'],row['f_Hz'],row['channel'],row['material_change_error_dB'],row['material_phase_change_error_deg'],row['complex_increment_relative_error'])

if __name__=='__main__':
    main()
