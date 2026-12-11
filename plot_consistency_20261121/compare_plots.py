"""Audit and overlay the two previously delivered plotting datasets."""
from pathlib import Path
import csv
import hashlib
import json
import re
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parent
PROJECT=ROOT.parent

def read(relative):
    with (PROJECT/relative).open() as handle:
        return list(csv.DictReader(handle))

def complex_values(rows,channel):
    return np.array([complex(float(row[channel+'_real']),float(row[channel+'_imag'])) for row in rows])

def main():
    old_field=[row for row in read('feko_small_20261116/responses.csv') if row['kind']=='AC' and row['level']=='M1']
    old_dg=[row for row in read('dg_cascade_20261116/evidence/responses.csv') if row['kind']=='AC' and row['model']=='legacy']
    new_rows=read('compare_100_20261116/comparison_complex.csv')
    datasets={('old','FEKO'):old_field,('old','DG-MTL'):old_dg}
    for method in ('FEKO','DG-MTL'):
        datasets['new',method]=[row for row in new_rows if row['method']==method]
    for key in datasets:
        datasets[key].sort(key=lambda row:float(row['f_Hz']))
    common=[]
    for method in ('FEKO','DG-MTL'):
        old={float(row['f_Hz']):row for row in datasets['old',method]}
        new={float(row['f_Hz']):row for row in datasets['new',method]}
        for frequency in sorted(old.keys()&new.keys()):
            for channel in ('NEXT','FEXT'):
                a=complex_values([old[frequency]],channel)[0]
                b=complex_values([new[frequency]],channel)[0]
                common.append(dict(method=method,f_Hz=frequency,channel=channel,
                    old_dB=float(20*np.log10(abs(a))),new_dB=float(20*np.log10(abs(b))),
                    old_phase_deg=float(np.angle(a,deg=True)),new_phase_deg=float(np.angle(b,deg=True)),
                    absolute_complex_difference=float(abs(a-b))))
    old_root=PROJECT/'feko_small_20261116/evidence/attempt2/field'
    new_root=PROJECT/'compare_100_20261116/evidence/field'
    file_checks={}
    for suffix in ('_loads.csv','_ground.cfm'):
        a=old_root/('AC_M1_1000000'+suffix)
        b=new_root/('AC_M1_i000'+suffix)
        file_checks[suffix]=dict(byte_identical=a.read_bytes()==b.read_bytes(),
            old_sha256=hashlib.sha256(a.read_bytes()).hexdigest(),new_sha256=hashlib.sha256(b.read_bytes()).hexdigest())
    normalize=lambda text:re.sub(r'"[^"]+\.cfm"','"SAME_MESH.cfm"',text)
    file_checks['pre_identical_except_mesh_filename']=normalize((old_root/'AC_M1_1000000.pre').read_text())==normalize((new_root/'AC_M1_i000.pre').read_text())
    file_checks['DG_source_identical']=(PROJECT/'dg_cascade_20261116/run_cascade.py').read_bytes()==(PROJECT/'compare_100_20261116/evidence/dependencies/dg_cascade.py').read_bytes()
    (ROOT/'verification.json').write_text(json.dumps(dict(common_points=common,file_checks=file_checks),indent=2),encoding='utf-8')
    with (ROOT/'common_frequency_comparison.csv').open('w',newline='') as handle:
        writer=csv.DictWriter(handle,fieldnames=list(common[0]));writer.writeheader();writer.writerows(common)
    plt.rcParams.update({'font.family':'Times New Roman','font.size':8,'mathtext.fontset':'stix','lines.linewidth':1.1})
    fig,axes=plt.subplots(2,2,figsize=(7.1,5.1))
    colours={'FEKO':'#222222','DG-MTL':'#0072B2'}
    for column,channel in enumerate(('NEXT','FEXT')):
        for method,colour in colours.items():
            dense=datasets['new',method]
            old=datasets['old',method]
            new_f=np.array([float(row['f_Hz']) for row in dense])/1e6
            old_f=np.array([float(row['f_Hz']) for row in old])/1e6
            dense_z=complex_values(dense,channel);old_z=complex_values(old,channel)
            axes[0,column].semilogx(new_f,20*np.log10(abs(dense_z)),color=colour,ls='-' if method=='FEKO' else '--',label=method+' second plot')
            axes[1,column].semilogx(new_f,np.angle(dense_z,deg=True),color=colour,ls='-' if method=='FEKO' else '--')
            axes[0,column].semilogx(old_f,20*np.log10(abs(old_z)),color=colour,ls='none',marker='o' if method=='FEKO' else 'x',ms=4,mfc='none',label=method+' first plot')
            axes[1,column].semilogx(old_f,np.angle(old_z,deg=True),color=colour,ls='none',marker='o' if method=='FEKO' else 'x',ms=4,mfc='none')
        axes[0,column].set_ylabel(channel+' (dB)')
        axes[1,column].set_ylabel(channel+' phase (deg)')
    axes[0,0].legend(frameon=False,fontsize=6.5)
    for index,axis in enumerate(axes.ravel()):
        axis.set_xlim(.1,250);axis.set_xlabel('Frequency (MHz)')
        axis.grid(True,which='both',lw=.35,alpha=.3)
        axis.spines[['top','right']].set_visible(False)
        axis.text(.5,-.31,'('+chr(97+index)+')',transform=axis.transAxes,ha='center')
    fig.suptitle('Aluminum → CFRP: same material and frequency scale',fontsize=9)
    fig.subplots_adjust(left=.1,right=.98,bottom=.12,top=.92,wspace=.29,hspace=.62)
    fig.savefig(ROOT/'same_axes_overlay.png',dpi=250)
    fig.savefig(ROOT/'same_axes_overlay.pdf')
    print(json.dumps(dict(common_points=common,file_checks=file_checks),indent=2))

if __name__=='__main__':main()
