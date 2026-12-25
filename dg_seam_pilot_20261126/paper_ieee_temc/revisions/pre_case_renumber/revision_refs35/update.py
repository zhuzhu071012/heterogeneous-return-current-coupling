"""Rebuild the literature revision from a frozen copy of the 24-reference manuscript."""
from pathlib import Path
import re,hashlib,shutil,subprocess,sys
W=Path(__file__).resolve().parent
P=W.parent
B=P/'revisions/pre_refs35'
F=P/'revision_h4_g05_work'
A=B/F.name
read=lambda f:f.read_text(encoding='utf8')
def keys(s):return re.findall(r'(?m)^@\w+\{([^,]+),',s)
def cites(s):return set(','.join(re.findall(r'\\cite\{([^}]+)\}',s)).split(','))
def swap(s,a,b):
    assert s.count(a)==1, a
    return s.replace(a,b)
def para(s,start,new):
    line,=[x for x in s.splitlines() if x.startswith(start)]
    return swap(s,line,new)
for line in read(B/'sha256.txt').splitlines():
    h,path=line.split('  ',1)
    assert hashlib.sha256((B/path).read_bytes()).hexdigest()==h
for name in ['front.tex','section2.tex','section3.tex','end.tex']:
    if not (A/name).exists():shutil.copy2(F/name,A/name)
old=read(B/'main_10page.tex')
b=read(B/'references_10page.bib')
extra=read(W/'added.bib')
assert len(keys(b))==24 and len(keys(extra))==11
assert len(set(keys(b+extra)))==35
assert len(set(re.findall(r'doi=\{(.+?)\}',extra.lower())))==11
b=b.rstrip()+'\n\n'+extra.strip()+'\n'
for name,abbr in [
('IEEE Transactions on Electromagnetic Compatibility','IEEE Trans. Electromagn. Compat.'),
('IEEE Transactions on Antennas and Propagation','IEEE Trans. Antennas Propag.'),
('IBM Journal of Research and Development','IBM J. Res. Dev.'),
('Bulletin of the Bureau of Standards','Bull. Bur. Stand.'),
('Bell System Technical Journal','Bell Syst. Tech. J.'),
('Proceedings of the 46th IEEE Electronic Components and Technology Conference (ECTC)','Proc. 46th IEEE Electron. Compon. Technol. Conf. (ECTC)'),
('Proceedings of the IEEE International Symposium on Electromagnetic Compatibility (EMC)','Proc. IEEE Int. Symp. Electromagn. Compat. (EMC)')]:
    b=b.replace(name,abbr)
b=b.replace('pages={1142}', 'note={Art. no. 1142}').replace('pages={2625--2652},','pages={2625--2652},\n  month=dec,')
f=read(A/'front.tex')
f=para(f,'The return path depends',r'''The return path depends on panel conductivity \cite{rotgerink2021,sarto2008,holloway2005,alachkar2020} and on the connections at each joint \cite{plaza2021,laudani2021,monferran2020p2}. In tests on paired traces, CM crosstalk varied more across measurement methods over CFRP than over copper \cite{rotgerink2020compare}. A split in the reference plane also interrupts the path directly beneath a trace \cite{liaw1996,wu2013}. Kim \emph{et al.} measured the resulting change in crosstalk between traces \cite{kim2005split}. Ye \emph{et al.} modeled coupling between a stripline and a slot \cite{ye2020}. On a fastened panel, the return current must reach a conducting bridge to cross the gap.''')
f=para(f,'A surface method of moments',r'''A surface method of moments (MoM) with Rao--Wilton--Glisson (RWG) basis functions \cite{rao1982rwg} and a surface impedance boundary condition \cite{senior1995ibc,feko2020manual} resolves both current directions. Surface and volume formulations of the partial element equivalent circuit (PEEC) method \cite{ruehli1972peec,ruehli2017book} have been used to analyze return networks in composite aircraft \cite{bandinelli2015,yang2021return}. Other approaches combine PEEC and transmission lines in different regions \cite{wollenberg1999,du2025}, couple generalized MTL equations to a mixed-potential integral equation (GMTL--MPIE) \cite{wang2018,wang2019}, or derive equivalent MTL parameters from integral equations for the harness and nearby plane \cite{ouyang2020harness}.''')
f=para(f,'Section~II derives',r'''Section~II derives the model. Section~III uses four-wire MoM simulations to separate the effects of transverse paths and mutual inductance. Section~IV compares five models with two-wire measurements for two strap arrangements.''')
s=read(A/'section2.tex')
s=swap(s,r'by the loaded drive voltage \cite{rotgerink2021}',r'by the loaded drive voltage \cite{rotgerink2021,rotgerink2019rules}')
s=swap(s,r'Under single-mode excitation with matched loads',r'In mixed-mode notation \cite{bockelman1995mixed}, for single-mode excitation and matched loads')
g=read(A/'section3.tex')
g=swap(g,r'In Fig.~\ref{fig:aniso}(a), the FEKO comparison uses isotropic CFRP conductivities of 2, 16.5, and 40~kS/m.',r'Conductivity in unidirectional CFRP depends on fiber orientation \cite{khan2019conductivity}. Figure~\ref{fig:aniso}(a) compares FEKO and TC-DG-MTL for isotropic sheets at 2, 16.5, and 40~kS/m.')
e=read(A/'end.tex')
e=swap(e,'We abraded the CFRP under the straps and connector flanges to expose the fibers and applied conductive silver paste.',r'Surface preparation and contact material affect CFRP contact resistance \cite{scholle2021contacts}. We exposed the fibers by abrasion and applied conductive silver paste under the straps and CFRP-side connector flanges.')
e=para(e,'We drove P1',r'''A Ceyear 3656D two-port vector network analyzer (VNA) drove P1. We moved the receiver between P2, P3, and P4, with $50\,\Omega$ loads on both unused ports \cite{ren2025cables}. The recorded $S_{21}$ then gives the four-port $S_{21}$ (through), $S_{31}$ (NEXT), or $S_{41}$ (FEXT). We compare these single-ended scattering parameters here. Section~III uses loaded voltage ratios \eqref{eq:xt_cm} and \eqref{eq:xt_dm}.''')
e=swap(e,'Five snap-on NiZn ferrites with 13-mm inner diameter were placed near each cable connector to reduce return current through the coaxial shields. The residual shield current was not measured.',r'To reduce shield currents, we placed four snap-on NiZn ferrite cores (2436-1330, 13-mm bore) near the SMA plug on each cable [Fig.~\ref{fig:exp_setup}(d)]. Ferrite attenuation depends on frequency \cite{urabe2006ferrite}. We did not measure the residual shield current.')
e=swap(e,r'The estimate can include flange losses and shield effects. Isolating the contact resistance would require a separate measurement \cite{plaza2021}.',r'The estimate can include current spreading in CFRP \cite{malik2025contact}, flange losses, and shield effects. Isolating the interface resistance requires a separate measurement \cite{plaza2021}.')
e=para(e,'We measured C1 in the afternoon',r'''We measured C1 in the afternoon and C3 and C4 that evening. Both sessions used short--open--load--thru calibration with adapter delay correction and no isolation step. The thru checks stayed within 0.024~dB of unity. From 10 to 300~MHz, the two-port ratio $S_{21}/S_{12}$ stayed within 0.26~dB and $0.39^\circ$ of unity in all coupon sweeps.''')
e=para(e,'For C3 and C4 we compare models',r'''We use the first C3 and C4 crosstalk sweeps for comparison. Repeat sweeps on the same assemblies gave mean absolute differences of 0.05--0.11~dB and $0.17^\circ$--$0.30^\circ$ for NEXT and FEXT. These differences describe short-term repeatability within each assembly.''')
e=para(e,'Preliminary comparisons with C1',r'''We checked the wire height after preliminary C1 comparisons and used the measured height throughout. C1 thus serves as a fixture check. The model uses 48 strips, 20 stations, 5-mm-wide bridges from $x=119.75$ to 120.25~mm for C3 and C4, and isotropic conductivities of 20~MS/m for aluminum and 16.5~kS/m for CFRP. We neglect wire loss. Each SMA launch has a 5-mm equipotential flange tap and a 1.227-nH series pin inductance (pin radius 0.635~mm).''')
e=para(e,'The self-inductance approximation gives',r'''With self-inductance alone, the mean absolute errors in the NEXT and FEXT differences fall to 0.57 and 0.20~dB. At 300~MHz, however, the C3 NEXT phase error rises from $19.93^\circ$ to $23.50^\circ$. The full model's C4 NEXT phase error is $20.73^\circ$. Because the estimated strap resistances differ, the test cannot isolate the effect of strap position.''')
e=swap(e,'\\caption{Two-wire experiment. (a) Edge straps (C3) on the foam-supported fixture. (b) Center straps (C4) and physical ports P1--P4. (c) Ferrites on the coaxial cables. (d) Through transmission for the three assemblies and the calibration thru check for the C3/C4 session. Symbols show every tenth measured point, and the three corresponding lines show TC-DG-MTL.}','\\caption{Two-wire measurements. (a) Test bench. (b) Perspective-corrected C3 detail from (a). (c) C4 and ports P1--P4. Arrows mark the straps. (d) Four ferrite cores per cable. (e) Through transmission. Open symbols show selected measurements. Lines show TC-DG-MTL for C1, C3, and C4 and the calibration check.}')
e=swap(e,'Figure~\\ref{fig:exp_setup} shows the two-wire fixture used to compare strap positions on a single seam.','Figure~\\ref{fig:exp_setup}(a)--(c) shows the test bench and the two strap arrangements on a single seam.')
e=swap(e,'A Ceyear 3656D two-port vector network analyzer (VNA) drove P1.','A Ceyear 3656D two-port vector network analyzer (VNA) drove port P1 in Fig.~\\ref{fig:exp_setup}(c).')
e=swap(e,'Symbols mark every tenth measured point.','Open symbols show every 25th measurement.')
gen=read(A/'assemble.py')
gen=swap(gen,r'\IEEEtriggeratref{13}',r'\clearpage\IEEEtriggeratref{19}')
gen=swap(gen,'assert cite(out)==cite(old),cite(out)^cite(old)',r'''bibliography=read(P/'references_10page.bib')
bibkeys=re.findall(r'(?m)^@\w+\{([^,]+),',bibliography)
assert len(bibkeys)==len(set(bibkeys))==35
assert cite(old)<=cite(out)==set(bibkeys),cite(out)^set(bibkeys)''')
for name,data in [('front.tex',f),('section2.tex',s),('section3.tex',g),('end.tex',e),('assemble.py',gen)]:
    (F/name).write_text(data,encoding='utf8')
(P/'references_10page.bib').write_text(b,encoding='utf8')
subprocess.run([sys.executable,'-B',str(F/'assemble.py')],cwd=P,check=True)
out=read(P/'main_10page.tex')
assert cites(out)-cites(old)==set(keys(extra))
assert all(out.split(a)[1].split(z)[0]==old.split(a)[1].split(z)[0] for a,z in [(r'\begin{abstract}',r'\end{abstract}'),(r'\section{Conclusion}',r'\FloatBarrier')])
for env in ['equation','align','table','figure','theorem','proof']:
    pat=r'(?s)\\begin\{'+env+r'\*?\}.*?\\end\{'+env+r'\*?\}'
    assert re.findall(pat,old)==re.findall(pat,out),env
print('35 cited items, 11 additions. Abstract, conclusion, figures, tables and displayed equations unchanged.')
