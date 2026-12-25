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

