"""Quick 8-second idle-server timing benchmark for TC-DG-MTL (ng=48 single & double seam)
for strictly apples-to-apples comparison against PEEC_48 and FEKO on idle DESKTOP-730NDTB.
"""
from pathlib import Path
import json, platform, sys, time
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from run_tc_dg_extended import ExtendedTCDGModel
from run_tc_dg_e6 import MultiSeamTCDGModel

assert platform.node().upper() == 'DESKTOP-730NDTB'
SIG_AL, SIG_CF = 2.4e7, 16500.0
AL, CF = (SIG_AL, SIG_AL), (SIG_CF, SIG_CF)

t0 = time.perf_counter()
m1 = ExtendedTCDGModel(ng=48, n_sub_half=8, wire_h=0.004, include_transverse=True, include_Ly=True)
m1.t_g = 0.0015
t_s1 = time.perf_counter() - t0

m1.solve('edge2', 100e6, sig_L_xy=AL, sig_R_xy=CF, sig_B=SIG_AL, R_load=50.0)
t0 = time.perf_counter()
for _ in range(10):
    m1.solve('edge2', 100e6, sig_L_xy=AL, sig_R_xy=CF, sig_B=SIG_AL, R_load=50.0)
t_f1 = (time.perf_counter() - t0) / 10.0

t0 = time.perf_counter()
m2 = MultiSeamTCDGModel(
    [(0.079, 0.081, 'edge2', SIG_AL), (0.159, 0.161, 'center1', SIG_AL)],
    [AL, CF, AL], ng=48, target_dx=0.014, include_transverse=True, include_Ly=True
)
m2.t_g = 0.0015
t_s2 = time.perf_counter() - t0
m2.solve(100e6)
t0 = time.perf_counter()
for _ in range(10):
    m2.solve(100e6)
t_f2 = (time.perf_counter() - t0) / 10.0

out = dict(
    single_ng48=dict(setup_s=round(t_s1, 3), per_freq_s=round(t_f1, 4), Ly_MB=round(m1.Ly.nbytes / 1048576.0, 2)),
    double_ng48=dict(setup_s=round(t_s2, 3), per_freq_s=round(t_f2, 4), Ly_MB=round(m2.Ly.nbytes / 1048576.0, 2)),
)
(Path(__file__).resolve().parent / 'tc_1p5mm_idle_timing.json').write_text(json.dumps(out, indent=2))
print('IDLE_TIMING:', json.dumps(out))
