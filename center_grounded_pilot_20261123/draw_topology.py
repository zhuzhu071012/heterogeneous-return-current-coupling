"""Schematic only: user-requested balanced 50-ohm center-tap grounding."""
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle,Circle,FancyBboxPatch
P=Path(__file__).resolve().parent
plt.rcParams.update({'font.family':'Microsoft YaHei','mathtext.fontset':'stix','font.size':11,'pdf.fonttype':42})
BLUE='#0072B2';ORANGE='#D55E00';GRAY='#69747E'
def text(ax,x,y,s,**kw):ax.text(x,y,s,ha='center',va='center',**kw)
def draw(ax,color=GRAY,caption=''):
    ax.set_xlim(-4.4,4.4);ax.set_ylim(-.8,5);ax.set_axis_off()
    ax.add_patch(Rectangle((-4,-.35),8,.35,fc='#DCE1E6',ec=GRAY))
    ax.plot([0,0],[0,3],color=color,lw=2);ax.plot(0,0,'o',color='black',ms=5)
    for sign in (-1,1):
        a,b=sorted([sign*.65,sign*2.5])
        ax.plot([0,sign*.65],[3,3],color=color,lw=2)
        ax.add_patch(Rectangle((a,2.80),b-a,.4,fc='white',ec=color,lw=1.5))
        text(ax,(a+b)/2,3,'50 Ω',color=color)
        ax.plot([sign*2.5,sign*3.5],[3,3],color=color,lw=2)
        ax.add_patch(Circle((sign*3.5,3),.12,fc=color,ec=color))
    ax.plot(0,3,'o',color='black',ms=6);text(ax,0,3.4,'共同点 N',fontsize=11)
    text(ax,-3.5,3.7,'线1');text(ax,3.5,3.7,'线2')
    text(ax,0,-.63,'有限铝板 / 拼接板',color=GRAY)
    text(ax,0,4.6,caption,fontsize=13)
fig=plt.figure(figsize=(12,8.2));fig.suptitle('按你的方案修改：两根线各经 50 Ω 汇到共同点，再用一根导线接板',fontsize=16,y=.98)
ax=fig.add_axes([.03,.50,.46,.43]);draw(ax,caption='(a) 每个线对、每个端部的连接')
text(ax,1.9,1.4,'一根实际接地导线\n长 4 mm，半径 0.055 mm',fontsize=10,color=GRAY)
ax.annotate('',xy=(0,1.3),xytext=(.65,1.4),arrowprops=dict(arrowstyle='->',color=GRAY))
text(ax,-2.35,1.4,'不是把两根信号线直接短路；\n中间保留两只 50 Ω。',fontsize=10,color=GRAY)

ax=fig.add_axes([.54,.55,.43,.34]);ax.set_axis_off()
ax.add_patch(FancyBboxPatch((0,0),1,1,boxstyle='round,pad=.02',fc='#F5F7FA',ec='#B3BDC6',transform=ax.transAxes,clip_on=False))
text(ax,.5,.86,'近端主扰的两个独立源',fontsize=13)
text(ax,.5,.65,'差模 DM：Vs1 = −0.5 V，Vs2 = +0.5 V',fontsize=11,color=BLUE)
text(ax,.5,.46,'共模 CM：Vs1 = +0.5 V，Vs2 = +0.5 V',fontsize=11,color=ORANGE)
text(ax,.5,.25,'其他三个端部不加源，仍保留两只 50 Ω。',fontsize=10)
text(ax,.5,.08,'两种激励的理想可用源功率相同。',fontsize=10,color=GRAY)

ax=fig.add_axes([.03,.09,.46,.35]);draw(ax,BLUE,'(b) 理想对称差模：两支路电流抵消')
for a,b in [((2.8,2.4),(.35,2.4)),((-.35,2.4),(-2.8,2.4))]:ax.annotate('',xy=b,xytext=a,arrowprops=dict(arrowstyle='->',color=BLUE,lw=2))
text(ax,-2.1,1.6,'电流从一根线进入，\n经两只电阻回到另一根线。',fontsize=10,color=BLUE)
text(ax,1.95,1.45,'接地线电流约为 0\n（理想对称电路）',fontsize=10,color=BLUE)

ax=fig.add_axes([.53,.09,.46,.35]);draw(ax,ORANGE,'(c) 共模：两支路电流汇入接地导线')
for a,b in [((2.8,2.4),(.35,2.4)),((-2.8,2.4),(-.35,2.4)),((0,2.15),(0,.35))]:ax.annotate('',xy=b,xytext=a,arrowprops=dict(arrowstyle='->',color=ORANGE,lw=2))
text(ax,2.15,1.35,'共同接地线及板\n参与回流。',fontsize=10,color=ORANGE)
text(ax,-2.1,1.35,'两支路电流相加',fontsize=10,color=ORANGE)
fig.text(.5,.042,'理想电阻部分：Z差模 = 50 + 50 = 100 Ω；Z共模 = 50 ∥ 50 = 25 Ω。接地导线和板的阻抗另外参与。',ha='center',fontsize=10)
fig.text(.5,.016,'下排以无源负载端为概念示意，非已求得的场电流图。每个实际共同点都独立接到本地板面。',ha='center',fontsize=9,color=GRAY)
fig.savefig(P/'center_grounded_topology.png',dpi=200);fig.savefig(P/'center_grounded_topology.pdf');plt.close(fig)
print('Topology diagram saved')
