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
    photo_dir = OUT_FIG / "photos"
    im_bench = Image.open(photo_dir / "exp_bench_c3.jpg")      # 1086 x 1448
    im_c4    = Image.open(photo_dir / "exp_coupon_c4.jpg")     # 1672 x 941
    im_fer   = Image.open(photo_dir / "exp_ferrites.jpg")      # 2000 x 752

    # Tight, clean, publication-grade crops (preserving natural aspect ratios, removing clutter)
    # (a) Bench: keep VNA cleanly at top, cables, foam box, ferrites, and full C3 plate at bottom
    c_bench = im_bench.crop((135, 38, 950, 1448))              # 815 x 1410 (aspect 0.578)
    # (b) C4 coupon: tight uniform neutral margin around the 240x120 mm plate
    c_c4    = im_c4.crop((55, 88, 1625, 852))                  # 1570 x 764 (aspect 2.055)
    # (c) Ferrite chokes: crop out dark top-left table edge, keep plugs + cores + purple cables crisp
    c_fer   = im_fer.crop((20, 108, 1985, 692))                # 1965 x 584 (aspect 3.365)

    fig = plt.figure(figsize=(7.16, 2.92))
    gs = GridSpec(2, 3, figure=fig,
                  width_ratios=[0.96, 1.48, 1.56],
                  height_ratios=[1.36, 0.86],
                  left=0.012, right=0.988, top=0.915, bottom=0.145,
                  wspace=0.14, hspace=0.28)

    # --- (a) Full VNA measurement bench (C3 edge straps) ---
    ax_a = fig.add_subplot(gs[:, 0])
    ax_a.imshow(c_bench)
    ax_a.set_xticks([]); ax_a.set_yticks([])
    for sp in ax_a.spines.values():
        sp.set_edgecolor("#475569"); sp.set_linewidth(0.7)
    ax_a.set_title("(a) VNA bench (C3)", pad=3.5, fontsize=8.3)
    # Clean compact callouts on photo (a) (transAxes: y=1 is top, y=0 is bottom!)
    pill = dict(boxstyle="round,pad=0.16", fc="white", ec="#334155", lw=0.45, alpha=0.90)
    ax_a.text(0.50, 0.77, "Ceyear 3656D VNA", transform=ax_a.transAxes, ha="center", va="center",
              fontsize=5.8, fontweight="bold", color="#0F172A", bbox=pill)
    ax_a.text(0.50, 0.45, "EPS foam\n+ ferrites", transform=ax_a.transAxes, ha="center", va="center",
              fontsize=5.6, fontweight="bold", color="#1E3A8A", bbox=pill)
    ax_a.text(0.50, 0.042, "Al\u2013CFRP (C3 edge straps)", transform=ax_a.transAxes, ha="center", va="center",
              fontsize=5.6, fontweight="bold", color="#991B1B", bbox=pill)

    # --- (b) Top view of Al-CFRP coupon (C4 center straps) ---
    ax_b = fig.add_subplot(gs[0, 1])
    ax_b.imshow(c_c4)
    ax_b.set_xticks([]); ax_b.set_yticks([])
    for sp in ax_b.spines.values():
        sp.set_edgecolor("#475569"); sp.set_linewidth(0.7)
    ax_b.set_title("(b) Al\u2013CFRP coupon (C4 center straps)", pad=3.5, fontsize=8.3)
    ax_b.text(0.22, 0.85, "5052 Al", transform=ax_b.transAxes, ha="center", va="center",
              fontsize=6.2, fontweight="bold", color="#0F172A", bbox=pill)
    ax_b.text(0.78, 0.85, "3K T300 CFRP", transform=ax_b.transAxes, ha="center", va="center",
              fontsize=6.2, fontweight="bold", color="#0F172A", bbox=pill)
    ax_b.text(0.50, 0.14, "C4 straps ($y=0,+10$ mm) + Ag paste", transform=ax_b.transAxes, ha="center", va="center",
              fontsize=5.7, fontweight="bold", color="#065F46", bbox=pill)
    # Port labels P1-P4 right next to the 4 SMA pins
    p_pill = dict(boxstyle="round,pad=0.10", fc="#FEF3C7", ec="#92400E", lw=0.4, alpha=0.92)
    ax_b.text(0.065, 0.69, "P1", transform=ax_b.transAxes, fontsize=5.6, fontweight="bold", color="#78350F", bbox=p_pill)
    ax_b.text(0.905, 0.69, "P2", transform=ax_b.transAxes, fontsize=5.6, fontweight="bold", color="#78350F", bbox=p_pill)
    ax_b.text(0.065, 0.29, "P3", transform=ax_b.transAxes, fontsize=5.6, fontweight="bold", color="#78350F", bbox=p_pill)
    ax_b.text(0.905, 0.29, "P4", transform=ax_b.transAxes, fontsize=5.6, fontweight="bold", color="#78350F", bbox=p_pill)

    # --- (c) Close-up of snap-on NiZn ferrite chokes ---
    ax_c = fig.add_subplot(gs[1, 1])
    ax_c.imshow(c_fer)
    ax_c.set_xticks([]); ax_c.set_yticks([])
    for sp in ax_c.spines.values():
        sp.set_edgecolor("#475569"); sp.set_linewidth(0.7)
    ax_c.set_title("(c) Snap-on NiZn ferrite cable chokes", pad=3.5, fontsize=8.3)
    ax_c.text(0.03, 0.89, "SMA plugs", transform=ax_c.transAxes, ha="left", va="center",
              fontsize=5.5, fontweight="bold", color="#0F172A", bbox=pill)
    ax_c.text(0.61, 0.89, "13-mm NiZn cores (5/cable in test)", transform=ax_c.transAxes, ha="center", va="center",
              fontsize=5.5, fontweight="bold", color="#1E3A8A", bbox=pill)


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
