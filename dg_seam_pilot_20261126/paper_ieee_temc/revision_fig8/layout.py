def setup():
    '''Typeset Fig. 8 by placing the original JPEG streams behind vector labels.'''
    import io
    import fitz
    from matplotlib.patches import Rectangle, FancyArrow

    # PDF layout in points, measured from the top left. Each view is a PDF
    # clipping window. The two C2 views refer to the same original photograph.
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
    def tag(x,y,text,color="#15223a",size=7.1):
        board.text(x,y,text,ha="center",va="center",fontsize=size,fontweight='bold',
                   color=color,linespacing=.98,bbox=dict(boxstyle="square,pad=.115",fc="white",ec="#707781",lw=.27))
    def point(x,y,dx,dy=0):
        board.add_patch(FancyArrow(x-dx,y-dy,dx,dy,width=1.28,head_width=4.6,
                                   head_length=5.3,facecolor="#ffdc42",edgecolor="black",
                                   linewidth=.60,length_includes_head=True,joinstyle="miter"))

    bench=photograph("exp_bench_c3.jpg",(1,.8,103.5,182.0),(149,52,782))
    photograph("exp_bench_c3.jpg",(111,.8,181,85.1),(158,1043,765))
    # Use the same C2 JPEG as in (a). Register the four visible corners of
    # its panel to a rectangle of nominal aspect ratio 240:120 in the PDF.
    # All coordinates here are for display only, not dimensional measurements.
    src_corners=((254.4,1055.5),(827.2,1051.3),(889.5,1394.5),(191.5,1392.0))
    dst_corners=((119.5,2.35),(283.5,2.35),(283.5,84.35),(119.5,84.35))
    rows=[]
    for (u,v),(x,y) in zip(src_corners,dst_corners):
        rows.extend([[u,v,1,0,0,0,-x*u,-x*v],[0,0,0,u,v,1,-y*u,-y*v]])
    projection=np.r_[np.linalg.solve(rows,np.ravel(dst_corners)),1.].reshape(3,3)
    def edge(u,v):
        x,y,w=projection @ [u,v,1]
        return x/w,y/w
    assert np.allclose([edge(*q) for q in src_corners],dst_corners)
    # PDF placement matrices are affine. Use overlapping local views of the
    # same Form XObject to approximate one projective mapping throughout (b).
    # Source and destination coordinates switch to bottom-left in PDF.
    def place_edge_coupon(document,form,height):
        flip=lambda h: np.array([[1,0,0],[0,-1,h],[0,0,1]],float)
        inv=np.linalg.inv(flip(H) @ projection @ flip(height))
        left,bottom,right,top=111,H-85.9,292,H-.8
        document.xref_set_key(form,"BBox",f"[{left} {bottom:.7f} {right} {top:.7f}]")
        document.xref_set_key(form,"Matrix","[1 0 0 1 0 0]")
        commands=[]
        def spans(a,b,n):
            t=np.linspace(a,b,n+1)
            return list(zip(t[:-1],t[1:]))
        for y0,y1 in spans(bottom,top,12):
            for x0,x1 in spans(left,right,10):
                mid=np.array([(x0+x1)/2,(y0+y1)/2])
                vec=inv @ [*mid,1]
                q=vec[:2]/vec[2]
                jac=(inv[:2,:2]-np.outer(q,inv[2,:2]))/vec[2]
                rot=np.linalg.inv(jac)
                shift=mid-rot@q
                cm=" ".join(f"{k:.9f}" for k in [*rot[:,0],*rot[:,1],*shift])
                commands.append(f"q {x0:.6f} {y0:.6f} {x1-x0+1.0:.6f} {y1-y0+1.0:.6f} re W n {cm} cm /fullpage Do Q")
        document.update_stream(form,"\n".join(commands).encode("ascii"))
    center=photograph("exp_coupon_c4.jpg",(111,97.7,181,85.1),(60,100,1560))
    ink,teal,rust,blue="#12233b","#005848","#872615","#183e81"
    caption(52.75,189.2,"(a) VNA bench with C2")
    tag(52.75,41.8,"Ceyear 3656D VNA",ink)
    tag(52.75,93.7,"EPS foam\n+ ferrites",blue,6.9)
    tag(52.75,176.5,"Al–CFRP (C2 edge straps)",rust,6.9)
    caption(201.5,91.6,"(b) C2 with edge straps")
    caption(201.5,189.2,"(c) C3 with center straps")
    photograph("exp_ferrites.jpg",(299,.8,202,55.5),(20,135,1960))
    tag(320.5,6.3,"SMA plugs",ink,7.0)
    tag(415.5,6.3,"13-mm bore (4 cores per cable)",blue,7.0)
    caption(400,62.3,"(d) Snap-on NiZn ferrite cores (2436-1330)")
    caption(410,189.2,"(e) Through transmission")
    # Arrowheads stop just short of the physical straps. No marks on wires.
    for px,py in [(510,1097),(506,1325)]: point(*edge(px,py),19)
    point(*center(774,395),17,9)
    point(*center(770,469),19)
    for y in (10.7,108.5):
        tag(147.5,y,"5052 Al",ink)
        tag(253.7,y,"3K T300 CFRP",ink)
    tag(201.5,78.5,"C2 straps (y = ±40 mm) + Ag paste",teal,7.0)
    tag(201.5,173.9,"C3 straps (y = 0, +10 mm) + Ag paste",teal,7.0)
    for px,py,port in [(195,300,"P1"),(1482,300,"P2"),(195,635,"P3"),(1482,635,"P4")]:
        tag(*center(px,py),port,"#7a3703")

    ax=fig.add_axes([325/W,(H-161.9)/H,167.5/W,90.8/H])
    for i in range(3):
        compare(ax,i,0,d,stagger=True)
    check,=ax.plot(f,d(ref["cal"][1,:,1,0]),color="#2e7856",lw=.9,ls="-.",label="Thru check (C2/C3)")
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
        for panel,(file,frame,window) in enumerate(views):
            page_no=pages[file]
            full=dest.show_pdf_page(fitz.Rect(frame),originals,page_no,clip=fitz.Rect(window),overlay=False)
            if panel==1:
                # Only the detail view is rectified. The bench remains as photographed.
                form=next(k for k,name,owner,rect in dest.get_xobjects() if owner==0 and name=="fzFrm1")
                assert any(k==full and parent==form and name=="fullpage"
                           for k,name,parent,rect in dest.get_xobjects())
                place_edge_coupon(layout,form,originals[page_no].rect.height)
        out=OUT_FIG/"fig10p_exp_setup_thru.pdf"
        layout.save(out,garbage=4,deflate=True,no_new_id=True)
    with fitz.open(out) as result:
        streams={result.xref_stream_raw(im[0]) for im in result[0].get_images()}
        assert streams=={(OUT_FIG/"photos"/file).read_bytes() for file in pages}

