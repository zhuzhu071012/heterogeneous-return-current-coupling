
# Improve type sizes and avoid stacking three wide floats on one page.
for i,t in enumerate(v):
 if 'includegraphics' in t:
  import re
  w=next(q for name,q in [('fig1_',0.84),('fig2_',0.88),('master_',0.94),('currents_',0.88),('causal_',0.96),('anisotropy_',0.82),('power_app',0.94)] if name in t)
  v[i]=re.sub(r'width=0\.\d+',f'width={w}',t)
v[245]=r"""\textbf{TC-DG-MTL} & Analytical MTL & Same-plate $\mathbf L_y$ \\"""
v[239]=r"""\textbf{Method} & \textbf{Along the line} & \textbf{Return network} \\"""
v[241]=r"""Seg-DG (adapted from \cite{rotgerink2021}) & Analytical MTL & End ties \\"""
v[242]=r"""Surface PEEC \cite{bandinelli2015,ye2020} & Global $\mathbf L_x,\mathbf P$ & Global $\mathbf L_y$ \\"""
v[243]=r"""PEEC--TL \cite{wollenberg1999,du2025} & TL in uniform bays & PEEC at junctions \\"""
v[244]=r"""GMTL--MPIE \cite{wang2018,wang2019} & Generalized MTL & Surface MPIE \\"""
sub(237,'llll','lll')
sub(251,r'In Table~\ref{tab:operators}, $n$ denotes the dense PEEC system dimension. Domain-partitioned',r'As summarized in Table~\ref{tab:operators}, domain-partitioned')
v[285]=r"""    \caption{Crosstalk against FEKO Mesh-1. (a), (d) CM NEXT magnitude and phase on S1 for four models. Table~\ref{tab:acc} includes the intra-station control. (b) CM NEXT on S2. (c), (f) CM NEXT magnitude and phase on M3 through 500~MHz. Shading marks frequencies above 300~MHz. (e) DM NEXT on M1.}"""
v[341:342]=[r"""\textbf{Solver} & \textbf{Nodes / Br.} & \textbf{Static / Nodal} & \textbf{Setup} & \textbf{Time / freq.} \\"""] 
v[348]=r"""\midrule
\textbf{Length} & \textbf{Nodes} & \textbf{Static} & \textbf{Setup} & \textbf{Time / freq.} \\"""
for i in range(349,353):
 v[i]=v[i].replace(r'PEEC / \textbf{TC-DG} ($',r'$').replace(r'~m)$^*$',r'~m$^*$')
for i,name in [(343,'Mesh-1'),(344,'Mesh-2'),(345,'PEEC'),(346,'TC full'),(347,'TC block')]:
 v[i]=name+' &'+v[i].split('&',1)[1]
sub(356,r'$^\dagger$FEKO times',r'FEKO times')
sub(356,'The first three Python rows use 100~MHz.',r'The upper block uses 0.24~m ($N_g=48$ and 100~MHz for Python, four ranks for Mesh-2).')
for i,name in [(372,'R0, PEEC'),(373,r'R1$_{\rm gap}$, interplate cut'),(374,r'R1, local $\mathbf C$'),(375,r'R2, local $\mathbf C,\mathbf L_x$'),(376,r'\textbf{R3, analytical MTL}'),(378,r'R4a, same bank'),(379,r'R4b, intra-station'),(380,r'R4c, diagonal')]:
 v[i]=name+' &'+v[i].split('&',1)[1].replace('~dB','').replace(r'^\circ','')
v[370]=r"""\textbf{Stage (S1 / S2)} & \textbf{R0 (dB)} & \textbf{Max (dB)} & \textbf{R0 (deg)} & \textbf{MoM (dB)} \\"""
sub(384,'Column 3 includes both ends.',r'Column 3 gives the maximum against R0 over both ends. MoM uses Mesh-1.')
sub(329,r'On M1 the DM',r'On M1 the differential-mode (DM)')
sub(329,'Across S1, S2, and M1--M3 the mean CM NEXT/FEXT','Across S1, S2, and M1--M3 the mean CM near- and far-end (NEXT/FEXT)')
sub(394,'230400','230,400')
sub(394,'2304','2,304')
sub(187,'Galerkin testing',r'Approximating the averaged potential on each strip by its nodal voltage, Galerkin testing')
sub(151,r'Independently verified against',r'In a comparison with')
sub(151,'relative Frobenius norm','in relative Frobenius norm')
sub(146,r'excluding nonzero lossless resonances $\gamma_i\ell_m\in j\pi\mathbb{Z}\setminus\{0\}$',r'excluding nonzero lossless resonances $\gamma_i\ell_m=jn\pi$ for nonzero integer $n$')

sub(215,r'or DM',r'or differential-mode (DM)')
sub(329,r'On M1 the differential-mode (DM)',r'On M1 the DM')
sub(223,'symmetric and',r'symmetric and')
v[438]=r"""{\def\IEEEbibitemsep{1pt plus 0.2pt}\selectfont"""

v[98]=r"""The longitudinal model replaces ground cylinders by coplanar strips and uses sheet impedance along the local material axis. Piecewise-uniform spans connect the different panel and seam cross sections (Table~\ref{tab:dg_upgrade})."""
v[110]=r"""\textbf{Element} & \textbf{DG-MTL \cite{rotgerink2021}} & \textbf{TC-DG-MTL} \\"""
v[112]=r"""Ground & Cylinders, $z=-t_g/2$ & Strips, $z=0$ \\"""
v[113]=r"""External parameters & Wire logs \eqref{eq:dg_lii}--\eqref{eq:dg_lij} & Strip GMD \eqref{eq:Lx} \\"""
v[114]=r"""Internal impedance & Cylinder \eqref{eq:dg_zcyl} & Sheet \eqref{eq:Zs} \\"""
v[115]=r"""Propagation & Uniform line & Nodal spans \eqref{eq:Am}--\eqref{eq:Bm} \\"""
v[266]=r"""\textbf{Item} & \textbf{Baseline} & \textbf{Variation} \\"""
v[268]=r"""Plate & $240\times120\times1.5$~mm$^3$ & 2-mm gap, 5-mm bridges \\"""
v[269]=r"""Wires & $r_w=0.55$~mm, $h=4$~mm & $h=8$~mm \\"""
v[270]=r"""Ports & $50\,\Omega$, 5-mm taps & $200\,\Omega$ \\"""
v[271]=r"""Grid & $N_g=48$, $M=20$ (S1--S3) & $M=22$ (M1), 23 (M2--M4) \\"""
v[272]=r"""Al / CFRP & 24~MS/m / 16.5~kS/m & CFRP 2 or 40~kS/m \\"""
v[273]=r"""Bridge & 6061-T6 Al & $R_c=50,500$~m$\Omega$ DC \\"""
v[254]=v[254].replace('No port data',r'The conductors extend from $x=20$ to 220~mm at $y=\{\pm11.1,\pm8.9\}$~mm. Each 5-mm tap is centered under its pair ($y=\pm10$~mm). No port data')
v[299]=r"""\textbf{Case and sample count} & \textbf{Model} & \textbf{Mean NEXT} & \textbf{Mean FEXT} & \textbf{Max (N/F)} & \textbf{Mean NEXT phase} \\"""
v[301]=r"""\multirow{6}{*}{S1 (22, CM)}"""
for i,label in [(309,'S1, S2, M1--M3 (110, CM)'),(310,'S2 (22, CM)'),(311,'Continuous (10, CM)'),(313,r'Perturbations (95, CM)$^\dagger$'),(314,r'Perturbations (95, DM)$^\dagger$'),(318,'M2 / M4 (11 each, CM)'),(319,r'Power--CAN $H_{\rm oc}$ (62)'),(320,r'Power--CAN loaded XT (62)')]:
 v[i]=label+' &'+v[i].split('&',1)[1]
for i in range(301,321):
 v[i]=v[i].replace('Seg-DG / '+r'\textbf{TC-DG-MTL}',r'Seg-DG / \textbf{TC}').replace(r' ($N_g=48$, $L_{\mathrm{tot}}=0.24$~m)','').replace(r' ($N_g=48$, $M=20$)','')
v[322]=r"""\multicolumn{6}{@{}l@{}}{\scriptsize All rows use Mesh-1 through 300~MHz. Maxima include both ends. The last three rows show TC phase only.}\\"""
v[323]=r"""\multicolumn{6}{@{}l@{}}{\scriptsize $^*$The intra-station model retains $1/M$ of the inductance entries. TC denotes full TC-DG-MTL.}\\"""
v[324]=r"""\multicolumn{6}{@{}l@{}}{\scriptsize $^\dagger$Seven variations cover two $R_c$ values, S3, $h$, $R_L$, and two CFRP conductivities (Table~\ref{tab:geom}).}"""
v[291]=r"""\caption{Absolute Magnitude and Phase Errors Against FEKO at Matched Frequencies}"""
v[215]=v[215].replace(r'Loaded port-voltage',r'For a pair with ordered voltages $v_1,v_2$, define $v_c=(v_1+v_2)/2$ and $v_d=v_2-v_1$. Loaded port-voltage')
v[397]=v[397].replace('The widest window still omits transverse paths.','The widest window still omits transverse paths.')
v[394]=v[394].replace('In R4a--c', '\n'+'\n'.join(v[360:386])+'\n\nIn R4a--c')
assert 'tab:topdown' in ''.join(v[360:386]) and 'end{table}' in ''.join(v[360:386])
for i in range(360,386):v[i]=''
v[397]='\n'.join(v[399:405])+'\n'+v[397]
assert 'end{figure*}' in ''.join(v[399:405])
for i in range(399,405):v[i]=''

v[151]=v[151].split('In a comparison with')[0]+r""" We checked the terminal matrix against a state-transition matrix exponential for a 52-conductor CFRP section. At eight frequencies from 1~Hz to 300~MHz and lengths of 2, 12, and 99~mm, the largest relative Frobenius discrepancy was $9.76\times10^{-14}$. Assembling all spans gives $\mathbf Y_{x,n}(\omega)$."""
sub(397,'The widest window still omits transverse paths.',r"""For a direct check we held the 99-mm seam grid fixed and divided each outer wire span into 10, 20, and 40 equal sections. These grids cover all 1438~mm with 38, 58, and 98 stations. Relative to the 20-station window, the largest NEXT/FEXT changes are 0.0062/0.0063~dB and $0.0039^\circ/0.0014^\circ$ at 10~MHz.""")
sub(397,'The separate length study',r'The separate length study')

sub(397,'and $0.045^\\circ$',r'and $0.045^\circ$')
sub(254,'Each 5-mm tap',r'Each 5-mm tap')
sub(210,'Each of the four wire-pair ends',r'For wire separation $s$, each of the four wire-pair ends')
sub(210,'width-weighted conductance','width-weighted admittance')
sub(210,'Summing all nodal operators enforces KCL everywhere:',r'For tap width $w_t$, the branch to strip $k$ has admittance $(w_k/w_t)/(j\omega L_{\rm gnd})$ on these edge-aligned grids. Nodal assembly gives')
sub(226,r'Indeed, for $\xi=',r'For skin depth $\delta_\alpha=\sqrt{2/(\omega\mu_0\sigma_\alpha)}$ and $\xi=')
sub(226,r'This frequency-wise result makes no claim about broadband causality.',r'This result concerns real frequencies only.')
sub(394,'mean absolute NEXT changes',r'mean absolute NEXT changes')
sub(394,'R3 uses analytical MTL spans.',r'R3 uses analytical MTL spans, changing NEXT and FEXT by less than 0.024~dB from R2.')

sub(329,r'\mathbf I_y^H\mathbf L\mathbf I_y/|I_{\mathrm{drv},c}|^2',r'\mathbf I_y^H\mathbf L\mathbf I_y/|i_1+i_2|^2')
sub(396,r'The smallest sampled eigenvalue of the Hermitian part of the nodal admittance is within $4\times10^{-14}$~S of zero at its most negative.',r'The minimum eigenvalue of the Hermitian part of the nodal admittance is $-3.31\times10^{-14}$~S at 1~MHz and positive at 10, 100 and 300~MHz.')


sub(428,'Sixty-two FEKO MoM solves',r'Sixty-two FEKO MoM frequency samples')
sub(428,'a full reactive CISPR-25 LISN network is not modeled',r'purely resistive in this study')
sub(428,'Each CAN leg',r'Each CAN leg')
sub(428,r'Each CAN leg terminates via $60\,\Omega$ to chassis center-tap node $N$',r'Each CAN leg terminates via $60\,\Omega$ to the local chassis center-tap node $N$')
sub(430,'the mean near-end',r'the mean near-end')
sub(394,r'0.047/0.078~dB.',r'0.047/0.078~dB with phase changes of $0.08^\circ/0.27^\circ$.')
sub(394,'The short-range approximation','The intra-station approximation')
sub(171,'For S1 a parallel-face',r'For the edge-bridged geometry in Section~III a parallel-face')
sub(397,'The timing ratio of 525 applies only',r'The timing ratio of 525 applies only')
# Retain the original reference style and identify the checked sources.
bib=(D/'backup/references.bib').read_text(encoding='utf-8-sig')
for tag,doi in [('monferran2020p2','10.1109/TEMC.2019.2923109'),('du2025','10.1109/TEMC.2024.3501369'),('wang2018','10.1109/TEMC.2017.2756899'),('wang2019','10.1109/TEMC.2018.2806320')]:
 start=bib.index('@ARTICLE{'+tag+',')
 i=bib.index('\n',start)
 if tag=='du2025':
  j=bib.index('\n}',start)
  bib=bib[:i]+bib[i:j].replace('Du, Ya-Ping','Du, Yaping')+bib[j:]
 bib=bib[:i]+'\n  doi={'+doi+'},'+bib[i:]
(P/'references.bib').write_text(bib,encoding='utf-8')

sub(430,'In a TC-DG-MTL truncation check relative to 60 odd harmonics,','In a separate TC-DG-MTL truncation check over 0--120~ns relative to 60 odd harmonics,')
sub(430,'It does not test vehicle immunity or provide independent time-domain validation.','')
sub(430,'This comparison assesses the specified linear network and periodic excitation.',r'The comparison tests periodic reconstruction under the assumed loads.')
sub(430,'The sampling emphasizes the switching harmonics.',r'The sampling emphasizes switching harmonics.')
sub(397,r'0.0062/0.0063~dB',r'0.0062/0.0063~dB')
sub(254,r'Each 5-mm tap',r'Each 5-mm tap')
sub(151,r'largest relative Frobenius discrepancy',r'largest relative Frobenius discrepancy')
v[127]=r"""Here $\overline{\ln R}_{ij}$ is the average over the two conductor widths, using a point at the center of each overhead wire for mutual terms. On a strip, $\overline{\ln R}_{kk}=\ln w_k-3/2$. For different strips the integrand is $\ln|y-y'|$. For a wire at $(y_i,h_i)$ and a strip, it is $\tfrac12\ln[(y-y_i)^2+h_i^2]$. We evaluate the averages in closed form \cite{rosa1908gmd}. For a change of auxiliary reference,"""+' '+v[127].split('For a change of auxiliary reference, ')[1]
sub(127,'using a point at the center of each overhead wire for mutual terms.',r'using a point at the center of each overhead wire for mutual terms and $\ln r_w$ for wire self terms.')
sub(187,'Approximating the averaged potential on each strip by its nodal voltage, Galerkin testing',r'We approximate each strip potential by its nodal voltage. Galerkin testing')
sub(394,'the two rows immediately bordering the seam','the two rows immediately bordering the seam')
v[438]=r"""{\def\IEEEbibitemsep{1pt plus 0.2pt}\selectfont"""

# Queue the last two plots together before the case discussion.
assert 'fig:aniso' in ''.join(v[409:415]) and 'fig:power_app' in ''.join(v[420:426])
v[406]='\n'.join(v[409:415]+v[420:426])+'\n'+v[406]
for i in list(range(409,415))+list(range(420,426)):v[i]=''
sub(428,'($x=20$~mm; purely resistive in this study)','($x=20$~mm)')
sub(396,'at 10, 100 and 300~MHz.',r'at 10, 100, and 300~MHz.')
sub(397,'For the 0.24-m panel','\nFor the 0.24-m panel')
sub(397,'The 100-MHz medians of five warm runs','The single-thread 100-MHz medians of five warm runs')

