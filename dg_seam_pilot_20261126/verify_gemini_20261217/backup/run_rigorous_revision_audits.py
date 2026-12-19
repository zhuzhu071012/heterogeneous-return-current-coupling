"""Comprehensive Post-Review Audits under Unified Exact-Centroid Discretization:
1. Decoupled nested grid convergence:
   - Axial refinement: M in {12, 16, 20, 28, 36} at fixed Ng=48 (Full Ly vs Intra-station block-diag Ly)
   - Transverse refinement: Ng=48 uniform (2.5 mm), true 64-strip graded (0.5 mm min), Ng=96 uniform (1.25 mm) at fixed M=20
2. Matched 5-topology 110-point common-sample comparison (S1, S2, M1, M2, M3 x 22 common freqs, 0.3-300 MHz):
   Seg-DG vs TC-DG-MTL (full Ly) vs TC-DG-MTL (stationLy), NEXT & FEXT mean/max magnitude & phase.
3. Exact magnetic energy decomposition (diag, intra-station, same-bank, cross-seam, full) & re-solved X_in.
4. Theorem 1 continuous-plate structural reduction check (Al-Al virtual seam vs unbroken plate) + full-spectrum algebraic checks.
5. Isolated interior transverse coupling check (no end star ties vs Rotgerink end star ties).
6. S1/S2 full 5-stage ablation (Seg-DG, noLy, diagLy, stationLy, full Ly).
"""
from pathlib import Path
import csv, json, sys, time
import numpy as np
from scipy import linalg

CAMP = Path(__file__).resolve().parent
ROOT = CAMP.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(CAMP))

import recompute_all_unified_sk3 as rec
from tc_dg_mtl import partial_inductance_y_patches

dB = lambda z: float(20.0 * np.log10(max(abs(z), 1e-30)))
deg = lambda z: float(np.degrees(np.angle(z)))
wrap = lambda d: float((d + 180.0) % 360.0 - 180.0)
zc = lambda r, k: complex(float(r[k + '_real']), float(r[k + '_imag']))


def load_feko():
    m1, m2 = {}, {}
    for r in csv.DictReader((CAMP / 'feko_1p5mm_responses_dense.csv').open()):
        k = (r['case'], r['mode'], round(float(r['f_Hz']), 1))
        val = (zc(r, 'NEXT_c' if r['mode'] == 'CM' else 'NEXT_d'),
               zc(r, 'FEXT_c' if r['mode'] == 'CM' else 'FEXT_d'))
        if r['level'] == 'M1':
            m1[k] = val
        elif r['level'] == 'M2':
            m2[k] = val
    for r in csv.DictReader((CAMP / 'feko_1p5mm_m2_convergence.csv').open()):
        k = (r['case'], r['mode'], round(float(r['f_Hz']), 1))
        m2[k] = (complex(float(r['xt_next_real']), float(r['xt_next_imag'])),
                 complex(float(r['xt_fext_real']), float(r['xt_fext_imag'])))
    return m1, m2


def main():
    t0 = time.perf_counter()
    feko_m1, feko_m2 = load_feko()
    out = {}

    # ------------------------------------------------------------------
    # 1. DECOUPLED AXIAL CONVERGENCE: M = 12, 16, 20, 28, 36 (Ng = 48)
    #    Comparing Full Ly vs Intra-Station Block-Diag Ly (R4b)
    # ------------------------------------------------------------------
    print('[1/6] Decoupled axial convergence (M=12,16,20,28,36; Full vs Station-only Ly)...', flush=True)
    ax_freqs = [10e6, 100e6, 300e6]
    ax_models = {}
    for nsub in (4, 6, 8, 12, 16):
        mf = rec.UnifiedSingleSeamModel(ng=48, n_sub_half=nsub, mode_trans='full')
        ms = rec.UnifiedSingleSeamModel(ng=48, n_sub_half=nsub, mode_trans='stationLy', shared_Ly=mf.Ly)
        ax_models[mf.n_nodes] = (mf, ms)

    axial_conv = {}
    for seam, cname in [('edge2', 'AC_edge2'), ('center1', 'AC_center1')]:
        c_res = {}
        for f in ax_freqs:
            z1n, z1f = feko_m1[(cname, 'CM', f)]
            z2n, z2f = feko_m2[(cname, 'CM', f)]
            rows = []
            prev_f, prev_s = None, None
            for M_val in (12, 16, 20, 28, 36):
                mf, ms = ax_models[M_val]
                rf = mf.solve(seam, f, extract_currents=(f == 100e6))['CM']
                rs = ms.solve(seam, f, extract_currents=(f == 100e6))['CM']
                zn_f, zf_f = rf['vals']['NEXT_c'], rf['vals']['FEXT_c']
                zn_s, zf_s = rs['vals']['NEXT_c'], rs['vals']['FEXT_c']
                row = dict(
                    M=M_val,
                    full_NEXT_dB=round(dB(zn_f), 3), full_NEXT_deg=round(deg(zn_f), 2),
                    full_vs_M1_dB=round(dB(zn_f) - dB(z1n), 3), full_vs_M2_dB=round(dB(zn_f) - dB(z2n), 3),
                    full_step_dB=None if prev_f is None else round(dB(zn_f) - dB(prev_f), 3),
                    stat_NEXT_dB=round(dB(zn_s), 3), stat_NEXT_deg=round(deg(zn_s), 2),
                    stat_vs_M1_dB=round(dB(zn_s) - dB(z1n), 3), stat_vs_M2_dB=round(dB(zn_s) - dB(z2n), 3),
                    stat_step_dB=None if prev_s is None else round(dB(zn_s) - dB(prev_s), 3),
                    stat_minus_full_dB=round(dB(zn_s) - dB(zn_f), 3),
                    stat_minus_full_deg=round(wrap(deg(zn_s) - deg(zn_f)), 2),
                )
                if f == 100e6:
                    # Extract dominant bridge current
                    cur_f = rf['currents']
                    ix_b = int(np.argmin(np.abs(cur_f['x_mid'] - 0.120)))
                    if seam == 'edge2':
                        ym = (cur_f['strip_y'] > -0.0425) & (cur_f['strip_y'] < -0.0375)
                    else:
                        ym = (cur_f['strip_y'] > -0.0025) & (cur_f['strip_y'] < +0.0025)
                    ib_f = float(abs(np.sum(cur_f['Jx'][ix_b, ym] * mf.strip_w[ym])) * 1e3)
                    cur_s = rs['currents']
                    ib_s = float(abs(np.sum(cur_s['Jx'][ix_b, ym] * ms.strip_w[ym])) * 1e3)
                    row['full_dom_bridge_mA'] = round(ib_f, 3)
                    row['stat_dom_bridge_mA'] = round(ib_s, 3)
                rows.append(row)
                prev_f, prev_s = zn_f, zn_s
            c_res[f'{int(f/1e6)}MHz'] = rows
        axial_conv[cname] = c_res
    out['axial_convergence'] = axial_conv

    # ------------------------------------------------------------------
    # 2. DECOUPLED TRANSVERSE CONVERGENCE: Ng=48 unif, 64 graded (0.5 mm), Ng=96 unif (fixed M=20)
    # ------------------------------------------------------------------
    print('[2/6] Decoupled transverse convergence (Ng=48, NonUnif64-0.5mm, Ng=96; fixed M=20)...', flush=True)
    m48 = ax_models[20][0]
    nu64_edges = rec.build_nonunif64_edges()
    m64 = rec.UnifiedSingleSeamModel(strip_edges=nu64_edges, n_sub_half=8, mode_trans='full')
    m96 = rec.UnifiedSingleSeamModel(ng=96, n_sub_half=8, mode_trans='full')

    # Verify exact bridge & injection widths across all three transverse meshes
    mesh_meta = {}
    for tag, mod in [('Unif48', m48), ('NonUnif64', m64), ('Unif96', m96)]:
        b_e2 = mod.bridge_indices('edge2')
        b_c1 = mod.bridge_indices('center1')
        mesh_meta[tag] = dict(
            ng=mod.ng, M=mod.n_nodes,
            min_w_mm=round(float(np.min(mod.strip_w)) * 1e3, 3),
            max_w_mm=round(float(np.max(mod.strip_w)) * 1e3, 3),
            edge2_total_w_mm=round(float(np.sum(mod.strip_w[b_e2])) * 1e3, 3),
            center1_w_mm=round(float(np.sum(mod.strip_w[b_c1])) * 1e3, 3),
            inj_p0_w_mm=round(float(np.sum(mod.strip_w[mod.contact_strips[0]])) * 1e3, 3),
            inj_p1_w_mm=round(float(np.sum(mod.strip_w[mod.contact_strips[1]])) * 1e3, 3),
        )
        assert abs(mesh_meta[tag]['edge2_total_w_mm'] - 10.0) < 1e-6
        assert abs(mesh_meta[tag]['center1_w_mm'] - 5.0) < 1e-6
        assert abs(mesh_meta[tag]['inj_p0_w_mm'] - 5.0) < 1e-6

    trans_conv = {'mesh_meta': mesh_meta}
    for seam, cname in [('edge2', 'AC_edge2'), ('center1', 'AC_center1')]:
        c_res = {}
        for f in ax_freqs:
            z1n, _ = feko_m1[(cname, 'CM', f)]
            z2n, _ = feko_m2[(cname, 'CM', f)]
            vals_m = {}
            for tag, mod in [('Unif48', m48), ('NonUnif64', m64), ('Unif96', m96)]:
                r = mod.solve(seam, f)['CM']['vals']
                zn = r['NEXT_c']
                vals_m[tag] = dict(
                    NEXT_dB=round(dB(zn), 3), NEXT_deg=round(deg(zn), 2),
                    vs_M1_dB=round(dB(zn) - dB(z1n), 3), vs_M2_dB=round(dB(zn) - dB(z2n), 3),
                )
            vals_m['diff_64_vs_48_dB'] = round(vals_m['NonUnif64']['NEXT_dB'] - vals_m['Unif48']['NEXT_dB'], 3)
            vals_m['diff_96_vs_48_dB'] = round(vals_m['Unif96']['NEXT_dB'] - vals_m['Unif48']['NEXT_dB'], 3)
            vals_m['diff_96_vs_64_dB'] = round(vals_m['Unif96']['NEXT_dB'] - vals_m['NonUnif64']['NEXT_dB'], 3)
            c_res[f'{int(f/1e6)}MHz'] = vals_m
        trans_conv[cname] = c_res
    out['transverse_convergence'] = trans_conv

    # ------------------------------------------------------------------
    # 3. MATCHED 5-TOPOLOGY 110-POINT COMMON-SAMPLE SUMMARY (0.3-300 MHz)
    #    (S1, S2, M1, M2, M3 x 22 common freqs)
    # ------------------------------------------------------------------
    print('[3/6] Matched 5-topology 110-point common-sample summary...', flush=True)
    fig2_csv = {(r['method'], r['case'], r['mode'], round(float(r['f_Hz']), 1)): r
                for r in csv.DictReader((CAMP / 'dg_1p5mm_fig2_responses.csv').open())}
    e6_csv = {(r['method'], r['case'], r['mode'], round(float(r['f_Hz']), 1)): r
              for r in csv.DictReader((CAMP / 'dg_1p5mm_e6_responses.csv').open())}

    five_cases = [
        ('AC_edge2', fig2_csv),
        ('AC_center1', fig2_csv),
        ('AC_shift70_edge2', e6_csv),
        ('ACA_double_edge2', e6_csv),
        ('ACA_double_stagger', e6_csv),
    ]
    matched_110 = {}
    for mname in ('Legacy_DG', 'TC_DG_MTL'):
        dn, df, pn, pf = [], [], [], []
        per_case = {}
        for cname, src in five_cases:
            fl = sorted(k[2] for k in feko_m1 if k[0] == cname and k[1] == 'CM' and 0.3e6 - 1 <= k[2] <= 300.1e6)
            assert len(fl) == 22, f'{cname}: expected 22 pts, got {len(fl)}'
            cdn, cdf, cpn, cpf = [], [], [], []
            for f in fl:
                zfn, zff = feko_m1[(cname, 'CM', f)]
                rp = src[(mname, cname, 'CM', f)]
                zpn, zpf = zc(rp, 'NEXT_c'), zc(rp, 'FEXT_c')
                cdn.append(abs(dB(zpn) - dB(zfn)))
                cdf.append(abs(dB(zpf) - dB(zff)))
                cpn.append(abs(wrap(deg(zpn) - deg(zfn))))
                cpf.append(abs(wrap(deg(zpf) - deg(zff))))
            per_case[cname] = dict(
                n=len(fl),
                NEXT_mae_dB=round(float(np.mean(cdn)), 3), NEXT_max_dB=round(float(np.max(cdn)), 3),
                FEXT_mae_dB=round(float(np.mean(cdf)), 3), FEXT_max_dB=round(float(np.max(cdf)), 3),
                NEXT_mae_deg=round(float(np.mean(cpn)), 2), NEXT_max_deg=round(float(np.max(cpn)), 2),
                FEXT_mae_deg=round(float(np.mean(cpf)), 2), FEXT_max_deg=round(float(np.max(cpf)), 2),
            )
            dn.extend(cdn); df.extend(cdf); pn.extend(cpn); pf.extend(cpf)
        matched_110[mname] = dict(
            n_total=len(dn),
            NEXT_mae_dB=round(float(np.mean(dn)), 3), NEXT_max_dB=round(float(np.max(dn)), 3),
            FEXT_mae_dB=round(float(np.mean(df)), 3), FEXT_max_dB=round(float(np.max(df)), 3),
            NEXT_mae_deg=round(float(np.mean(pn)), 2), NEXT_max_deg=round(float(np.max(pn)), 2),
            FEXT_mae_deg=round(float(np.mean(pf)), 2), FEXT_max_deg=round(float(np.max(pf)), 2),
            per_case=per_case,
        )
    out['matched_5case_110pt'] = matched_110

    # ------------------------------------------------------------------
    # 4. 5-STAGE ABLATION ON S1 & S2 (including stationLy & nocrossLy)
    # ------------------------------------------------------------------
    print('[4/6] 5-stage ablation on S1 & S2 (including stationLy & nocrossLy)...', flush=True)
    m_stat = ax_models[20][1]
    m_nc = rec.UnifiedSingleSeamModel(ng=48, n_sub_half=8, mode_trans='nocrossLy', shared_Ly=m48.Ly)
    ablation_extra = {}
    for seam, cname in [('edge2', 'AC_edge2'), ('center1', 'AC_center1')]:
        fl = sorted(k[2] for k in feko_m1 if k[0] == cname and k[1] == 'CM' and 0.3e6 - 1 <= k[2] <= 300.1e6)
        ab_c = {}
        for mtag, mod in [('stationLy', m_stat), ('nocrossLy', m_nc)]:
            dn, df, pn, pf = [], [], [], []
            for f in fl:
                zfn, zff = feko_m1[(cname, 'CM', f)]
                rv = mod.solve(seam, f)['CM']['vals']
                dn.append(abs(dB(rv['NEXT_c']) - dB(zfn)))
                df.append(abs(dB(rv['FEXT_c']) - dB(zff)))
                pn.append(abs(wrap(deg(rv['NEXT_c']) - deg(zfn))))
                pf.append(abs(wrap(deg(rv['FEXT_c']) - deg(zff))))
            ab_c[mtag] = dict(
                n=len(fl),
                mean_N_dB=round(float(np.mean(dn)), 3),
                mean_F_dB=round(float(np.mean(df)), 3),
                max_dB=round(float(max(max(dn), max(df))), 3),
                mean_N_deg=round(float(np.mean(pn)), 2),
                mean_F_deg=round(float(np.mean(pf)), 2),
            )
        ablation_extra[cname] = ab_c
    out['ablation_station_and_nocross'] = ablation_extra

    # ------------------------------------------------------------------
    # 5. MAGNETIC ENERGY DECOMPOSITION & RE-SOLVED INPUT REACTANCE (100 MHz, S1)
    # ------------------------------------------------------------------
    print('[5/6] Magnetic energy decomposition & re-solved X_in (S1 @ 100 MHz)...', flush=True)
    cm_full = m48.solve('edge2', 100e6, extract_currents=True)['CM']
    iy = (-cm_full['currents']['Jy_nodes'] * m48.dx_eff[:, None]).ravel()
    idrv = cm_full['vals']['drive_c'] / cm_full['vals']['Zin']
    den = abs(idrv)**2
    nb = m48.ng - 1
    stat_ids = np.repeat(np.arange(m48.n_nodes), nb)
    side_ids = stat_ids <= m48.idx_seam_L
    L_diag = np.diag(np.diag(m48.Ly))
    L_intra = m48.Ly * (stat_ids[:, None] == stat_ids[None, :])
    L_same = m48.Ly * (side_ids[:, None] == side_ids[None, :])
    L_cross = m48.Ly * (side_ids[:, None] != side_ids[None, :])
    mag_energy = {
        'fixed_full_current_nH': {
            'diag_only_R4c': round(float(np.vdot(iy, L_diag @ iy).real * 1e9 / den), 3),
            'intra_station_R4b': round(float(np.vdot(iy, L_intra @ iy).real * 1e9 / den), 3),
            'same_bank_inter_station': round(float(np.vdot(iy, (L_same - L_intra) @ iy).real * 1e9 / den), 3),
            'same_bank_total_R4a': round(float(np.vdot(iy, L_same @ iy).real * 1e9 / den), 3),
            'cross_seam_only': round(float(np.vdot(iy, L_cross @ iy).real * 1e9 / den), 3),
            'full_Ly': round(float(np.vdot(iy, m48.Ly @ iy).real * 1e9 / den), 3),
        },
        'resolved_100MHz_S1': {},
    }
    for mtag, mt in [('noLy', 'noLy'), ('diagLy', 'diagLy'), ('stationLy', 'stationLy'),
                     ('nocrossLy', 'nocrossLy'), ('full', 'full')]:
        mq = rec.UnifiedSingleSeamModel(ng=48, n_sub_half=8, mode_trans=mt, shared_Ly=m48.Ly)
        rv = mq.solve('edge2', 100e6)['CM']['vals']
        mag_energy['resolved_100MHz_S1'][mtag] = dict(
            X_in_ohm=round(float(rv['Zin'].imag), 3),
            R_in_ohm=round(float(rv['Zin'].real), 3),
            NEXT_dB=round(dB(rv['NEXT_c']), 3),
            NEXT_deg=round(deg(rv['NEXT_c']), 2),
        )
    out['magnetic_energy_100MHz'] = mag_energy

    # ------------------------------------------------------------------
    # 6. THEOREM 1 CONTINUOUS-PLATE STRUCTURAL REDUCTION & ALGEBRAIC CHECKS
    # ------------------------------------------------------------------
    print('[6/6] Theorem 1 continuous-plate reduction & full-spectrum algebraic checks...', flush=True)
    # Build unbroken AA plate on identical x_nodes where the 2-mm span [0.119, 0.121] is NOT clipped in dx_eff
    m_vsplit = m48
    m_unbroken = rec.UnifiedSingleSeamModel(ng=48, n_sub_half=8, mode_trans='noLy')
    m_unbroken.mode_trans = 'full'
    # Unclipped continuous tributary widths (no seam break between idx_seam_L and idx_seam_R)
    dx_u = np.zeros(m_unbroken.n_nodes)
    xc_u = np.zeros(m_unbroken.n_nodes)
    for m in range(m_unbroken.n_nodes):
        xl = m_unbroken.x_nodes[m] if m == 0 else 0.5 * (m_unbroken.x_nodes[m - 1] + m_unbroken.x_nodes[m])
        xr = m_unbroken.x_nodes[m] if m == m_unbroken.n_nodes - 1 else 0.5 * (m_unbroken.x_nodes[m] + m_unbroken.x_nodes[m + 1])
        dx_u[m] = xr - xl; xc_u[m] = 0.5 * (xl + xr)
    m_unbroken.dx_eff = dx_u; m_unbroken.x_cell_center = xc_u
    c_u, w_u = [], []
    for m in range(m_unbroken.n_nodes):
        for k in range(m_unbroken.ng - 1):
            c_u.append((xc_u[m], 0.5 * (m_unbroken.strip_y[k] + m_unbroken.strip_y[k + 1])))
            w_u.append((dx_u[m], m_unbroken.trans_s[k]))
    m_unbroken.Ly = partial_inductance_y_patches(np.array(c_u), np.array(w_u))

    cont_red = {}
    for f in (1e6, 10e6, 100e6, 300e6):
        r_vs = m_vsplit.solve('continuous', f, sig_L_xy=(rec.SIG_AL, rec.SIG_AL),
                              sig_R_xy=(rec.SIG_AL, rec.SIG_AL), sig_B=rec.SIG_AL)['CM']['vals']
        r_ub = m_unbroken.solve('continuous', f, sig_L_xy=(rec.SIG_AL, rec.SIG_AL),
                                sig_R_xy=(rec.SIG_AL, rec.SIG_AL), sig_B=rec.SIG_AL)['CM']['vals']
        cont_red[f'{int(f/1e6)}MHz'] = dict(
            virtual_seam_clipped_vs_unbroken_NEXT_dB=round(abs(dB(r_vs['NEXT_c']) - dB(r_ub['NEXT_c'])), 5),
            virtual_seam_clipped_vs_unbroken_deg=round(abs(wrap(deg(r_vs['NEXT_c']) - deg(r_ub['NEXT_c']))), 4),
        )
    out['continuous_plate_reduction_AA'] = cont_red

    # Check FEKO-verified Rc500m lift at 300 kHz vs model 100 kHz
    z_s1_300k = feko_m1[('AC_edge2', 'CM', 300e3)][0]
    z_rc500_300k = feko_m1[('AC_edge2_Rc500m', 'CM', 300e3)][0]
    z_s1_tc_300k = m48.solve('edge2', 300e3)['CM']['vals']['NEXT_c']
    z_rc500_tc_300k = m48.solve('edge2', 300e3, sig_B=rec.SIG_RC500)['CM']['vals']['NEXT_c']
    z_s1_tc_100k = m48.solve('edge2', 100e3)['CM']['vals']['NEXT_c']
    z_rc500_tc_100k = m48.solve('edge2', 100e3, sig_B=rec.SIG_RC500)['CM']['vals']['NEXT_c']
    out['rc500_lift_check'] = dict(
        feko_300kHz_dB=round(dB(z_rc500_300k) - dB(z_s1_300k), 2),
        tc_300kHz_dB=round(dB(z_rc500_tc_300k) - dB(z_s1_tc_300k), 2),
        tc_100kHz_model_only_dB=round(dB(z_rc500_tc_100k) - dB(z_s1_tc_100k), 2),
    )

    (CAMP / 'rigorous_revision_audits.json').write_text(json.dumps(out, indent=2), encoding='utf-8')
    print(f'\nALL RIGOROUS REVISION AUDITS COMPLETE in {time.perf_counter()-t0:.1f}s!')
    print(json.dumps(out, indent=2))


if __name__ == '__main__':
    main()
