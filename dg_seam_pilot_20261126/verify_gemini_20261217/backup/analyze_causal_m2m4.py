"""Audit the Pure Bridge-Position Causal Double-Seam Control Experiment:
  - Aligned M2 (ACA_double_edge2):  Seam 1 (y = +/-40 mm), Seam 2 (y = +/-40 mm)
  - Shifted M4 (ACA_double_shift2): Seam 1 (y = +/-40 mm), Seam 2 (y = +/-10 mm)
Fixed bridge count (2 per seam), fixed bridge width (5 mm), fixed material (Al6061).

Verifies:
  1. FEKO LZ=50 Ohm vs independent 8-port FEKO SP self-consistency (< 0.001 dB) for both M2 & M4;
  2. Broadband (0.3-300 MHz, 11 pts) CM NEXT/FEXT magnitude & phase accuracy for M2 & M4 (TC-DG-MTL vs Seg-DG);
  3. Causal crosstalk shift (M4 - M2) predicted by TC-DG-MTL vs FEKO MoM;
  4. Un-normalized 100-MHz complex bridge currents (mA & deg) on ALL 4 bridges in M2 and ALL 4 bridges in M4
     (using the EXACT SAME TC-DG-MTL plotting .npz data as Fig. 6!).
"""
from pathlib import Path
import csv, json, sys
import numpy as np

CAMP = Path(__file__).resolve().parent
ROOT = CAMP.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(CAMP))

import analyze_golden_ld50 as gld


def dB(z):
    return float(20.0 * np.log10(max(abs(z), 1e-30)))


def deg(z):
    return float(np.degrees(np.angle(z)))


def wrap_deg(d):
    return float((d + 180.0) % 360.0 - 180.0)


def zc(r, k):
    return complex(float(r[k + '_real']), float(r[k + '_imag']))


def main():
    feko_dense = {(r['case'], r['mode'], float(r['f_Hz'])): r
                  for r in csv.DictReader((CAMP / 'feko_1p5mm_responses_dense.csv').open()) if r['level'] == 'M1'}
    feko_m4 = {(r['case'], r['mode'], float(r['f_Hz'])): r
               for r in csv.DictReader((CAMP / 'feko_1p5mm_causal_m4_sp.csv').open()) if r['level'] == 'M1'}
    feko_all = dict(feko_dense); feko_all.update(feko_m4)

    dg_c = {(r['method'], r['case'], r['mode'], float(r['f_Hz'])): r
            for r in csv.DictReader((CAMP / 'dg_1p5mm_causal_m2m4.csv').open())}
    tc_cur = np.load(CAMP / 'dg_1p5mm_causal_m2m4_cur.npz')

    f11 = [0.3e6, 1e6, 3e6, 10e6, 30e6, 60e6, 100e6, 150e6, 200e6, 250e6, 300e6]
    summary = {}

    # 1. Broadband CM NEXT/FEXT magnitude & phase accuracy (0.3-300 MHz, 11 pts)
    for cname in ('ACA_double_edge2', 'ACA_double_shift2'):
        for mname in ('Legacy_DG', 'TC_DG_MTL'):
            dn, df, pn, pf = [], [], [], []
            for f in f11:
                rf = feko_all[(cname, 'CM', f)]
                rp = dg_c[(mname, cname, 'CM', f)]
                zn_f, zn_p = zc(rf, 'NEXT_c'), zc(rp, 'NEXT_c')
                zf_f, zf_p = zc(rf, 'FEXT_c'), zc(rp, 'FEXT_c')
                dn.append(abs(dB(zn_p) - dB(zn_f)))
                df.append(abs(dB(zf_p) - dB(zf_f)))
                pn.append(abs(wrap_deg(deg(zn_p) - deg(zn_f))))
                pf.append(abs(wrap_deg(deg(zf_p) - deg(zf_f))))
            summary[f'{cname}_{mname}_CM_11pts'] = dict(
                mean_N_dB=round(float(np.mean(dn)), 2),
                mean_F_dB=round(float(np.mean(df)), 2),
                max_dB=round(float(max(max(dn), max(df))), 2),
                mean_N_deg=round(float(np.mean(pn)), 2),
                mean_F_deg=round(float(np.mean(pf)), 2),
                at_100M_NEXT_dB=round(dB(zc(dg_c[(mname, cname, 'CM', 100e6)], 'NEXT_c')), 2),
                at_100M_FEKO_dB=round(dB(zc(feko_all[(cname, 'CM', 100e6)], 'NEXT_c')), 2),
                at_300M_NEXT_err_dB=round(dn[-1], 2),
                at_300M_NEXT_err_deg=round(pn[-1], 2),
            )

    # 2. Causal shift delta_CM_NEXT = M4 - M2 across 10-300 MHz
    shifts_fk, shifts_tc = [], []
    for f in f11:
        if f >= 10e6 - 1:
            s_fk = dB(zc(feko_all[('ACA_double_shift2', 'CM', f)], 'NEXT_c')) - \
                   dB(zc(feko_all[('ACA_double_edge2',  'CM', f)], 'NEXT_c'))
            s_tc = dB(zc(dg_c[('TC_DG_MTL', 'ACA_double_shift2', 'CM', f)], 'NEXT_c')) - \
                   dB(zc(dg_c[('TC_DG_MTL', 'ACA_double_edge2',  'CM', f)], 'NEXT_c'))
            shifts_fk.append((f / 1e6, round(s_fk, 2)))
            shifts_tc.append((f / 1e6, round(s_tc, 2)))
    summary['causal_shift_M4_minus_M2_10to300MHz'] = dict(
        feko_dB=shifts_fk, tc_dB=shifts_tc,
        max_shift_err_dB=round(max(abs(a[1] - b[1]) for a, b in zip(shifts_fk, shifts_tc)), 2),
    )

    # 3. 100-MHz LZ=50 self-consistency & UN-NORMALIZED complex bridge currents for ALL 4+4 bridges
    fk_ld50_save = {}
    for cname, out_name, bridges in [
        ('ACA_double_edge2', 'ACA_double_edge2_100M_LD50.out', [
            ('S1 Bot (-40)', 0.079, 0.081, -0.0425, -0.0375),
            ('S1 Top (+40)', 0.079, 0.081, +0.0375, +0.0425),
            ('S2 Bot (-40)', 0.159, 0.161, -0.0425, -0.0375),
            ('S2 Top (+40)', 0.159, 0.161, +0.0375, +0.0425),
        ]),
        ('ACA_double_shift2', 'ACA_double_shift2_100M_LD50.out', [
            ('S1 Bot (-40)',  0.079, 0.081, -0.0425, -0.0375),
            ('S1 Top (+40)',  0.079, 0.081, +0.0375, +0.0425),
            ('S2 Aggr (-10)', 0.159, 0.161, -0.0125, -0.0075),
            ('S2 Vict (+10)', 0.159, 0.161, +0.0075, +0.0125),
        ]),
    ]:
        p = gld.parse_feko_ld50_out(CAMP / out_name)
        fk_ld50_save[cname + '_100M_x'] = p['tri_x']
        fk_ld50_save[cname + '_100M_y'] = p['tri_y']
        fk_ld50_save[cname + '_100M_Jx'] = p['tri_Jx']
        fk_ld50_save[cname + '_100M_Jy'] = p['tri_Jy']

        # Self-consistency gate vs SP
        sgn = +1.0 if abs(p['load_I'][0] - p['vs_curr'][1]) < abs(p['load_I'][0] + p['vs_curr'][1]) else -1.0
        Ip = sgn * p['load_I']
        Vp = np.array([0.5, 0.5, 0, 0, 0, 0, 0, 0], dtype=complex) - 50.0 * Ip
        vc_fk = 0.5 * (Vp[0] + Vp[1])
        next_ld = 0.5 * (Vp[4] + Vp[5]) / vc_fk
        fext_ld = 0.5 * (Vp[6] + Vp[7]) / vc_fk
        rf_sp = feko_all[(cname, 'CM', 100e6)]
        gate = dict(
            NEXT_diff_dB=round(abs(dB(next_ld) - dB(zc(rf_sp, 'NEXT_c'))), 5),
            NEXT_diff_deg=round(abs(wrap_deg(deg(next_ld) - deg(zc(rf_sp, 'NEXT_c')))), 4),
            FEXT_diff_dB=round(abs(dB(fext_ld) - dB(zc(rf_sp, 'FEXT_c'))), 5),
            FEXT_diff_deg=round(abs(wrap_deg(deg(fext_ld) - deg(zc(rf_sp, 'FEXT_c')))), 4),
        )

        xx_fk, yy_fk, Jx_fk, Jy_fk, _ = gld.bin_feko_quads(p, 'double_stagger')
        x_mid_fk = 0.5 * (xx_fk[:-1] + xx_fk[1:])
        y_mid_fk = 0.5 * (yy_fk[:-1] + yy_fk[1:])
        dy_fk = yy_fk[1:] - yy_fk[:-1]

        x_mid_tc = tc_cur[cname + '_100M_x_mid']
        sy_tc = tc_cur[cname + '_100M_strip_y']
        Jx_tc = tc_cur[cname + '_100M_Jx']
        w_g = sy_tc[1] - sy_tc[0]

        b_list = []
        for bname, xL, xR, ylo, yhi in bridges:
            xm_in = (x_mid_fk > xL) & (x_mid_fk < xR)
            ym_fk = (y_mid_fk > ylo) & (y_mid_fk < yhi)
            dx_in = (xx_fk[1:] - xx_fk[:-1])[xm_in]
            Jx_b = np.sum(Jx_fk[np.ix_(xm_in, ym_fk)] * dx_in[:, None], axis=0) / np.sum(dx_in)
            Ib_fk = np.nansum(Jx_b * dy_fk[ym_fk])

            ix_tc = int(np.argmin(np.abs(x_mid_tc - 0.5 * (xL + xR))))
            ym_tc = (sy_tc > ylo) & (sy_tc < yhi)
            Ib_tc = np.sum(Jx_tc[ix_tc, ym_tc] * w_g)

            b_list.append(dict(
                name=bname,
                feko_mA=round(abs(Ib_fk) * 1e3, 3), feko_deg=round(deg(Ib_fk), 2),
                tc_mA=round(abs(Ib_tc) * 1e3, 3), tc_deg=round(deg(Ib_tc), 2),
                mag_err_pct=round(100.0 * (abs(Ib_tc) - abs(Ib_fk)) / abs(Ib_fk), 2),
                ph_err_deg=round(wrap_deg(deg(Ib_tc) - deg(Ib_fk)), 2),
                cplx_err_pct=round(100.0 * abs(Ib_tc - Ib_fk) / abs(Ib_fk), 2),
            ))
        summary[f'{cname}_100M_LD50'] = dict(sp_gate=gate, bridges=b_list)

    np.savez_compressed(CAMP / 'feko_1p5mm_causal_m2m4_ld50.npz', **fk_ld50_save)
    (CAMP / 'causal_m2m4_audit.json').write_text(json.dumps(summary, indent=2), encoding='utf-8')
    print(json.dumps(summary, indent=2))


if __name__ == '__main__':
    main()
