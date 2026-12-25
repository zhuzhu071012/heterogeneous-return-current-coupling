"""Figures 8 and 9. The displayed measurements are subsets of the 401-point sweeps."""
from pathlib import Path
import sys
import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.gridspec import GridSpec
from matplotlib.lines import Line2D
from PIL import Image
import numpy as np
P = Path(__file__).resolve().parent
OUT_FIG = P / "figures"
sys.path.insert(0,str(P.parents[1] / "E7_h4_g0p5_revision"))
from statistics_e7 import f,X,Y,A,d,p,model,ref,position,th

plt.rcParams.update({"pdf.fonttype":42,"font.family":"Times New Roman","mathtext.fontset":"stix",
 "font.size":8,"axes.labelsize":8,"axes.linewidth":.55,"axes.titlesize":8.3,
 "xtick.labelsize":7.6,"ytick.labelsize":7.6,"legend.fontsize":7.6,
 "xtick.major.size":2.8,"ytick.major.size":2.8,"xtick.major.pad":2,"ytick.major.pad":2})
colors=["#4e5d74","#b3411e","#006c9c"]
names=["C1 (Al)","C3 (edge)","C4 (center)"]
markers=["^","o","s"]
linestyles=[(0,(1.7,1.1)),"-",(0,(4,1.6))]
tc=model("TC")[1]
pred=[Y,*tc]
obs=[A,*X]
assert len(f)==401 and np.allclose(th["Rc"][1],[.434,.827],atol=.0005)

def axes_style(ax):
    ax.set_xscale("log")
    ticks=[.3,1,3,10,30,100,300]
    ax.set_xticks(ticks,["0.3","1","3","10","30","100","300"])
    ax.set_xlim(.277,329)
    ax.minorticks_off()
    ax.grid(True,ls=":",lw=.42,alpha=.57)
    ax.set_axisbelow(True)
    ax.set_xlabel("Frequency (MHz)",labelpad=1.4)

def compare(ax,i,j,fn):
    ax.plot(f,fn(pred[i][j]),lw=1.25,ls=linestyles[i],color=colors[i])
    ax.plot(f,fn(obs[i][j]),ls="none",marker=markers[i],mfc="white",
            ms=3.1,mew=.73,color=colors[i],markevery=10,zorder=5-i)

def key(n):
    return [Line2D([],[],ls=linestyles[i],marker=markers[i],ms=3.3,lw=1.15,mfc="white",mew=.75,
                   color=colors[i],label=names[i]) for i in range(n)]

def setup():
    # PHOTO_LAYOUT
    ax=fig.add_subplot(gs[:,2])
    pos=ax.get_position()
    ax.set_position([pos.x0+.038,pos.y0,pos.width-.038,pos.height])
    for i in range(3):
        compare(ax,i,0,d)
    check,=ax.plot(f,d(ref["cal"][1,:,1,0]),color="#2e7856",lw=.9,ls="-.",label="Thru check (C3/C4)")
    ax.set_title("(d) Through transmission",pad=3.5)
    ax.set_ylabel(r"$|S_{21}|$ (dB)",labelpad=1)
    ax.set_ylim(-6.05,.37)
    axes_style(ax)
    ax.legend(handles=key(3)+[check],loc="lower left",frameon=False,fontsize=7.3,
              title="Lines  TC-DG-MTL\nSymbols  Measured",title_fontsize=7.2,
              handlelength=2.2,handletextpad=.55,borderpad=.2,labelspacing=.33)
    fig.savefig(OUT_FIG/"fig10p_exp_setup_thru.pdf",dpi=400,bbox_inches="tight",pad_inches=.026)
    plt.close(fig)

def validation():
    fig,axs=plt.subplots(2,3,figsize=(7.16,3.92))
    fig.subplots_adjust(left=.073,right=.982,top=.846,bottom=.098,wspace=.365,hspace=.54)
    for r,name in enumerate(["NEXT","FEXT"]):
        j=r+1
        a,b,c=axs[r]
        a.set_title(f"({'ad'[r]}) {name} magnitude",pad=3)
        b.set_title(f"({'be'[r]}) {name} phase",pad=3)
        c.set_title(f"({'cf'[r]}) {name}, edge minus center",pad=3)
        for i in range(3):
            compare(a,i,j,d)
            if i:
                compare(b,i,j,p if r==0 else lambda z:p(z)%360)
        a.set_ylabel(rf"$|S_{{{j+2}1}}|$ (dB)",labelpad=1)
        a.set_ylim(-93,-20)
        a.set_yticks([-90,-75,-60,-45,-30])
        b.set_ylabel(rf"$\angle S_{{{j+2}1}}$ (deg)",labelpad=1)
        b.set_ylim(*([78,245] if r else [-66,69]))
        b.set_yticks([90,120,150,180,210,240] if r else [-60,-30,0,30,60])
        c.axhline(0,ls=":",lw=.7,color="#666666")
        for m,l,col,style in [("Seg","Seg-DG","#8d4869","--"),("diag","Self only","#24784d","-."),("TC","Full TC","#006c9c","-")]:
            c.plot(f,d(position(model(m)[1])[j]),color=col,ls=style,lw=1.2,label=l)
        c.plot(f,d(position(X)[j]),ls="-",lw=.65,marker="o",ms=2.8,mfc="white",mew=.72,
               color="#181a1b",markevery=10,label="Measured")
        c.set_ylim(-6.7,12.8)
        c.set_yticks([-6,-3,0,3,6,9,12])
        c.set_ylabel(r"$\Delta$"+name+" (dB)",labelpad=1)
        for ax in (a,b,c): axes_style(ax)
    fig.legend(handles=key(3),bbox_to_anchor=(.338,.999),loc="upper center",frameon=False,ncol=3,
               columnspacing=1,handletextpad=.45,handlelength=2.2,borderpad=0,
               title="Magnitude and phase     Lines  TC-DG-MTL     Symbols  Measured",
               title_fontsize=7.8)
    hh,ll=axs[0,2].get_legend_handles_labels()
    fig.legend(hh,ll,bbox_to_anchor=(.823,1),loc="upper center",frameon=False,ncol=2,
               columnspacing=1.15,handletextpad=.42,handlelength=2,borderpad=0)
    fig.savefig(OUT_FIG/"fig10p_exp_validation.pdf",bbox_inches="tight",pad_inches=.024)
    plt.close(fig)
if __name__=="__main__":
    setup()
    validation()
