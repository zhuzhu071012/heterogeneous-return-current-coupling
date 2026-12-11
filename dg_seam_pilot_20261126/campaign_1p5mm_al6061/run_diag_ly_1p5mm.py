"""Baseline 1: TC-DG (diag Ly) — transverse self-inductance ONLY (zero mutual inductance L_{y,pq}=0 for p!=q)
on the exact 1.5 mm / 6061-T6 Al (24 MS/m) benchmark cases.
Directly quantifies the necessity of full mutual inductance in L_y (especially antiparallel seam-bank cancellation).
"""
from pathlib import Path
import csv, json, platform, sys, time
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from run_tc_dg_extended import ExtendedTCDGModel

assert platform.node().upper() == 'DESKTOP-730NDTB'

T_G = 0.0015
SIG_AL = 2.4e7
SIG_CF = 16500.0


def main():
    P = Path(__file__).resolve().parent
    tic = time.perf_counter()

    m_diag = ExtendedTCDGModel(ng=48, n_sub_half=8, wire_h=0.004, include_transverse=True, include_Ly=True)
    m_diag.t_g = T_G
    # Zero out all off-diagonal mutual inductance entries in L_y (retain self-inductance diagonal ONLY)
    m_diag.Ly = np.diag(np.diag(m_diag.Ly))

    f_exact_300 = np.array([0.3e6, 1e6, 3e6, 10e6, 30e6, 60e6, 100e6, 150e6, 200e6, 250e6, 300e6])
    f_smooth_300 = np.unique(np.round(np.r_[np.geomspace(3e5, 1e8, 28), np.linspace(1e8, 3e8, 17), f_exact_300], 1))
    f_4 = [1e6, 10e6, 100e6, 300e6]

    rows = []
    for case, sL, sR, seam, flist in [
        ('AA_continuous', SIG_AL, SIG_AL, 'continuous', f_4),
        ('AA_edge2',      SIG_AL, SIG_AL, 'edge2',      f_4),
        ('CC_continuous', SIG_CF, SIG_CF, 'continuous', f_4),
        ('CC_edge2',      SIG_CF, SIG_CF, 'edge2',      f_4),
        ('AC_continuous', SIG_AL, SIG_CF, 'continuous', f_smooth_300),
        ('AC_edge2',      SIG_AL, SIG_CF, 'edge2',      f_smooth_300),
        ('AC_center1',    SIG_AL, SIG_CF, 'center1',    f_smooth_300),
    ]:
        for f in flist:
            ans = m_diag.solve(seam, float(f), sig_L_xy=(sL, sL), sig_R_xy=(sR, sR), sig_B=SIG_AL, R_load=50.0)
            for mode in ('DM', 'CM'):
                r = dict(method='TC_DG_diagLy', case=case, seam=seam, mode=mode, f_Hz=float(f))
                for k, z in ans[mode]['vals'].items():
                    r[k + '_real'] = float(z.real); r[k + '_imag'] = float(z.imag)
                rows.append(r)
        print('DIAG_LY_DONE', case, flush=True)

    out_csv = P / 'dg_1p5mm_diag_ly_responses.csv'
    with out_csv.open('w', newline='') as h:
        w = csv.DictWriter(h, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

    # Quick quantitative error comparison against feko_1p5mm_responses.csv
    feko = {(r['case'], r['mode'], round(float(r['f_Hz']), 1)): r
            for r in csv.DictReader((P / 'feko_1p5mm_responses.csv').open()) if r['level'] == 'M1'}
    diag_map = {(r['case'], r['mode'], round(float(r['f_Hz']), 1)): r for r in rows}

    def z(r, k): return complex(float(r[k + '_real']), float(r[k + '_imag']))
    def dB(v): return 20.0 * np.log10(max(abs(v), 1e-30))
    def deg(zm, zf): return abs((np.degrees(np.angle(zm / zf)) + 180.0) % 360.0 - 180.0)

    summary = {}
    for c in ['AA_edge2', 'CC_edge2', 'AC_continuous', 'AC_edge2', 'AC_center1']:
        fs = sorted(k[2] for k in feko if k[0] == c and k[1] == 'CM' and k[2] <= 300.1e6 and (c, 'CM', k[2]) in diag_map)
        eN = [abs(dB(z(diag_map[(c, 'CM', f)], 'NEXT_c')) - dB(z(feko[(c, 'CM', f)], 'NEXT_c'))) for f in fs]
        eF = [abs(dB(z(diag_map[(c, 'CM', f)], 'FEXT_c')) - dB(z(feko[(c, 'CM', f)], 'FEXT_c'))) for f in fs]
        eP = [deg(z(diag_map[(c, 'CM', f)], 'NEXT_c'), z(feko[(c, 'CM', f)], 'NEXT_c')) for f in fs]
        summary[c] = dict(n=len(fs), mean_N=round(float(np.mean(eN)), 2), mean_F=round(float(np.mean(eF)), 2),
                          max_dB=round(float(max(eN + eF)), 2), phase_deg=round(float(np.mean(eP)), 1))

    # Combined S1 + S2 (1-300 MHz, 20 pts)
    eN20, eF20, eP20 = [], [], []
    for c in ['AC_edge2', 'AC_center1']:
        for f in sorted(k[2] for k in feko if k[0] == c and k[1] == 'CM' and 1e6 <= k[2] <= 300.1e6):
            eN20.append(abs(dB(z(diag_map[(c, 'CM', f)], 'NEXT_c')) - dB(z(feko[(c, 'CM', f)], 'NEXT_c'))))
            eF20.append(abs(dB(z(diag_map[(c, 'CM', f)], 'FEXT_c')) - dB(z(feko[(c, 'CM', f)], 'FEXT_c'))))
            eP20.append(deg(z(diag_map[(c, 'CM', f)], 'NEXT_c'), z(feko[(c, 'CM', f)], 'NEXT_c')))
    summary['Combined_S1_S2_20pts_CM'] = dict(
        n=len(eN20), mean_N=round(float(np.mean(eN20)), 2), mean_F=round(float(np.mean(eF20)), 2),
        max_dB=round(float(max(eN20 + eF20)), 2), phase_deg=round(float(np.mean(eP20)), 1)
    )
    summary['seconds'] = round(time.perf_counter() - tic, 2)
    (P / 'dg_1p5mm_diag_ly_summary.json').write_text(json.dumps(summary, indent=2), encoding='utf-8')
    print('DIAG_LY_SUMMARY:', json.dumps(summary, indent=2), flush=True)


if __name__ == '__main__':
    main()
