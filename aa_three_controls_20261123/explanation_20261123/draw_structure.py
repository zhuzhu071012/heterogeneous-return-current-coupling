"""Draw input-based engineering schematics. No numerical EM solve."""
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle,Circle,FancyArrowPatch,FancyBboxPatch
P=Path(__file__).resolve().parent
plt.rcParams.update({'font.family':'Microsoft YaHei','mathtext.fontset':'stix','font.size':10,'axes.unicode_minus':False,'pdf.fonttype':42})
BLUE='#0072B2';ORANGE='#D55E00';GREEN='#16885A';PURPLE='#7855A4';GRAY='#6D747B'
def txt(ax,x,y,s,**kw):return ax.text(x,y,s,ha=kw.pop('ha','center'),va=kw.pop('va','center'),**kw)
def arrow(ax,a,b,label=None,offset=(0,0),color=GRAY):
    ax.annotate('',xy=b,xytext=a,arrowprops=dict(arrowstyle='<->',color=color,lw=1))
    if label:txt(ax,(a[0]+b[0])/2+offset[0],(a[1]+b[1])/2+offset[1],label,color=color,fontsize=10)
def note(ax,label,xy,pos,color='black',ha='center'):
    ax.annotate(label,xy=xy,xytext=pos,ha=ha,va='center',fontsize=10,color=color,
                arrowprops=dict(arrowstyle='->',color=color,lw=.9),bbox=dict(boxstyle='round,pad=.3',fc='white',ec='none',alpha=.95))
def clean(ax):ax.set_axis_off()

# Figure 1: physical FEKO geometry, with true full-board dimensions and enlarged details.
fig=plt.figure(figsize=(13,8.8));fig.suptitle('图1  FEKO 实际建模的结构：全铝板上方的两对差分导线',fontsize=17,y=.985)
ax=fig.add_axes([.035,.47,.65,.45]);ax.set_xlim(-38,278);ax.set_ylim(-18,146);clean(ax)
ax.add_patch(Rectangle((0,0),240,120,facecolor='#E9EDF0',edgecolor='#87939C',lw=1.2))
for color,cy in [(BLUE,50),(ORANGE,70)]:
    for yy in (cy-1.1,cy+1.1):ax.plot([20,220],[yy,yy],color=color,lw=2.3)
    for xx in (20,220):
        ax.plot([xx,xx],[cy-1.1,cy+1.1],color=color,lw=1.2)
        ax.plot(xx,cy,marker='s',markersize=5,color='#B72135')
note(ax,'受扰线对（2 根线）',(120,71.1),(120,92),ORANGE)
note(ax,'主扰线对（2 根线）',(120,48.9),(120,32),BLUE)
note(ax,'NEXT\n100 Ω 浮置负载',(20,70),(-14,111))
note(ax,'FEXT\n100 Ω 浮置负载',(220,70),(253,109))
note(ax,'1 V 电压源＋100 Ω\n串联，跨接同一线对',(20,50),(-14,18))
note(ax,'100 Ω\n浮置负载',(220,50),(253,20))
arrow(ax,(0,-7),(240,-7),'板长 240 mm',(0,-7))
arrow(ax,(260,0),(260,120));txt(ax,270,60,'板宽\n120 mm',fontsize=10)
arrow(ax,(20,132),(220,132),'主线长度 200 mm',(0,8))
ax.add_patch(Rectangle((15,44),18,13,fill=False,ec=PURPLE,ls='--',lw=1.6))
txt(ax,120,10,'铝板：厚度参数 1.3 mm；所有主线位于板面上方 4 mm',fontsize=10,color=GRAY)
txt(ax,0,147,'(a) 俯视图：红色小方块是源/负载加载位置',ha='left',fontsize=12)

ax=fig.add_axes([.73,.54,.25,.31]);clean(ax);ax.set_xlim(-17,17);ax.set_ylim(-3.6,11);ax.set_aspect('equal',adjustable='box')
ax.add_patch(Rectangle((-16,-1.3),32,1.3,fc='#CBD2D8',ec=GRAY))
for y in (-11.1,-8.9):ax.add_patch(Circle((y,4),.55,fc=BLUE,ec=BLUE))
for y in (8.9,11.1):ax.add_patch(Circle((y,4),.55,fc=ORANGE,ec=ORANGE))
arrow(ax,(-14,0),(-14,4),'4 mm',(-1.5,0))
arrow(ax,(-10,8),(10,8),'两对中心相距 20 mm',(0,1.4))
txt(ax,0,-2.5,'铝板横截面',color=GRAY)
txt(ax,0,6.2,'每根主线半径 0.55 mm',fontsize=9)
txt(ax,0,11,'(b) 横截面',fontsize=12)

ax=fig.add_axes([.045,.10,.61,.30]);clean(ax);ax.set_xlim(-1.5,6.1);ax.set_ylim(-2,2.15)
for y in (-1.1,1.1):ax.plot([0,5.6],[y,y],color=BLUE,lw=4)
ax.plot([0,0],[-1.1,-.3666667],color=BLUE,lw=1.5)
ax.plot([0,0],[.3666667,1.1],color=BLUE,lw=1.5)
ax.plot([0,0],[-.3666667,.3666667],color='#B72135',lw=4)
for y in (-1.1,-.3666667,.3666667,1.1):ax.plot(0,y,'o',color=BLUE,ms=4)
ax.axvline(3.125,color=PURPLE,lw=1.2,ls='--',ymin=.13,ymax=.83)
note(ax,'中央 0.733 mm 段\n施加源＋100 Ω',(0,0),(1.55,0))
note(ax,'桥线是实体细导线\n半径 0.055 mm',(0,.80),(-.85,1.65))
txt(ax,4.65,1.55,'两根纵向主线 →',color=BLUE)
arrow(ax,(-.5,-1.1),(-.5,1.1),'2.2 mm',(-.45,0))
txt(ax,3.125,-1.7,'G3 分区位置\n距端点 3.125 mm',color=PURPLE,fontsize=9)
txt(ax,-1.4,2.2,'(c) 主扰近端放大：桥线跨在线对内部',ha='left',fontsize=12)

ax=fig.add_axes([.72,.12,.26,.26]);clean(ax)
ax.add_patch(FancyBboxPatch((0,0),1,1,boxstyle='round,pad=.02',fc='#FFF4DE',ec='#D9B56B',transform=ax.transAxes,clip_on=False))
txt(ax,.5,.79,'关键：桥线没有接到板上',fontsize=12,color='#8D4A00',weight='bold')
txt(ax,.5,.46,'源和负载都跨接在线对内部。\n主回路经另一根导线闭合。\n导线与板通过电磁场耦合。',fontsize=11,linespacing=1.7)
txt(ax,.5,.12,'虚拟 L/C 不是 FEKO 中新增的器件。',fontsize=9,color=GRAY)
fig.text(.5,.025,'依据 FEKO 输入脚本重绘，不是软件界面截图；局部放大不按比例。FEKO 板面采用表面阻抗表示，图示厚度为物理参数。',ha='center',fontsize=9,color=GRAY)
fig.savefig(P/'01_FEKO_structure.png',dpi=200);fig.savefig(P/'01_FEKO_structure.pdf');plt.close(fig)

# Figure 2: exact node/branch count for one of four endpoint units.
fig=plt.figure(figsize=(13,8.5));fig.suptitle('图2  同一段真实导线，如何在 G3 中表示为端部电路',fontsize=17,y=.985)
nodes=np.array([[4,-1.6],[2,-1.6],[0,-1.6],[0,-.55],[0,.55],[0,1.6],[2,1.6],[4,1.6]])
edges=[(0,1),(1,2),(2,3),(3,4),(4,5),(5,6),(6,7)]
def end_axes(rect,title):
    ax=fig.add_axes(rect);clean(ax);ax.set_xlim(-1.0,6.5);ax.set_ylim(-2.5,2.8);txt(ax,2.5,2.55,title,fontsize=12);return ax
ax=end_axes([.035,.43,.43,.48],'(a) 一个线对的一端：原导体上划分节点')
for j,(a,b) in enumerate(edges):
    ax.plot(*nodes[[a,b]].T,color='#B72135' if j==3 else BLUE,lw=4 if j in (0,1,5,6) else 2)
for j,(x,y) in enumerate(nodes):ax.plot(x,y,'o',color='black',ms=4);txt(ax,x+.13,y+(.2 if y>=0 else -.22),str(j+1),fontsize=9)
for y in (-1.6,1.6):ax.plot([4,5.9],[y,y],color=GRAY,lw=1,ls='--')
ax.plot([4,4],[-2,2],color=PURPLE,ls='--',lw=1)
txt(ax,5.2,0,'连接到\n中段 MTL',fontsize=10,color=GRAY)
txt(ax,1.3,0,'中央段：\n源＋100 Ω',fontsize=10,color='#B72135')
arrow(ax,(0,-2.2),(4,-2.2),'纵向引出段 3.125 mm',(0,-.30))
txt(ax,0,2.0,'桥线',color=BLUE,fontsize=10)

def inductor(ax,p,q,color=ORANGE):
    d=q-p;length=np.linalg.norm(d);u=d/length;normal=np.array([-u[1],u[0]])
    t=np.linspace(0,1,160);amp=np.where((t>=.16)&(t<=.84),.11*np.sin((t-.16)/.68*8*np.pi),0)
    v=p+t[:,None]*d+amp[:,None]*normal
    ax.plot(v[:,0],v[:,1],color=color,lw=1.6)
ax=end_axes([.505,.43,.46,.48],'(b) 每条支路计入电感；节点计入电荷')
for j,(a,b) in enumerate(edges):
    if j==3:
        p,q=nodes[a],nodes[b];ax.plot([0,0],[-.55,-.43],color=ORANGE,lw=1.5);ax.plot([0,0],[.43,.55],color=ORANGE,lw=1.5)
        ax.add_patch(Rectangle((-.20,-.43),.40,.86,fc='#FFF2E8',ec=ORANGE,lw=1.2));txt(ax,0,0,'L\nR\n源',fontsize=8,color=ORANGE)
    else:inductor(ax,nodes[a],nodes[b])
for j,(x,y) in enumerate(nodes):
    ax.add_patch(Circle((x,y),.20,fc=GREEN,ec='none',alpha=.14));ax.plot(x,y,'o',color='black',ms=4)
    txt(ax,x+.16,y+(.24 if y>=0 else -.24),f'q{j+1}',color=GREEN,fontsize=9)
for y in (-1.6,1.6):ax.plot([4,5.9],[y,y],color=GRAY,lw=1,ls='--')
txt(ax,2,0.5,'磁场 → 支路自感、互感矩阵 L',color=ORANGE,fontsize=10)
txt(ax,2,-.15,'电场 → 节点电容矩阵 C',color=GREEN,fontsize=10)
txt(ax,2,-.65,'电容不逐个画出；q = C v',color=GREEN,fontsize=9)
txt(ax,2,-2.20,'这些 L/C 是场的等效，不是新焊接的元件',color=GRAY,fontsize=9)
fig.text(.5,.402,'一个线对的一端：8 个节点＋7 条支路；两对导线 × 两端，共 32 个节点＋28 条支路。',ha='center',fontsize=12)

ax=fig.add_axes([.07,.11,.86,.24]);clean(ax);ax.set_xlim(-.3,12.3);ax.set_ylim(0,3)
for x,w,color,title,detail in [(0,2.8,'#FFF0E7','左端：两对线的端部电路','3.125 mm 主线＋桥线'),(3.25,5.5,'#E7F2FA','中段：四导体 GI-MTL','193.75 mm，保留原截面参数'),(9.2,2.8,'#FFF0E7','右端：两对线的端部电路','3.125 mm 主线＋桥线')]:
    ax.add_patch(FancyBboxPatch((x,.65),w,1.35,boxstyle='round,pad=.04',fc=color,ec=GRAY))
    txt(ax,x+w/2,1.55,title,fontsize=10);txt(ax,x+w/2,1.03,detail,fontsize=9,color=GRAY)
for a,b in [(2.8,3.25),(8.75,9.2)]:
    ax.annotate('',xy=(b,1.3),xytext=(a,1.3),arrowprops=dict(arrowstyle='<->',color=GRAY))
txt(ax,6,2.65,'(c) 三个功能区域通过节点电压、电流联合求解；不是三段或五段均匀 MTL',fontsize=12)
txt(ax,6,.15,'纵向长度：3.125＋193.75＋3.125＝200 mm；区域框宽度不按比例',fontsize=10)
fig.text(.5,.025,'图示说明近似模型的构造。当前 G3 的平滑线核和端部—主线跨区耦合尚未独立验证，参考面/离散检查未全部通过。',ha='center',fontsize=9,color='#A33C24')
fig.savefig(P/'02_geometry_to_G3.png',dpi=200);fig.savefig(P/'02_geometry_to_G3.pdf');plt.close(fig)
print('Saved four schematic files')
