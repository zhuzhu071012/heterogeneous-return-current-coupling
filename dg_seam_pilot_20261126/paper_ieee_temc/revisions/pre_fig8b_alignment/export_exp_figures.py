"""Figures 8 and 9. The displayed measurements are subsets of the 401-point sweeps."""
from pathlib import Path
import sys
import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.lines import Line2D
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
    '''Typeset Fig. 8 by placing the original JPEG streams behind vector labels.'''
    import io
    import fitz
    from matplotlib.patches import Rectangle, FancyArrow

    # PDF layout in points, measured from the top left. Each view is a PDF
    # clipping window. The two C3 views refer to the same original photograph.
    W,H=502.06528,195.28192
    fig=plt.figure(figsize=(W/72,H/72),facecolor="none")
    board=fig.add_axes([0,0,1,1],frameon=False)
    board.set(xlim=(0,W),ylim=(H,0))
    board.set_axis_off()
    views=[]
    def photograph(filename,frame,source):
        x,y,w,h=frame
        left,top,sw=source
        sh=sw*h/w
        views.append((filename,(x,y,x+w,y+h),(left,top,left+sw,top+sh)))
        board.add_patch(Rectangle((x,y),w,h,facecolor="none",edgecolor="#404449",lw=.42))
        return lambda px,py:(x+(px-left)*w/sw,y+(py-top)*w/sw)
    def caption(x,y,text):
        board.text(x,y,text,ha="center",va="center",fontsize=8.5)
    def tag(x,y,text):
        board.text(x,y,text,ha="center",va="center",fontsize=7.2,fontweight='bold',
                   color="black",bbox=dict(boxstyle="square,pad=.11",fc="white",ec="#333333",lw=.32))
    def point(x,y,dx,dy=0):
        board.add_patch(FancyArrow(x-dx,y-dy,dx,dy,width=1.28,head_width=4.6,
                                   head_length=5.3,facecolor="#ffdc42",edgecolor="black",
                                   linewidth=.60,length_includes_head=True,joinstyle="miter"))

    bench=photograph("exp_bench_c3.jpg",(1,.8,103.5,182.0),(149,52,782))
    edge=photograph("exp_bench_c3.jpg",(111,.8,181,85.1),(158,1043,765))
    center=photograph("exp_coupon_c4.jpg",(111,97.7,181,85.1),(60,100,1560))
    caption(52.75,189.2,"(a) C3 measurement setup")
    caption(201.5,91.6,"(b) C3 with edge straps")
    caption(201.5,189.2,"(c) C4 with center straps")
    photograph("exp_ferrites.jpg",(299,.8,202,55.5),(20,135,1960))
    caption(400,62.3,"(d) Four ferrite cores per coaxial cable")
    caption(410,189.2,"(e) Through transmission")
    # Arrowheads stop just short of the physical straps. No marks on wires.
    for px,py in [(510,1097),(506,1325)]: point(*edge(px,py),19)
    point(*center(774,395),17,9)
    point(*center(770,469),19)
    tag(*edge(312,1100),"Al")
    tag(*edge(762,1100),"CFRP")
    for px,py,port in [(195,300,"P1"),(1482,300,"P2"),(195,635,"P3"),(1482,635,"P4")]:
        tag(*center(px,py),port)

    ax=fig.add_axes([325/W,(H-161.9)/H,167.5/W,90.8/H])
    for i in range(3):
        compare(ax,i,0,d)
    check,=ax.plot(f,d(ref["cal"][1,:,1,0]),color="#2e7856",lw=.9,ls="-.",label="Thru check (C3/C4)")
    ax.set_ylabel(r"$|S_{21}|$ (dB)",labelpad=1)
    ax.set_ylim(-6.05,.37)
    axes_style(ax)
    ax.legend(handles=key(3)+[check],loc="lower left",frameon=False,fontsize=7.6,
              title="Lines  TC-DG-MTL\nSymbols  Measured",title_fontsize=7.5,
              handlelength=2.2,handletextpad=.55,borderpad=.2,labelspacing=.33)
    vector=io.BytesIO()
    fig.savefig(vector,format='pdf',transparent=True,metadata={'CreationDate':None})
    plt.close(fig)
    # Place the photos in the PDF as supplied, with no resampling or re-encoding.
    with fitz.open(stream=vector.getvalue(),filetype="pdf") as layout,fitz.open() as originals:
        dest=layout[0]
        pages={}
        for file,frame,window in views:
            if file not in pages:
                raw=(OUT_FIG/"photos"/file).read_bytes()
                from PIL import Image as JPEG
                with JPEG.open(io.BytesIO(raw)) as img:
                    width,height=img.size
                page=originals.new_page(width=width,height=height)
                obj=page.insert_image(page.rect,stream=raw)
                assert originals.xref_stream_raw(obj)==raw
                pages[file]=page.number
        for file,frame,window in views:
            dest.show_pdf_page(fitz.Rect(frame),originals,pages[file],clip=fitz.Rect(window),overlay=False)
        out=OUT_FIG/"fig10p_exp_setup_thru.pdf"
        layout.save(out,garbage=4,deflate=True,no_new_id=True)
    with fitz.open(out) as result:
        streams={result.xref_stream_raw(im[0]) for im in result[0].get_images()}
        assert streams=={(OUT_FIG/"photos"/file).read_bytes() for file in pages}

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
