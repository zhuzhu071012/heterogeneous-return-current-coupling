"""Local post-processing of completed FEKO field results."""
from pathlib import Path
import csv
import json
import math
import re
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
EVIDENCE = ROOT / 'evidence' / 'attempt2'
OUTPUT = ROOT / 'figures'

def read_response(path):
    loads = sorted(csv.DictReader(path.open()), key=lambda row: int(re.search(r'(\d+)$', row['label']).group(1)))
    assert len(loads) == 4
    voltage = [complex(float(row['voltage_real_V']), float(row['voltage_imag_V'])) for row in loads]
    current = [complex(float(row['current_real_A']), float(row['current_imag_A'])) for row in loads]
    assert all(abs(v-100*i) < 1e-12 for v, i in zip(voltage, current))
    match = re.fullmatch(r'(AA|CC|AC|CA)_(M\d)_(\d+)_loads', path.stem)
    assert match
    kind, level, frequency = match.groups()
    drive = 1-voltage[0]
    result = dict(kind=kind, level=level, f_Hz=float(frequency), drive_V=drive,
                  NEXT=-voltage[2]/drive, FEXT=-voltage[3]/drive, Zin_ohm=drive/current[0])
    return result

def db(value):
    return 20*np.log10(abs(value))

def phase_difference(a, b):
    return float(np.angle(a/b, deg=True))

def csv_write(path, rows):
    with path.open('w', newline='', encoding='utf-8') as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

def main():
    OUTPUT.mkdir(exist_ok=True)
    paths = sorted((EVIDENCE/'field').glob('*_loads.csv'))
    records = [read_response(path) for path in paths if re.fullmatch(r'(AA|CC|AC|CA)_M\d_\d+_loads', path.stem)]
    lookup = {(row['kind'], row['level'], row['f_Hz']): row for row in records}
    assert len(records) == 48, len(records)
    frequencies = sorted({row['f_Hz'] for row in records})
    serial = []
    for record in records:
        row = {key: record[key] for key in ('kind','level','f_Hz')}
        for name in ('NEXT','FEXT','Zin_ohm','drive_V'):
            value = record[name]
            row[name+'_real'] = value.real
            row[name+'_imag'] = value.imag
            row[name+'_dB'] = float(db(value))
            row[name+'_phase_deg'] = float(np.angle(value,deg=True))
        serial.append(row)
    csv_write(ROOT/'responses.csv', serial)
    convergence, differences = [], []
    for frequency in frequencies:
        for kind in ('AA','CC','AC','CA'):
            coarse = lookup[kind,'M0',frequency]
            fine = lookup[kind,'M1',frequency]
            for name in ('NEXT','FEXT'):
                a, b = coarse[name], fine[name]
                delta = abs(a-b)
                convergence.append(dict(kind=kind,f_Hz=frequency,channel=name,
                    coarse_dB=float(db(a)),fine_dB=float(db(b)),
                    magnitude_change_dB=float(db(b)-db(a)),phase_change_deg=phase_difference(b,a),
                    complex_change=delta,relative_change=delta/abs(b),
                    gate=bool(abs(db(b)-db(a))<=.2 and delta<=max(2e-7,.02*abs(b)))))
        for kind, reference in (('AC','AA'),('AC','CC'),('CA','AA'),('CA','AC'),('CC','AA')):
            target = lookup[kind,'M1',frequency]
            baseline = lookup[reference,'M1',frequency]
            for name in ('NEXT','FEXT'):
                a, b = target[name], baseline[name]
                grid_target=abs(a-lookup[kind,'M0',frequency][name])
                grid_baseline=abs(b-lookup[reference,'M0',frequency][name])
                differences.append(dict(kind=kind,reference=reference,f_Hz=frequency,channel=name,
                    target_dB=float(db(a)),reference_dB=float(db(b)),
                    magnitude_difference_dB=float(db(a)-db(b)),phase_difference_deg=phase_difference(a,b),
                    complex_difference=abs(a-b),relative_difference=abs(a-b)/abs(b),
                    grid_change_bound=grid_target+grid_baseline,
                    grid_change_to_material_difference=(grid_target+grid_baseline)/max(abs(a-b),1e-300)))
    csv_write(ROOT/'convergence.csv',convergence)
    csv_write(ROOT/'material_differences.csv',differences)
    plt.rcParams.update({'font.family':'Times New Roman','font.size':8,'mathtext.fontset':'stix',
                         'axes.linewidth':.6,'lines.linewidth':1.1})
    fig, axes=plt.subplots(2,2,figsize=(7.1,5.2))
    styles={'AA':('#0072B2','o'),'CC':('#D55E00','s'),'AC':('#009E73','^'),'CA':('#CC79A7','D')}
    labels={'AA':'All aluminum','CC':'All CFRP','AC':'Aluminum → CFRP','CA':'CFRP → aluminum'}
    for column,name in enumerate(('NEXT','FEXT')):
        for kind,(colour,marker) in styles.items():
            fine=np.array([lookup[kind,'M1',f][name] for f in frequencies])
            coarse=np.array([lookup[kind,'M0',f][name] for f in frequencies])
            x=np.array(frequencies)/1e6
            axes[0,column].semilogx(x,db(fine),color=colour,marker=marker,ms=3,label=labels[kind])
            axes[0,column].semilogx(x,db(coarse),color=colour,ls=':',alpha=.55,lw=.7)
            axes[1,column].semilogx(x,np.unwrap(np.angle(fine))*180/np.pi,color=colour,marker=marker,ms=3)
        axes[0,column].set_ylabel(name+' (dB)')
        axes[1,column].set_ylabel(name+' phase (deg)')
        for axis in axes[:,column]:
            axis.set_xlabel('Frequency (MHz)')
            axis.grid(True,which='both',lw=.35,alpha=.3)
            axis.spines[['top','right']].set_visible(False)
    axes[0,0].legend(frameon=False,fontsize=7)
    for index,axis in enumerate(axes.ravel()):
        axis.text(.5,-.31,'('+chr(97+index)+')',ha='center',transform=axis.transAxes)
    fig.subplots_adjust(left=.1,right=.98,bottom=.12,top=.98,wspace=.29,hspace=.62)
    fig.savefig(OUTPUT/'crosstalk_comparison.png',dpi=220)
    fig.savefig(OUTPUT/'crosstalk_comparison.pdf')
    plt.close(fig)
    selected=[row for row in differences if row['kind']=='AC' and row['reference']=='AA']
    summary=dict(completed_cases=len(records),grid_passes=sum(row['gate'] for row in convergence),
                 grid_checks=len(convergence),maximum_grid_magnitude_change_dB=max(abs(row['magnitude_change_dB']) for row in convergence),
                 maximum_grid_phase_change_deg=max(abs(row['phase_change_deg']) for row in convergence),AC_minus_AA=selected)
    (ROOT/'summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
    print(json.dumps(summary,indent=2))

if __name__=='__main__':
    main()
