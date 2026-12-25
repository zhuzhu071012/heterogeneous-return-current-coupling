from pathlib import Path
import re,shutil,fitz
B=Path("revisions/pre_fig9_noSeg")
D=Path("revision_fig8/editable_build")
def old(n):
 return (B/n).read_text(encoding='utf-8-sig')
def put(n,s):
 Path(n).write_text(s,encoding="utf8")
def rep(s,a,b):
 assert s.count(a)==1,(a,s.count(a))
 return s.replace(a,b)
exp=old("export_exp_figures.py")
exp=rep(exp,"def tag(x,y,text):",'def tag(x,y,text,color="#15223a",size=7.1):')
exp=rep(exp,'fontsize=7.2,fontweight=', 'fontsize=size,fontweight=')
exp=rep(exp,'color="black",bbox=dict(boxstyle="square,pad=.11",fc="white",ec="#333333",lw=.32)','color=color,linespacing=.98,bbox=dict(boxstyle="square,pad=.115",fc="white",ec="#707781",lw=.27)')
a=exp.index('    caption(52.75,189.2')
b=exp.index('    # Arrowheads',a)
exp=exp[:a]+r'''    ink,teal,rust,blue="#12233b","#005848","#872615","#183e81"
    caption(52.75,189.2,"(a) VNA bench with C3")
    tag(52.75,41.8,"Ceyear 3656D VNA",ink)
    tag(52.75,93.7,"EPS foam\n+ ferrites",blue,6.9)
    tag(52.75,176.5,"Al–CFRP (C3 edge straps)",rust,6.9)
    caption(201.5,91.6,"(b) C3 with edge straps")
    caption(201.5,189.2,"(c) C4 with center straps")
    photograph("exp_ferrites.jpg",(299,.8,202,55.5),(20,135,1960))
    tag(320.5,6.3,"SMA plugs",ink,7.0)
    tag(415.5,6.3,"13-mm bore (4 cores per cable)",blue,7.0)
    caption(400,62.3,"(d) Snap-on NiZn ferrite cores (2436-1330)")
    caption(410,189.2,"(e) Through transmission")
''' +exp[b:]
a=exp.index('    tag(*edge(312,1100)')
b=exp.index('    ax=fig.add_axes([325',a)
exp=exp[:a]+'''    for y in (10.7,108.5):
        tag(147.5,y,"5052 Al",ink)
        tag(253.7,y,"3K T300 CFRP",ink)
    tag(201.5,78.5,"C3 straps (y = ±40 mm) + Ag paste",teal,7.0)
    tag(201.5,173.9,"C4 straps (y = 0, +10 mm) + Ag paste",teal,7.0)
    for px,py,port in [(195,300,"P1"),(1482,300,"P2"),(195,635,"P3"),(1482,635,"P4")]:
        tag(*center(px,py),port,"#7a3703")

'''+exp[b:]
exp=rep(exp,'{name}, edge minus center','{name} difference')
exp=rep(exp,'("Seg","Seg-DG","#8d4869","--"),','')
exp=rep(exp,'("TC","Full TC","#006c9c","-")','("TC","TC-DG-MTL","#006c9c","-")')
exp=rep(exp,'c.set_ylim(-6.7,12.8)','c.set_ylim(-6.7,8.25)')
exp=rep(exp,'c.set_yticks([-6,-3,0,3,6,9,12])','c.set_yticks([-6,-4,-2,0,2,4,6,8])')
exp=rep(exp,'''fig.legend(hh,ll,bbox_to_anchor=(.823,1),loc="upper center",frameon=False,ncol=2,
               columnspacing=1.15,handletextpad=.42,handlelength=2,borderpad=0)''','''fig.legend(hh,ll,bbox_to_anchor=(.832,.999),loc="upper center",frameon=False,ncol=3,
               columnspacing=.76,handletextpad=.32,handlelength=1.85,borderpad=0,
               title="Magnitude difference     C3 (edge) minus C4 (center)",title_fontsize=7.8)''')
put("export_exp_figures.py",exp)
put("revision_fig8/layout.py",exp[exp.index("def setup():"):exp.index("def validation():")])
cap=old(D/'capture.py')
cap=rep(cap,"return ['Seg-DG','Self only','Full TC-DG-MTL','Measured']","return ['Self only','Full TC-DG-MTL','Measured']")
cap=rep(cap,"for i,path in enumerate(files,1):","selected={int(n) for n in sys.argv[1:]} or set(range(1,10))\nif 9 in selected:selected.add(8)\nfor i,path in enumerate(files,1):\n if i not in selected:continue")
cap=rep(cap,"results={}\nfor num in [3,4,5,6,7,8,9]:","results=json.loads((work/'replot.json').read_text()) if (work/'replot.json').exists() else {}\nfor num in [3,4,5,6,7,8,9]:\n if num not in selected:continue")
cap=rep(cap,"results[num]=compare(num)","results[str(num)]=compare(num)\n assert results[str(num)]")
put(D/'capture.py',cap)
for fn in ['main_10page.tex','revision_h4_g05_work/end.tex']:
 t=old(fn)
 t=rep(t,'(c), (f) Edge minus center magnitude in decibels. Positive values indicate more coupling with edge straps.',r'(c), (f) Magnitude difference in decibels (C3 minus C4). Positive values mean stronger coupling in C3.')
 t=rep(t,'All seam models use the same resistance estimates for a given assembly.', 'Both models use the same resistance estimate for each assembly.')
 t=rep(t,r'\subsection{Crosstalk and the Change With Strap Position}',r'\subsection{Crosstalk in the Two Assemblies}')
 a=t.index('For $H=S_{31}$ or $S_{41}$ the edge-minus-center difference')
 b=t.index('\n\n',a)
 t=t[:a]+r'''Figures~\ref{fig:exp_val}(c) and (f) show the C3 minus C4 magnitude difference, $\Delta H=20\log_{10}|H_{\mathrm{C3}}/H_{\mathrm{C4}}|$ for $H=S_{31}$ or $S_{41}$. The measured coupling is weaker in C3 at low frequencies and stronger in C3 above the crossing. Log-frequency interpolation gives crossings of 7.71~MHz for NEXT and 9.78~MHz for FEXT. The full model gives 7.05 and 7.41~MHz, respectively. From 30 to 300~MHz, the measured mean differences are $+5.46$~dB for NEXT ($+5.40$~dB on the repeat) and $+4.99$~dB for FEXT. The full model gives $+6.48$ and $+6.40$~dB, respectively, and overestimates both differences throughout this band.'''+t[b:]
 put(fn,t)
for n in ['figures/fig10p_exp_setup_thru.pdf','Figure_sources/Fig08/Fig08.pdf','Figure_sources/Fig08/Fig08.vsdx','Figure_sources/Fig08/Fig08.png']:
 if not (B/n).exists():
  (B/n).parent.mkdir(exist_ok=True,parents=True)
  shutil.copy2(n,B/n)
print('Sources updated')

