"""Dense TC-DG-MTL / TC-DG-noLy / Legacy_DG curves matching all 158 FEKO points exactly,
plus smooth broadband sweep points for Figs. 2 and 4 (zero fitting parameters).
"""
from pathlib import Path
import csv, json, platform, time
import numpy as np

from run_tc_dg_extended import ExtendedTCDGModel
from run_tc_dg_e6 import MultiSeamTCDGModel

assert platform.node().upper() == 'DESKTOP-730NDTB'


def main():
    P = Path(__file__).resolve().parent
    tic = time.perf_counter()

    # Smooth grid for Fig. 2 & Fig. 4 (0.3 - 300 MHz, containing ALL exact FEKO test frequencies)
    f_exact_300 = np.array([0.3e6, 1e6, 3e6, 10e6, 30e6, 60e6, 100e6, 150e6, 200e6, 250e6, 300e6])
    f_smooth_300 = np.unique(np.round(np.r_[np.geomspace(3e5, 1e8, 28), np.linspace(1e8, 3e8, 17), f_exact_300], 1))

    # Build models once
    m4_tc   = ExtendedTCDGModel(ng=48, n_sub_half=8, wire_h=0.004, include_transverse=True,  include_Ly=True)
    m4_noly = ExtendedTCDGModel(ng=48, n_sub_half=8, wire_h=0.004, include_transverse=True,  include_Ly=False)
    m4_leg  = ExtendedTCDGModel(ng=48, n_sub_half=8, wire_h=0.004, include_transverse=False, include_Ly=False)
    m8_tc   = ExtendedTCDGModel(ng=48, n_sub_half=8, wire_h=0.008, include_transverse=True,  include_Ly=True)
    m8_leg  = ExtendedTCDGModel(ng=48, n_sub_half=8, wire_h=0.008, include_transverse=False, include_Ly=False)

    # --- Part A: Dense Fig. 2 (AC_continuous, AC_edge2, AC_center1 across 3 methods) ---
    fig2_rows = []
    for seam in ('continuous', 'edge2', 'center1'):
        for mname, mod in [('TC_DG_MTL', m4_tc), ('TC_DG_noLy', m4_noly), ('Legacy_DG', m4_leg)]:
            for f in f_smooth_300:
                ans = mod.solve(seam, float(f), sig_L_xy=(3.5e7, 3.5e7), sig_R_xy=(16500.0, 16500.0), sig_B=3.5e7, R_load=50.0)
                for mode in ('DM', 'CM'):
                    r = dict(method=mname, case='AC_' + seam, seam=seam, mode=mode, f_Hz=float(f))
                    for k, z in ans[mode]['vals'].items():
                        r[k + '_real'] = float(z.real)
                        r[k + '_imag'] = float(z.imag)
                    fig2_rows.append(r)
        print('DENSE_FIG2_DONE', seam, flush=True)

    with (P / 'dg_dense_fig2_responses.csv').open('w', newline='') as h:
        w = csv.DictWriter(h, fieldnames=list(fig2_rows[0]))
        w.writeheader()
        w.writerows(fig2_rows)

    # --- Part B: Dense Fig. 4 (All 7 blind holdouts across TC_DG_MTL & Legacy_DG) ---
    RC50 = 307.6923076923 / 0.05
    RC500 = 307.6923076923 / 0.50
    holdouts = [
        dict(case='AC_edge2_Rc50m',  seam='edge2', wire_h=0.004, R_load=50.0,  sigma_R=16500.0, sigma_B=RC50),
        dict(case='AC_edge2_Rc500m', seam='edge2', wire_h=0.004, R_load=50.0,  sigma_R=16500.0, sigma_B=RC500),
        dict(case='AC_asym3',        seam='asym3', wire_h=0.004, R_load=50.0,  sigma_R=16500.0, sigma_B=3.5e7),
        dict(case='AC_edge2_h8mm',   seam='edge2', wire_h=0.008, R_load=50.0,  sigma_R=16500.0, sigma_B=3.5e7),
        dict(case='AC_edge2_R200',   seam='edge2', wire_h=0.004, R_load=200.0, sigma_R=16500.0, sigma_B=3.5e7),
        dict(case='AC_edge2_sig2k',  seam='edge2', wire_h=0.004, R_load=50.0,  sigma_R=2000.0,  sigma_B=3.5e7),
        dict(case='AC_edge2_sig40k', seam='edge2', wire_h=0.004, R_load=50.0,  sigma_R=40000.0, sigma_B=3.5e7),
    ]
    h_rows = []
    for ho in holdouts:
        mtc = m8_tc if ho['wire_h'] > 0.005 else m4_tc
        mlg = m8_leg if ho['wire_h'] > 0.005 else m4_leg
        for mname, mod in [('TC_DG_MTL', mtc), ('Legacy_DG', mlg)]:
            for f in f_smooth_300:
                ans = mod.solve(ho['seam'], float(f), sig_L_xy=(3.5e7, 3.5e7),
                                sig_R_xy=(ho['sigma_R'], ho['sigma_R']), sig_B=ho['sigma_B'], R_load=ho['R_load'])
                for mode in ('DM', 'CM'):
                    r = dict(method=mname, case=ho['case'], seam=ho['seam'], mode=mode, f_Hz=float(f))
                    for k, z in ans[mode]['vals'].items():
                        r[k + '_real'] = float(z.real)
                        r[k + '_imag'] = float(z.imag)
                    h_rows.append(r)
        print('DENSE_HOLDOUT_DONE', ho['case'], flush=True)

    with (P / 'dg_dense_holdout_responses.csv').open('w', newline='') as h:
        w = csv.DictWriter(h, fieldnames=list(h_rows[0]))
        w.writeheader()
        w.writerows(h_rows)

    # --- Part C: Exact E6 evaluation at 60 MHz (all other 14 pts already in dg_e6_responses.csv!) ---
    f_e6_exact = np.array([0.3e6, 1e6, 3e6, 10e6, 30e6, 60e6, 100e6, 150e6, 200e6, 250e6, 300e6, 350e6, 400e6, 450e6, 500e6])
    AL, CF = (3.5e7, 3.5e7), (16500.0, 16500.0)
    topo_specs = [
        ('AC_edge2',           [(0.119, 0.121, 'edge2', 3.5e7)],                                   [AL, CF]),
        ('AC_shift70_edge2',   [(0.069, 0.071, 'edge2', 3.5e7)],                                   [AL, CF]),
        ('ACA_double_edge2',   [(0.079, 0.081, 'edge2', 3.5e7), (0.159, 0.161, 'edge2', 3.5e7)],   [AL, CF, AL]),
        ('ACA_double_stagger', [(0.079, 0.081, 'edge2', 3.5e7), (0.159, 0.161, 'center1', 3.5e7)], [AL, CF, AL]),
    ]
    e6_rows = []
    for cname, seams, psigs in topo_specs:
        mod_tc = MultiSeamTCDGModel(seams, psigs, ng=48, target_dx=0.014, include_transverse=True, include_Ly=True)
        mod_lg = MultiSeamTCDGModel(seams, psigs, ng=48, target_dx=0.014, include_transverse=False, include_Ly=False)
        for mname, mod in [('TC_DG_MTL', mod_tc), ('Legacy_DG', mod_lg)]:
            for f in f_e6_exact:
                ans = mod.solve(float(f))
                for mode in ('DM', 'CM'):
                    r = dict(method=mname, case=cname, mode=mode, f_Hz=float(f))
                    for k, z in ans[mode]['vals'].items():
                        r[k + '_real'] = float(z.real)
                        r[k + '_imag'] = float(z.imag)
                    e6_rows.append(r)
        print('DENSE_E6_EXACT_DONE', cname, flush=True)

    with (P / 'dg_dense_e6_exact_responses.csv').open('w', newline='') as h:
        w = csv.DictWriter(h, fieldnames=list(e6_rows[0]))
        w.writeheader()
        w.writerows(e6_rows)

    summary = dict(
        n_smooth_300=len(f_smooth_300),
        fig2_rows=len(fig2_rows),
        holdout_rows=len(h_rows),
        e6_exact_rows=len(e6_rows),
        total_seconds=round(time.perf_counter() - tic, 2),
    )
    (P / 'dg_dense_all_summary.json').write_text(json.dumps(summary, indent=2), encoding='utf-8')
    print('DG DENSE ALL COMPLETE', json.dumps(summary), flush=True)


if __name__ == '__main__':
    main()
