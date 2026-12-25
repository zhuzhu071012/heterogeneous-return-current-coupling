"""Export and check Fig. 4 from archived currents. Run from paper_ieee_temc."""
from pathlib import Path
import sys,shutil,json,csv
import numpy as np
import pymupdf as pdf
from matplotlib.quiver import Quiver
from matplotlib.transforms import Bbox
D=Path(__file__).resolve().parent
P=D.parent
sys.path.insert(0,str(P))
import export_10page_figures as g
b=P/'revisions/pre_fig4_arrows_20261225'
src=D/'Figure_sources/Fig04'
src.mkdir(exist_ok=True,parents=True)
dat=src/'Data'
shutil.copytree(b/'Figure_sources/Fig04/Data',dat,dirs_exist_ok=True)
panel=json.loads((dat/'panels.json').read_text(encoding='utf8'))
g.OUT=D
fn=g.base.plot_current_panel
args4=[]
def capture(ax,xe,ye,x,y,j,k,title,seams,**kw):
    args4.append((ax,xe,ye,x,y,j,k,title,seams))
    return fn(ax,xe,ye,x,y,j,k,title,seams,**kw)
g.base.plot_current_panel=capture
close=g.plt.close
g.plt.close=lambda *a,**kw: None
g.make_currents_2x2()
fig=args4[0][0].figure
fig.canvas.draw()
stats={}
for entry,(ax,xe,ye,x,y,j,k,title,seams) in zip(panel,args4,strict=True):
    name=entry['tag']
    entry['title']=title
    q=next(c for c in ax.collections if isinstance(c,Quiver))
    assert len(q.get_paths())==q.X.size
    # Compare the loaded complex fields to the distributed editable source tables.
    source=np.loadtxt(dat/(name+'.csv'),delimiter=',',skiprows=1)
    J=np.hypot(abs(j),abs(k))
    np.testing.assert_allclose(np.c_[j.real.ravel(),j.imag.ravel(),k.real.ravel(),k.imag.ravel(),J.ravel()],source[:,6:],atol=1e-14,equal_nan=True)
    ij=(np.searchsorted(xe,q.X,side='right')-1,np.searchsorted(ye,q.Y,side='right')-1)
    ph=np.angle(np.nansum(j[np.argmin(abs(x-55))]))
    uv=np.array([np.real(z[ij]*np.exp(-1j*ph)) for z in (j,k)])
    ratio=J[ij]/np.nanmax(J)
    assert np.min(ratio)>=.015
    np.testing.assert_allclose(np.array([q.U,q.V]),uv/np.linalg.norm(uv,axis=0)*(5.8+8*ratio**.35),atol=1e-12)
    wires=[Bbox.from_extents(*ax.transData.transform((16,y0-3.5)),*ax.transData.transform((224,y0+3.5))) for y0 in (-10,10)]
    gaps=[Bbox.from_extents(*ax.transData.transform((xl-.6,-60)),*ax.transData.transform((xr+.6,60))) for xl,xr,_ in seams]
    obstacles=wires+gaps+[t.get_window_extent().padded(1) for t in ax.texts]
    boxes=[]
    for path,pt in zip(q.get_paths(),q.get_offsets()):
        poly=q.get_transform().transform(path.vertices)+q.get_offset_transform().transform(pt)
        box=Bbox.from_extents(*poly.min(axis=0),*poly.max(axis=0)).padded(.45)
        assert all(ax.bbox.contains(*a) for a in (box.min,box.max))
        assert not any(box.overlaps(z) for z in obstacles+boxes),(name,pt,box)
        boxes.append(box)
    f=dat/(name+'_arrows.csv')
    old=len(f.read_text().splitlines())-1
    with f.open('w',newline='') as h:
        w=csv.writer(h);w.writerow(['x_mm','y_mm','U_display','V_display'])
        w.writerows(np.c_[q.X,q.Y,q.U,q.V])
    stats[name]=dict(previous_count=old,arrow_count=len(boxes),overlaps=0,panel_peak_Apm=float(np.nanmax(J)),min_drawn_fraction=float(ratio.min()))
close(fig)
(dat/'panels.json').write_text(json.dumps(panel,indent=2),encoding='utf8')
file='fig10p_currents_2x2.pdf'
shutil.copy2(D/file,src/'Fig04.pdf')
with pdf.open(src/'Fig04.pdf') as doc,pdf.open(b/'figures'/file) as old:
    def rasters(page):return [entry['digest'] for entry in page.get_image_info(hashes=True)]
    assert doc[0].rect==old[0].rect
    assert len(rasters(doc[0]))==5 and rasters(doc[0])==rasters(old[0])
    doc[0].get_pixmap(dpi=215).save(src/'Fig04.png')
print(stats)
(D/'checks.json').write_text(json.dumps(stats,indent=2))
# Use isolated output folders for the existing Origin and Visio build tools.
tools=D/'build/tools'
tools.mkdir(exist_ok=True,parents=True)
for name in ['template.vsdx','make_origin.py','make_visio.py','verify_visio.py']:
    shutil.copy2(P/'revision_fig8/editable_build'/name,tools/name)
# Keep the new white legend glyph on its opaque legend background in Visio.
v=tools/'make_visio.py'
v.write_text(v.read_text(encoding='utf8').replace("or no==4","or (no==4 and r.height>10)"),encoding='utf8')

