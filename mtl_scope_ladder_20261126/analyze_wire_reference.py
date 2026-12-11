"""Saved-response arithmetic and plots only. No EM computations."""
from pathlib import Path
import csv, json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

P = Path(__file__).resolve().parent
def rows(name):
    return list(csv.DictReader((P/name).open()))
def z(r, ch):
    return complex(float(r[ch+'_real']), float(r[ch+'_imag']))
def errors(x, y):
    return dict(error_dB=float(20*np.log10(abs(x/y))),
                error_deg=float(np.angle(x/y, deg=True)),
                relative_complex=float(abs(x-y)/abs(y)))
def save_csv(name, data):
    with (P/name).open('w', newline='') as h:
        w=csv.DictWriter(h, fieldnames=list(data[0]));w.writeheader();w.writerows(data)

def main():
    new=rows('s0_wire_ref/responses.csv');old=rows('frozen_feko.csv')
    mtl=rows('s0/responses.csv');allref=[]
    for kind in ('free','tds'):
        for f in (1e6,31.08e6):
            rr=[r for r in old if r['kind']==kind and float(r['f_Hz'])==f]
            r=sorted(rr,key=lambda s:(s['level']!='M1',s['name']))[0]
            allref.append(dict(r,segments=320))
    allref+=new
    mesh=[];comp=[]
    for kind in ('free','tds'):
        for f in (1e6,31.08e6):
            group={int(r['segments']):r for r in allref if r['kind']==kind and float(r['f_Hz'])==f}
            for ch in ('NEXT','FEXT','Zin_ohm'):
                for lo,hi in ((320,640),(640,900)):
                    mesh.append(dict(kind=kind,f_Hz=f,channel=ch,coarse_segments=lo,fine_segments=hi,
                                     **errors(z(group[hi],ch),z(group[lo],ch))))
            names=('free',) if kind=='free' else ('gi','dg20','dg50','dg150')
            for name in names:
                a=next(r for r in mtl if r['name']==name and float(r['f_Hz'])==f)
                for ch,ach in (('NEXT','NEXT'),('FEXT','FEXT'),('Zin_ohm','Zin_DM')):
                    for n,b in group.items():
                        comp.append(dict(model=name,kind=kind,f_Hz=f,channel=ch,reference_segments=n,
                                         **errors(z(a,ach),z(b,ch))))
    save_csv('s0_mesh_comparison.csv',mesh);save_csv('s0_refined_comparison.csv',comp)
    material=[]
    for f in (1e6,31.08e6):
        for ch in ('NEXT','FEXT','Zin_ohm'):
            free=next(r for r in comp if r['model']=='free' and r['f_Hz']==f and r['channel']==ch and r['reference_segments']==900)
            for name in ('gi','dg20','dg50','dg150'):
                a=next(r for r in comp if r['model']==name and r['f_Hz']==f and r['channel']==ch and r['reference_segments']==900)
                material.append(dict(model=name,f_Hz=f,channel=ch,
                    material_increment_error_dB=a['error_dB']-free['error_dB'],
                    material_increment_error_deg=float(np.angle(np.exp(1j*np.deg2rad(a['error_deg']-free['error_deg'])),deg=True))))
    save_csv('s0_material_increment_diagnostic.csv',material)
    section=json.loads((P/'s0_section_check.json').read_text())
    diag=[]
    for a in section:
        if a['kind']!='free' or a['n_per_circle']!=64 or a['source_ratio']!=.5:continue
        for b in allref:
            if b['kind']=='free' and float(b['f_Hz'])==a['f_Hz']:
                x=complex(a['section_NEXT_real'],a['section_NEXT_imag'])
                diag.append(dict(f_Hz=a['f_Hz'],segments=int(b['segments']),
                                 **errors(x,z(b,'NEXT'))))
    save_csv('s0_section_vs_reference.csv',diag)
    plt.rcParams.update({'font.family':'Times New Roman','mathtext.fontset':'stix','font.size':10})
    fig,axes=plt.subplots(2,2,figsize=(10,6.5),constrained_layout=True)
    for ax,kind in zip(axes.T,('free','tds')):
        a0,a1=ax
        for name,color in ([('free','#0072B2')] if kind=='free' else [('gi','#D55E00'),('dg50','#0072B2'),('dg150','#009E73')]):
            rr=[r for r in mtl if r['name']==name and float(r['f_Hz'])<=40e6]
            rr=sorted(rr,key=lambda r:float(r['f_Hz']))
            f=np.array([float(r['f_Hz']) for r in rr])/1e6;v=np.array([z(r,'NEXT') for r in rr])
            a0.semilogx(f,20*np.log10(abs(v)),color=color,label=name.upper()+' MTL')
        rr=sorted([r for r in old if r['kind']==kind and float(r['f_Hz'])<=40e6],key=lambda r:float(r['f_Hz']))
        # Old broad sweep is M0; distinct M1 pilot records stay separate in CSV.
        rr=[r for r in rr if r['name'].startswith('curve_')]
        a0.semilogx([float(r['f_Hz'])/1e6 for r in rr],[20*np.log10(abs(z(r,'NEXT'))) for r in rr],color='0.4',ls=':',label='FEKO, old 320')
        for n,marker in ((640,'o'),(900,'x')):
            rr=sorted([r for r in new if r['kind']==kind and int(r['segments'])==n],key=lambda r:float(r['f_Hz']))
            a0.semilogx([float(r['f_Hz'])/1e6 for r in rr],[20*np.log10(abs(z(r,'NEXT'))) for r in rr],ls='none',marker=marker,color='black',label=f'FEKO, {n}')
        a0.set(title='Free space' if kind=='free' else 'CFRP: GI / DG approximations',ylabel='DM NEXT (dB)')
        rr=[r for r in mesh if r['kind']==kind and r['channel']=='NEXT']
        for lo in (320,640):
            ss=[r for r in rr if r['coarse_segments']==lo];ss.sort(key=lambda r:r['f_Hz'])
            a1.semilogx([r['f_Hz']/1e6 for r in ss],[r['error_dB'] for r in ss],marker='o',label=f'{lo} to '+('640' if lo==320 else '900'))
        a1.set(ylabel='FEKO refinement change (dB)',title='Only two diagnostic frequencies')
        for aa in ax:aa.set_xlabel('Frequency (MHz)');aa.grid(True,which='both',alpha=.25);aa.legend(fontsize=8)
    fig.savefig(P/'s0_baseline_and_mesh.png',dpi=200);plt.close(fig)
    summary=dict(mesh=mesh,refined_NEXT=[r for r in comp if r['channel']=='NEXT' and r['reference_segments']==900],section_free_diagnostic=diag,
                 material_increment_diagnostic=material,
                 no_stage_1_to_4_run=True,not_a_full_band_convergence_certificate=True)
    (P/'s0_wire_summary.json').write_text(json.dumps(summary,indent=2))
    for k in ('refined_NEXT','section_free_diagnostic'):print(k,json.dumps(summary[k]))
    print('MESH_NEXT',json.dumps([r for r in mesh if r['channel']=='NEXT']))
if __name__=='__main__':main()
