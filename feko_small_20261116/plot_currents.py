"""Read native FEKO OUT triangle-current phasors for qualitative maps."""
from pathlib import Path
import csv
import json
import re
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.tri as mtri
from matplotlib.colors import LogNorm

ROOT=Path(__file__).resolve().parent
plt.rcParams.update({'font.family':'Times New Roman','font.size':8,'mathtext.fontset':'stix'})
fig,axes=plt.subplots(3,1,figsize=(7.1,6.7),sharex=True,sharey=True)
summary=[]
for axis,kind,label in zip(axes,('AA','CC','AC'),('All aluminum','All CFRP','Aluminum / CFRP')):
    path=ROOT/'evidence/currents/field'/f'{kind}_M1_10000000_currents.out'
    text=path.read_text()
    block=text.split('VALUES OF THE CURRENT DENSITY VECTOR ON TRIANGLES in A/m')[1]
    block=block.split('VALUES OF THE SURFACE CHARGE DENSITY')[0]
    rows=[]
    for line in block.splitlines():
        tokens=line.split()
        if len(tokens)!=13 or not tokens[0].isdigit():
            continue
        values=[float(value) for value in tokens]
        jx=values[4]*np.exp(1j*np.deg2rad(values[5]))
        jy=values[6]*np.exp(1j*np.deg2rad(values[7]))
        rows.append([int(values[0]),*values[1:4],jx.real,jx.imag,jy.real,jy.imag])
    assert len(rows)==3200,(kind,len(rows))
    data=np.array(rows)
    with (ROOT/f'surface_currents_{kind}_10MHz.csv').open('w',newline='') as handle:
        writer=csv.writer(handle)
        writer.writerow(['triangle','x_m','y_m','z_m','Jx_real_A_m','Jx_imag_A_m','Jy_real_A_m','Jy_imag_A_m'])
        writer.writerows(rows)
    value=np.sqrt(data[:,4]**2+data[:,5]**2+data[:,6]**2+data[:,7]**2)
    triangulation=mtri.Triangulation(data[:,1]*1000,data[:,2]*1000)
    image=axis.tripcolor(triangulation,value,shading='flat',cmap='viridis',norm=LogNorm(1e-5,.1))
    axis.axvline(120,color='white',ls='--',lw=.8)
    for y in (-11.1,-8.9,8.9,11.1):
        axis.plot([20,220],[y,y],color='white',lw=.4,alpha=.6)
    axis.set_xlim(0,240)
    axis.set_ylim(-60,60)
    axis.set_ylabel('y (mm)')
    axis.text(.015,.87,label,transform=axis.transAxes,color='white',fontsize=9)
    axis.text(.5,-.29,'('+chr(97+len(summary))+')',transform=axis.transAxes,ha='center')
    region=abs(data[:,1]-.12)<.018
    transverse=float(np.sum((data[region,6]**2+data[region,7]**2))/np.sum(value[region]**2))
    summary.append(dict(kind=kind,triangle_count=len(rows),maximum_current_A_m=float(value.max()),
                        transverse_squared_current_fraction_near_seam=transverse,
                        note='qualitative diagnostic on one mesh; squared current weighted equally because triangle areas are equal'))
axes[-1].set_xlabel('x (mm)')
fig.subplots_adjust(left=.08,right=.86,bottom=.14,top=.98,hspace=.50)
colourbar=fig.colorbar(image,cax=fig.add_axes([.89,.15,.018,.76]))
colourbar.set_label(r'$\sqrt{|J_x|^2+|J_y|^2}$ (A/m), 10 MHz')
fig.savefig(ROOT/'figures/surface_currents_10MHz.png',dpi=220)
fig.savefig(ROOT/'figures/surface_currents_10MHz.pdf')
(ROOT/'current_summary.json').write_text(json.dumps(summary,indent=2))
print(json.dumps(summary,indent=2))

fig,axes=plt.subplots(1,3,figsize=(7.1,2.5),sharex=True,sharey=True)
for axis,kind,label in zip(axes,('AA','CC','AC'),('All aluminum','All CFRP','Aluminum / CFRP')):
    data=np.genfromtxt(ROOT/f'surface_currents_{kind}_10MHz.csv',delimiter=',',names=True)
    value=np.hypot(data['Jy_real_A_m'],data['Jy_imag_A_m'])
    triangulation=mtri.Triangulation(data['x_m']*1000,data['y_m']*1000)
    image=axis.tripcolor(triangulation,np.maximum(value,1e-8),shading='flat',cmap='viridis',norm=LogNorm(1e-6,.03))
    axis.axvline(120,color='white',ls='--',lw=.8)
    axis.set_xlim(80,160)
    axis.set_ylim(-30,30)
    axis.set_title(label,fontsize=8)
    axis.set_xlabel('x (mm)')
    axis.text(.5,-.43,'('+chr(97+list(axes).index(axis))+')',transform=axis.transAxes,ha='center')
axes[0].set_ylabel('y (mm)')
fig.subplots_adjust(left=.08,right=.86,bottom=.30,top=.88,wspace=.18)
colourbar=fig.colorbar(image,cax=fig.add_axes([.89,.30,.018,.58]))
colourbar.set_label(r'$|J_y|$ (A/m), 10 MHz')
fig.savefig(ROOT/'figures/transverse_current_10MHz.png',dpi=220)
fig.savefig(ROOT/'figures/transverse_current_10MHz.pdf')
