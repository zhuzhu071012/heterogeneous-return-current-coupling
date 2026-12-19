"""Render a diagnostic figure exclusively from numerical results, not from paper figures."""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from matplotlib.font_manager import fontManager
here=Path(__file__).resolve().parent
fontManager.addfont('C:/Windows/Fonts/msyh.ttc')
plt.rcParams.update({'font.family':'Microsoft YaHei','font.size':10,'axes.unicode_minus':False,
                     'text.color':'#162e47','axes.labelcolor':'#32465a','axes.spines.top':False,'axes.spines.right':False,
                     'axes.spines.left':False,'ytick.color':'#475664','xtick.color':'#475664','axes.edgecolor':'#b2bfce'})
fig=plt.figure(figsize=(11,7.4))
g=fig.add_gridspec(2,2,top=.88,bottom=.14,left=.085,right=.976,height_ratios=[.78,1],wspace=.27,hspace=.55)
ax=fig.add_subplot(g[0,:])
fig.text(.035,.951,'TC-DG-MTL 复核    |    横向电流片的位置能改变误差，移桥效应仍然存在',fontsize=15,weight='bold')
ax.set_title('a    S1 左端首四个横向电流片在 x 轴上的投影',loc='left',fontsize=12,pad=8)
x=np.r_[0.,20+99*(1-np.cos(np.pi*np.arange(9)/8))/2]
l=np.r_[0,(x[:-1]+x[1:])/2][:4]
r=(x[1:5]+x[:4])/2
w=r-l
a=x[:4]-w/2
a[0]=0
cols=['#285478','#00857c','#5652a2','#6187a1']
for lo,hi,y in [(a,a+w,1.4),(l,r,0.3)]:
    for k,(u,v) in enumerate(zip(lo,hi)):
        b=y+.24*(k%2)
        ax.add_patch(Rectangle((u,b-.18),v-u,.36,color=cols[k]))
        ax.text((u+v)/2,b,f'{u:.2f} – {v:.2f}',ha='center',va='center',color='white',fontsize=8.2)
for x0,x1,q in [(10,a[1],'空隙 4.06 mm'),(a[2],a[1]+w[1],'重叠 5.80 mm')]:
    ax.plot([x0,x0,x1,x1],[1.89,2.02,2.02,1.89],lw=1.1,c='#bc481c')
    ax.text((x0+x1)/2,2.06,q,ha='center',va='bottom',fontsize=9.5,color='#9b370f')
for x0 in r[:3]: ax.plot([x0,x0],[.02,.84],color='#808c9f',ls=':',lw=1)
ax.set(xlim=(-.2,47),ylim=(-.1,2.6),yticks=[.42,1.52],yticklabels=['半距形心','正文实现'],xlabel='x (mm)')
ax.tick_params(axis='y',length=0)
ax2=fig.add_subplot(g[1,0])
ax3=fig.add_subplot(g[1,1])
data=pd.read_csv(here/'discretization.csv')
data=data[data.M<=23]
tags=['AC_edge2','AC_center1','ACA_double_stagger']
u=np.arange(3)
for i,(k,lab,color) in enumerate([('original','正文实现','#194f78'),('centroid','半距形心','#00857c'),('station_only','仅站内互感','#e5934c')]):
    d=data[data.variant==k]
    b=[d[d['case']==t].NEXT_vs_M1_dB.abs().mean() for t in tags]
    bb=ax2.bar(u+.264*(i-1),b,.236,label=lab,color=color)
    ax2.bar_label(bb,fmt='%.3f',fontsize=8.5,padding=2)
ax2.set(xticks=u,xticklabels=['S1 边桥','S2 中心桥','M3 错列双缝'],ylim=(0,1.61),ylabel='CM NEXT 平均绝对幅差 (dB)')
ax2.set_title('b    相对 FEKO M1，各 22 个共同频点',loc='left',fontsize=11.6,pad=10)
ax2.legend(loc='upper left',frameon=False,ncol=3,fontsize=8.8,handlelength=1.2,columnspacing=1.1)
for a1 in [ax2,ax3]:
    a1.grid(axis='y',color='#dee6ea',lw=.8)
    a1.set_axisbelow(True)
    a1.tick_params(length=0,pad=6)
def change(tag):
    ds=data[data.variant==tag]
    def line(name):
        t=ds[ds['case']==name].set_index('f_MHz')
        return t.NEXT_dB if tag!='original' else t.NEXT_dB-t.NEXT_vs_M1_dB
    return (line('ACA_double_shift2')-line('ACA_double_edge2')).dropna().loc[10:]
base=change('original')
for j,(tag,lab,color) in enumerate([('original','正文实现','#194f78'),('centroid','半距形心','#00857c'),('station_only','仅站内互感','#d97424')]):
    q=data[data.variant==tag]
    t=q[q['case']=='ACA_double_shift2'].set_index('f_MHz').NEXT_dB
    v=q[q['case']=='ACA_double_edge2'].set_index('f_MHz').NEXT_dB
    err=(t-v-base).dropna()
    ax3.plot(err.index,err.values,['o-','s--','^:'][j],color=color,markersize=4,label=lab)
ax3.axhline(0,color='#506778',lw=.8)
ax3.set(ylim=(-.36,.17),xticks=[10,60,100,150,200,250,300],xlabel='频率 (MHz)',ylabel='移桥变化量的预测偏差 (dB)')
ax3.set_title('c    M4 减 M2，对照 FEKO 的 8 个共同频点',loc='left',fontsize=11.6,pad=10)
fig.text(.036,.028,'各对照沿用原材料、端接和节点数。图 b 的频段为 0.3–300 MHz。图 c 的偏差为 TC 预测的变化量减去 FEKO 的变化量。',fontsize=9,color='#52697f')
fig.savefig(here/'review_evidence.png',dpi=160,facecolor='white')
