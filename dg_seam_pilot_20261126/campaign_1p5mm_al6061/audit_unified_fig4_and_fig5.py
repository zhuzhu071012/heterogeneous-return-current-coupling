"""Unified Audit for Must-Fix #1, #3, and #4:
  1. Computes ALL Fig. 4 bridge currents, seam-bank transverse currents I_y(y), and
     SAME-x total plate return current I_ret(x) DIRECTLY from the EXACT SAME saved
     plotting .npz files (dg_1p5mm_current_maps.npz, dg_1p5mm_e6_current_maps.npz,
     feko_1p5mm_current_maps_ld50.npz) — guaranteeing 100% data-to-figure identity!
  2. Verifies exact no-Ly 10-300 MHz mean error and Case M3 300/500 MHz amplitude & phase errors.
  3. Recomputes the ISOLATED L_c = 2 nH toggle on the EXACT SAME aluminum bridge + lumped 0.50 Ohm
     (Zc_500m_0nH vs Zc_500m_2nH) and updates dg_1p5mm_anisotropy_zc_sweep.csv!
"""
from pathlib import Path
import csv, json, sys
import numpy as np

CAMP = Path(__file__).resolve().parent
ROOT = CAMP.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(CAMP))

import analyze_golden_ld50 as gld
import recompute_all_unified_sk3 as rec

T_G = 0.0015
SIG_AL = 2.4e7
SIG_CF = 16500.0


def dB(z):
    return float(20.0 * np.log10(max(abs(z), 1e-30)))


def deg(z):
    return float(np.degrees(np.angle(z)))


def wrap_deg(d):
    return float((d + 180.0) % 360.0 - 180.0)


def interp_iret_at_x(x_mid_m, I_ret_arr, x_target_m):
    """Linearly interpolate complex I_ret(x) onto exact x_target_m (same x in FEKO & TC!)."""
    idx = int(np.searchsorted(x_mid_m, x_target_m))
    i0 = max(0, idx - 1)
    i1 = min(len(x_mid_m) - 1, idx)
    if i0 == i1:
        return I_ret_arr[i0]
    t = (x_target_m - x_mid_m[i0]) / (x_mid_m[i1] - x_mid_m[i0])
    return (1.0 - t) * I_ret_arr[i0] + t * I_ret_arr[i1]


def tc_tributary_intervals(x_nodes, seam_xL_list):
    """Exact tributary intervals [x_lo, x_hi] for each TC-DG-MTL node (clipped at open seams)."""
    n = len(x_nodes)
    seam_L_set = {int(np.argmin(np.abs(x_nodes - xL))) for xL in seam_xL_list}
    seam_R_set = {i + 1 for i in seam_L_set}
    x_lo = np.zeros(n); x_hi = np.zeros(n)
    for m in range(n):
        x_lo[m] = 0.5 * (x_nodes[m - 1] + x_nodes[m]) if (m > 0 and m not in seam_R_set) else x_nodes[m]
        x_hi[m] = 0.5 * (x_nodes[m] + x_nodes[m + 1]) if (m < n - 1 and m not in seam_L_set) else x_nodes[m]
    return x_lo, x_hi


def main():
    fk_npz = np.load(CAMP / 'feko_1p5mm_current_maps_ld50.npz')
    tc_s1_npz = np.load(CAMP / 'dg_1p5mm_current_maps.npz')
    tc_e6_npz = np.load(CAMP / 'dg_1p5mm_e6_current_maps.npz')

    fig4_metrics = {}
    for case_tag, topo, tc_npz, seam_xLs, x_ret_m, bridges, banks in [
        (
            'AC_edge2_100M', 'center120', tc_s1_npz, [0.119], 0.060,
            [('S1 Top (+40 mm)', 0.119, 0.121, +0.0375, +0.0425),
             ('S1 Bot (-40 mm)', 0.119, 0.121, -0.0425, -0.0375)],
            [('Al bank [109, 119] mm',   0.109, 0.119),
             ('CFRP bank [121, 131] mm', 0.121, 0.131)],
        ),
        (
            'ACA_double_stagger_100M', 'double_stagger', tc_e6_npz, [0.079, 0.159], 0.050,
            [('Seam1 Top (+40 mm @ 80)',  0.079, 0.081, +0.0375, +0.0425),
             ('Seam1 Bot (-40 mm @ 80)',  0.079, 0.081, -0.0425, -0.0375),
             ('Seam2 Ctr (  0 mm @ 160)', 0.159, 0.161, -0.0025, +0.0025)],
            [('Seam1 Al bank [69, 79] mm',     0.069, 0.079),
             ('Seam1 CFRP bank [81, 91] mm',   0.081, 0.091),
             ('Seam2 CFRP bank [149, 159] mm', 0.149, 0.159),
             ('Seam2 Al bank [161, 171] mm',   0.161, 0.171)],
        ),
        (
            'AC_asym3_100M', 'center120', tc_s1_npz, [0.119], 0.060,
            [('B1 Bot (-45 mm)', 0.119, 0.121, -0.0475, -0.0425),
             ('B2 Mid (+10 mm)', 0.119, 0.121, +0.0075, +0.0125),
             ('B3 Top (+45 mm)', 0.119, 0.121, +0.0425, +0.0475)],
            [('Al bank [109, 119] mm',   0.109, 0.119),
             ('CFRP bank [121, 131] mm', 0.121, 0.131)],
        ),
    ]:
        # Reconstruct FEKO exact quad grid from the EXACT SAME .npz used by export_10page_figures.py
        parsed_fk = dict(
            tri_x=fk_npz[case_tag + '_x'], tri_y=fk_npz[case_tag + '_y'],
            tri_Jx=fk_npz[case_tag + '_Jx'], tri_Jy=fk_npz[case_tag + '_Jy'],
        )
        xx_fk, yy_fk, Jx_fk, Jy_fk, _ = gld.bin_feko_quads(parsed_fk, topo)
        x_mid_fk = 0.5 * (xx_fk[:-1] + xx_fk[1:])
        y_mid_fk = 0.5 * (yy_fk[:-1] + yy_fk[1:])
        dy_fk = yy_fk[1:] - yy_fk[:-1]

        # Load TC-DG-MTL from the EXACT SAME .npz used by export_10page_figures.py
        x_mid_tc = tc_npz[case_tag + '_x_mid']
        x_nodes_tc = tc_npz[case_tag + '_x_nodes']
        sy_tc = tc_npz[case_tag + '_strip_y']
        Jx_tc = tc_npz[case_tag + '_Jx']
        Jy_nodes_tc = tc_npz[case_tag + '_Jy_nodes']
        w_g = sy_tc[1] - sy_tc[0]
        x_lo_tc, x_hi_tc = tc_tributary_intervals(x_nodes_tc, seam_xLs)
        dx_eff_tc = x_hi_tc - x_lo_tc
        Iy_nodes_tc = Jy_nodes_tc * dx_eff_tc[:, None]

        # SAME-x total return current I_ret(x) via linear interpolation to exact x_ret_m
        I_ret_prof_fk = np.nansum(Jx_fk * dy_fk[None, :], axis=1)
        I_ret_prof_tc = np.sum(Jx_tc * w_g, axis=1)
        I_ret_fk = interp_iret_at_x(x_mid_fk, I_ret_prof_fk, x_ret_m)
        I_ret_tc = interp_iret_at_x(x_mid_tc, I_ret_prof_tc, x_ret_m)

        rec_case = dict(
            x_ret_mm=x_ret_m * 1e3,
            I_ret_feko_mA=round(abs(I_ret_fk) * 1e3, 3),
            I_ret_feko_deg=round(deg(I_ret_fk), 2),
            I_ret_tc_mA=round(abs(I_ret_tc) * 1e3, 3),
            I_ret_tc_deg=round(deg(I_ret_tc), 2),
            I_ret_mag_err_pct=round(100.0 * (abs(I_ret_tc) - abs(I_ret_fk)) / abs(I_ret_fk), 2),
            I_ret_cplx_err_pct=round(100.0 * abs(I_ret_tc - I_ret_fk) / abs(I_ret_fk), 2),
            bridges=[],
            banks=[],
        )

        for bname, xL, xR, ylo, yhi in bridges:
            xm_in = (x_mid_fk > xL) & (x_mid_fk < xR)
            ym_fk = (y_mid_fk > ylo) & (y_mid_fk < yhi)
            dx_in = (xx_fk[1:] - xx_fk[:-1])[xm_in]
            Jx_b_fk = np.sum(Jx_fk[np.ix_(xm_in, ym_fk)] * dx_in[:, None], axis=0) / np.sum(dx_in)
            Ib_fk = np.nansum(Jx_b_fk * dy_fk[ym_fk])

            ix_b_tc = int(np.argmin(np.abs(x_mid_tc - 0.5 * (xL + xR))))
            ym_tc = (sy_tc > ylo) & (sy_tc < yhi)
            Ib_tc = np.sum(Jx_tc[ix_b_tc, ym_tc] * w_g)

            rec_case['bridges'].append(dict(
                name=bname,
                feko_mA=round(abs(Ib_fk) * 1e3, 3), feko_deg=round(deg(Ib_fk), 2),
                tc_mA=round(abs(Ib_tc) * 1e3, 3), tc_deg=round(deg(Ib_tc), 2),
                mag_err_pct=round(100.0 * (abs(Ib_tc) - abs(Ib_fk)) / abs(Ib_fk), 2),
                ph_err_deg=round(wrap_deg(deg(Ib_tc) - deg(Ib_fk)), 2),
                cplx_err_pct=round(100.0 * abs(Ib_tc - Ib_fk) / abs(Ib_fk), 3),
            ))

        for bk_name, x0, x1 in banks:
            Iy_fk = gld.integrate_feko_bank_Iy(xx_fk, yy_fk, Jy_fk, x0, x1)
            ov_tc = np.maximum(0.0, np.minimum(x_hi_tc, x1) - np.maximum(x_lo_tc, x0))
            Iy_tc = np.sum(Iy_nodes_tc * (ov_tc / dx_eff_tc)[:, None], axis=0)
            l2 = 100.0 * np.linalg.norm(Iy_tc - Iy_fk) / np.linalg.norm(Iy_fk)
            corr = abs(np.vdot(Iy_fk, Iy_tc)) / (np.linalg.norm(Iy_fk) * np.linalg.norm(Iy_tc))
            rec_case['banks'].append(dict(
                name=bk_name,
                peak_feko_mA=round(float(np.max(np.abs(Iy_fk))) * 1e3, 3),
                peak_tc_mA=round(float(np.max(np.abs(Iy_tc))) * 1e3, 3),
                peak_err_pct=round(100.0 * (float(np.max(np.abs(Iy_tc))) - float(np.max(np.abs(Iy_fk)))) / float(np.max(np.abs(Iy_fk))), 2),
                cplx_L2_pct=round(float(l2), 2),
                cplx_corr=round(float(corr), 4),
            ))
        fig4_metrics[case_tag] = rec_case

    # --- 2. Check no-Ly 10-300 MHz mean error & Case M3 300/500 MHz amp & phase ---
    feko = {(r['case'], r['mode'], float(r['f_Hz'])): r
            for r in csv.DictReader((CAMP / 'feko_1p5mm_responses_dense.csv').open()) if r['level'] == 'M1'}
    fig2 = {(r['method'], r['case'], r['mode'], float(r['f_Hz'])): r
            for r in csv.DictReader((CAMP / 'dg_1p5mm_fig2_responses.csv').open())}
    e6 = {(r['method'], r['case'], r['mode'], float(r['f_Hz'])): r
          for r in csv.DictReader((CAMP / 'dg_1p5mm_e6_responses.csv').open())}
    zc = lambda r, k: complex(float(r[k + '_real']), float(r[k + '_imag']))

    noly_10_300 = []
    for f in sorted(k[2] for k in feko if k[0] == 'AC_edge2' and k[1] == 'CM' and 10e6 - 1 <= k[2] <= 300.1e6):
        noly_10_300.append(abs(dB(zc(fig2[('TC_DG_noLy', 'AC_edge2', 'CM', f)], 'NEXT_c')) -
                               dB(zc(feko[('AC_edge2', 'CM', f)], 'NEXT_c'))))
    m3_check = {}
    for f in (100e6, 300e6, 500e6):
        zt = zc(e6[('TC_DG_MTL', 'ACA_double_stagger', 'CM', f)], 'NEXT_c')
        zf = zc(feko[('ACA_double_stagger', 'CM', f)], 'NEXT_c')
        zt_f = zc(e6[('TC_DG_MTL', 'ACA_double_stagger', 'CM', f)], 'FEXT_c')
        zf_f = zc(feko[('ACA_double_stagger', 'CM', f)], 'FEXT_c')
        m3_check[f'{int(f/1e6)}MHz'] = dict(
            NEXT_dB_err=round(abs(dB(zt) - dB(zf)), 2),
            NEXT_deg_err=round(abs(wrap_deg(deg(zt) - deg(zf))), 2),
            FEXT_dB_err=round(abs(dB(zt_f) - dB(zf_f)), 2),
            FEXT_deg_err=round(abs(wrap_deg(deg(zt_f) - deg(zf_f))), 2),
        )

    # --- 3. Isolated L_c = 0 vs 2 nH on the EXACT SAME Aluminum bridge + lumped 0.50 Ohm ---
    an_path = CAMP / 'dg_1p5mm_anisotropy_zc_sweep.csv'
    an_rows = list(csv.DictReader(an_path.open()))
    f_an = sorted({float(r['f_Hz']) for r in an_rows})
    # Remove any previous Zc_500m_0nH rows if re-running
    an_rows = [r for r in an_rows if r['label'] != 'Zc_500m_0nH']
    mod = rec.UnifiedSingleSeamModel(ng=48, n_sub_half=8, wire_h=0.004, mode_trans='full')
    for f in f_an:
        ans = mod.solve('edge2', float(f), sig_L_xy=(SIG_AL, SIG_AL), sig_R_xy=(SIG_CF, SIG_CF),
                        sig_B=SIG_AL, Zc_extra_per_fastener=0.50 + 0j)
        for mode in ('DM', 'CM'):
            r = dict(label='Zc_500m_0nH', mode=mode, f_Hz=str(float(f)))
            for k, v in ans[mode]['vals'].items():
                r[k + '_real'] = str(float(v.real)); r[k + '_imag'] = str(float(v.imag))
            an_rows.append(r)
    with an_path.open('w', newline='') as h:
        w = csv.DictWriter(h, fieldnames=list(an_rows[0]))
        w.writeheader()
        w.writerows(an_rows)

    an_map = {(r['label'], r['mode'], float(r['f_Hz'])): r for r in an_rows}
    f_arr = np.array(f_an)
    c0 = np.array([dB(zc(an_map[('Zc_500m_0nH', 'CM', f)], 'NEXT_c')) for f in f_an])
    c2 = np.array([dB(zc(an_map[('Zc_500m_2nH', 'CM', f)], 'NEXT_c')) for f in f_an])
    c_sh = np.array([dB(zc(an_map[('Rc_500mOhm', 'CM', f)], 'NEXT_c')) for f in f_an])
    hi = f_arr >= 30e6
    iso_lc = dict(
        isolated_Lc2nH_30to300MHz_min_dB=round(float(np.min(c2[hi] - c0[hi])), 2),
        isolated_Lc2nH_30to300MHz_max_dB=round(float(np.max(c2[hi] - c0[hi])), 2),
        lumped_vs_sheet_500m_max_diff_dB=round(float(np.max(np.abs(c0 - c_sh))), 3),
    )

    out = dict(
        fig4_exact_plot_data=fig4_metrics,
        noly_10_to_300MHz_mean_dB=round(float(np.mean(noly_10_300)), 2),
        m3_amp_phase_bounds=m3_check,
        isolated_Lc_toggle=iso_lc,
    )
    (CAMP / 'audit_unified_fig4_fig5.json').write_text(json.dumps(out, indent=2), encoding='utf-8')
    print(json.dumps(out, indent=2))


if __name__ == '__main__':
    main()
