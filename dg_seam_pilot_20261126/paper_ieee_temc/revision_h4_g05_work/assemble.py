"""Rebuild main_10page.tex from the reviewed front matter, sections and E7 metrics."""
from pathlib import Path
import csv, re,hashlib
W=Path(__file__).resolve().parent
P=W.parent
V=P.parents[1]/'E7_h4_g0p5_revision'
A=P/'revisions/pre_h4_g05_20261222'
def read(file): return file.read_text(encoding='utf8')
old=read(A/'main_10page.tex')
assert hashlib.sha256((A/'main_10page.tex').read_bytes()).hexdigest()=='71E103B0A42BB162BAA325AB57BDB70A1AEBFC736F9A60E482E2FC0718CE483F'.lower()
front=read(W/'front.tex')
s2=read(W/'section2.tex')
s3=read(W/'section3.tex')
end=read(W/'end.tex')
table=r"""\begin{table*}[!t]
\centering
\caption{Mean Absolute Errors Relative to the Two-Wire Measurements at 134 Frequencies From 30 to 300~MHz}
\label{tab:exp}
\renewcommand{\arraystretch}{1.12}
\setlength{\tabcolsep}{5.0pt}
\footnotesize
\begin{tabular*}{0.98\textwidth}{@{\extracolsep{\fill}}lrrrrrrrrrr@{}}
\toprule
& \multicolumn{4}{c}{C2 (edge straps)} & \multicolumn{4}{c}{C3 (center straps)} & \multicolumn{2}{c}{C2 minus C3}\\
\cmidrule(lr){2-5}\cmidrule(lr){6-9}\cmidrule(l){10-11}
& \multicolumn{2}{c}{NEXT} & \multicolumn{2}{c}{FEXT} & \multicolumn{2}{c}{NEXT} & \multicolumn{2}{c}{FEXT} & $\Delta$NEXT & $\Delta$FEXT\\
Model & dB & deg & dB & deg & dB & deg & dB & deg & dB & dB\\
\midrule
% DATA
\bottomrule
\end{tabular*}\\[2pt]
\parbox{0.98\textwidth}{\footnotesize All models use the forward through estimates of 0.434~$\Omega$ per strap for C2 and 0.827~$\Omega$ for C3. The last two columns give the mean absolute error in the edge-minus-center difference, computed at each frequency before averaging.}
\end{table*}"""
# The metric keys below retain the original edge and center recording IDs.
data={(r['model'],r['case'],r['channel']):r for r in csv.DictReader((V/'metrics.csv').open()) if r['band_MHz']=='30-300' and r['Rc']=='forward' and r['N']=='134'}
assert len(data)==45
rows=[]
for model,label in [('Seg','Seg-DG'),('sheet','Sheet impedance only'),('diag','Self-inductance only'),('intra','Intra-station coupling'),('TC','Full TC-DG-MTL')]:
 vals=[]
 for c in ['C3','C4','C3-C4']:
  for ch in ['NEXT','FEXT']:
   r=data[model,c,ch]
   vals+=[float(r['MAE_dB'])]
   if c!='C3-C4': vals+=[float(r['MAE_deg'])]
 rows.append(label+' & '+' & '.join(f'{q:.2f}' for q in vals)+r' \\')
table=table.replace('% DATA','\n'.join(rows))
end=end.replace('% EXP_TABLE',table)
head=old[:old.index(r'\title{')]
tail=old[old.rindex(r'\FloatBarrier'):]
tail=tail.replace(r'\bibliographystyle',r'\clearpage\IEEEtriggeratref{19}'+'\n'+r'\bibliographystyle').replace(r'\bibliography{references}',r'\bibliography{references_10page}')
head=head.replace(r'\begin{document}',r'\hypersetup{pdftitle={Modeling Crosstalk Across Metal--CFRP Fastener Seams With Transverse-Coupled Discrete-Ground Transmission Lines}}'+'\n'+r'\begin{document}')
out='\n\n'.join(z.strip() for z in (head,front,s2,s3,end,tail))+'\n'
assert out.count(r'\includegraphics')==9
for fig in re.findall(r'\\includegraphics.*?\{(figures/[^}]+)\}',out):
 assert (P/fig).is_file()
def cite(s):return set(','.join(re.findall(r'\\cite\{([^}]+)\}',s)).split(','))
bibliography=read(P/'references_10page.bib')
bibkeys=re.findall(r'(?m)^@\w+\{([^,]+),',bibliography)
assert len(bibkeys)==len(set(bibkeys))==35
assert cite(old)<=cite(out)==set(bibkeys),cite(out)^set(bibkeys)
for issue in ['3.9$~mm','Author Name','Placeholder','0.68-dB','without empirical adjustment','half the shift','wrong sign!']:
 assert issue not in out
(P/'main_10page.tex').write_text(out,encoding='utf8')
print('words',len(out.split()),'abstract',len(front.split(r'\begin{abstract}')[1].split(r'\end{abstract}')[0].split()),'keys',len(cite(out)))
print('\n'.join(rows))
