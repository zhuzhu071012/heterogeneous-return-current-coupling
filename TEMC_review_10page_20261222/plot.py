"""Plot signed contrasts and phase on identical measured/model grids after audit.py."""
from pathlib import Path
import numpy as np
import os
R=Path(__file__).resolve().parent
P=R.parent
os.environ.setdefault('MPLCONFIGDIR',str(P/'tmp'/'pdfs'/R.name))
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import FixedLocator,FormatStrFormatter
def read(tag):
    f,d,p=np.loadtxt(P/'ZY1'/('0'+tag+'.s2p'),skiprows=5,usecols=(0,3,4)).T
    return f/1e6,10**(d/20)*np.exp(1j*np.deg2rad(p))
f=read('3_Next1')[0]
s=np.load(R/'review_sweep.npz')
X=np.array([[read(str(k)+'_'+n)[1] for n in ['Thru','Next1','Fext1','Next2','Fext2']] for k in [3,4]])
def contrast(t):return 20*np.log10(abs(t[0]/t[1]))
def cross(v):
    i=np.flatnonzero(np.diff(np.sign(v)))[0]
    return np.exp(np.interp(0,v[i:i+2],np.log(f[i:i+2])))
B=(f>=30)&(f<=200)
for name,T in [('Run 1',X[:,:3]),('Run 2',X[:,[0,3,4]])]+[(n,s[n][1]) for n in s.files]:
    for j in (1,2):
        v=contrast(T[:,j])
        err=v-contrast(X[:,j])
        phi=np.angle(T[:,j],deg=True)
        print(name,j,'mean,min,max',v[B].mean(),v[B].min(),v[B].max(),'signed err range',err[B].min(),err[B].max(),'300 MHz',v[-1],phi[:,-1], 'phase peaks',phi.max(1))
        if (np.diff(np.sign(v))!=0).any(): print('zero',cross(v))
mpl.rcParams.update({'font.family':'Microsoft YaHei','font.size':10,'axes.unicode_minus':False,'axes.spines.right':False,'axes.spines.top':False,'text.color':'#152944','axes.labelcolor':'#273E55','xtick.color':'#415269','ytick.color':'#415269','axes.edgecolor':'#9BAABC','axes.titleweight':'bold','axes.titlesize':12})
fig,axs=plt.subplots(2,2,figsize=(11.8,7.35))
fig.subplots_adjust(top=.81,bottom=.12,left=.08,right=.973,hspace=.44,wspace=.22)
fig.text(.08,.943,'搭接位置与串扰   |   两线单缝试件',fontsize=18,weight='bold')
fig.text(.08,.893,'上排为边缘 C3 减中心 C4 的幅值差，下排为各自的 NEXT 相位。所有模型使用相同的正向 Thru 辨识电阻。',fontsize=10.5)
for k,ax in enumerate(axs.flat):
    ax.set_xscale('log')
    ax.set_xlim(.3,300)
    ax.xaxis.set_major_locator(FixedLocator([.3,1,3,10,30,100,300]))
    ax.xaxis.set_major_formatter(FormatStrFormatter('%g'))
    ax.minorticks_off()
    ax.grid(color='#dce3ea',lw=.65)
    ax.axhline(0,color='#a4b3c0',linewidth=.9)
    ax.axvspan(30,200,color='#e4f0f3',alpha=.63)
    ax.set_title(['(a)  ΔNEXT','(b)  ΔFEXT','(c)  C3 边缘搭接','(d)  C4 中心搭接'][k],loc='left',pad=9)
    ax.set_ylabel('幅值差 (dB)' if k<2 else '相位 (°)')
    if k>1: ax.set_xlabel('频率 (MHz)')
    for z,txt,clr,sty,lw in [(s['Seg'][1],'Seg-DG','#85899C','--',1.4),(s['TC'][1],'TC-DG-MTL','#C44F20','-',2),(X[:,[0,3,4]],'实测 2','#489CA0','-',2.5),(X[:,:3],'实测 1','#112F57','-',1.5),(s['diag'][1],'仅对角自感','#9264B0',(0,(4,3)),1.5)]:
        if k>1 and txt=='Seg-DG': continue
        y=contrast(z[:,k+1]) if k<2 else np.angle(z[k-2,1],deg=True)
        ax.plot(f,y,linestyle=sty,lw=lw,c=clr,label=txt)
    if k<2:
        ax.set_ylim(-7,13);ax.set_yticks([-5,0,5,10])
    else:
        ax.set_ylim(-65,68);ax.set_yticks([-60,-30,0,30,60])
fig.legend(*axs[0,0].get_legend_handles_labels(),loc='upper right',bbox_to_anchor=(.985,.984),ncol=5,frameon=False,handlelength=2.0,columnspacing=1.1,fontsize=9)
fig.text(.08,.018,'阴影区为 30–200 MHz。两次扫频反映短时重复性。计算复用论文求解器，按 401 个实测频点重新求解。',fontsize=9.2,color='#415269')
fig.savefig(R/'comparison.png',dpi=165)
