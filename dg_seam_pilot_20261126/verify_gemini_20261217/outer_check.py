from pathlib import Path
import sys,os,csv
D=Path(__file__).resolve().parent
C=D.parent/'campaign_1p5mm_al6061'
sys.path.insert(0,str(C))
import run_same_length_benchmark as bench
import recompute_all_unified_sk3 as rec
import numpy as np
from scipy.linalg import expm,solve,norm
m=rec.UnifiedSingleSeamModel(mode_trans='none')
with (D/'modal.csv').open('w',newline='') as out:
 w=csv.writer(out)
 w.writerow(['f_Hz','length_m','relative_Frobenius'])
 for f in (1,1e3,1e5,3e5,1e6,10e6,100e6,300e6):
  Z=2j*np.pi*f*m.L_all
  Z[4:,4:]+=np.diag(rec.sheet_surface_impedance(f,rec.SIG_CF,m.t_g,False)/m.strip_w)
  Y=2j*np.pi*f*m.C_all
  z=np.zeros_like(Z)
  for h in (.002,.012,.099):
   E=expm(h*np.block([[z,-Z],[-Y,z]]))
   a,b=E[:52,:52],E[:52,52:]
   c,d=E[52:,:52],E[52:,52:]
   left=solve(b,np.c_[-a,np.eye(52)])
   exact=np.vstack([left,-np.c_[c,z]-d@left])
   rel=norm(exact-rec.terminal_admittance_mtl(Z,Y,h))/norm(exact)
   print(f,h,rel,flush=True)
   w.writerow([f,h,rel])
with (D/'outer.csv').open('w',newline='') as out:
 w=csv.writer(out)
 w.writerow(['outer_subdivisions','M','coverage_mm','port','magnitude_dB','phase_deg','vs_window_dB','vs_window_deg'])
 for n in [1,10,20,40]:
  b=bench.SameLengthTCDG(L_tot=1.44,ng=24,n_sub_half=7,win_half=.099,outer_subdivisions=n)
  if n>=10:assert abs(b.dx_eff.sum()-1.438)<1e-10
  v=b.solve(1e7)[0]['CM']
  if n==1: ref=v
  for k,y in v.items():
   q=y/ref[k]
   row=[n,b.n_nodes,b.dx_eff.sum()*1e3,k,20*np.log10(abs(y)),np.angle(y,deg=True),20*np.log10(abs(q)),np.angle(q,deg=True)]
   print(row,flush=True)
   w.writerow(row)
  out.flush()
