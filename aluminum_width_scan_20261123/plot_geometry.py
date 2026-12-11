"""Geometry illustration only; not an electromagnetic calculation."""
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
P=Path(__file__).resolve().parent;F=P/'figures';F.mkdir(exist_ok=True)
plt.rcParams.update({'font.family':'Times New Roman','font.size':10,'savefig.dpi':220})
fig,ax=plt.subplots(figsize=(7.5,6))
for width,color in ((240,'#D55E00'),(120,'#000000'),(60,'#0072B2')):
 ax.add_patch(Rectangle((0,-width/2),240,width,facecolor=color,edgecolor=color,alpha=.07,lw=1.8))
 ax.plot([0,240,240,0,0],[-width/2,-width/2,width/2,width/2,-width/2],color=color,lw=1.3,label=f'{width} mm plate width')
 ax.annotate('',(250,width/2),(250,-width/2),arrowprops=dict(arrowstyle='<->',color=color,lw=1))
 ax.text(255,width/2-5,f'{width} mm',color=color,va='top')
for y in (-11.1,-8.9,8.9,11.1):ax.plot([20,220],[y,y],color='#006648',lw=1.3)
for x in (20,220):
 for y in (-10,10):ax.scatter([x],[y],s=22,color='#CC3311',zorder=5)
ax.annotate('Four unchanged wires\nand four ground contacts',xy=(60,10),xytext=(45,55),arrowprops=dict(arrowstyle='->'),color='#006648')
ax.annotate('',(0,-135),(240,-135),arrowprops=dict(arrowstyle='<->'))
ax.text(120,-139,'Fixed plate length: 240 mm',ha='center',va='top')
ax.set_xlim(-10,295);ax.set_ylim(-155,130);ax.set_aspect('equal');ax.set_xlabel('x (mm)');ax.set_ylabel('y (mm)');ax.set_title('Top view: only the aluminum plate width changes');ax.legend(loc='upper left',fontsize=8);ax.grid(alpha=.15)
fig.tight_layout();fig.savefig(F/'geometry_widths.png',bbox_inches='tight');fig.savefig(F/'geometry_widths.pdf',bbox_inches='tight')
