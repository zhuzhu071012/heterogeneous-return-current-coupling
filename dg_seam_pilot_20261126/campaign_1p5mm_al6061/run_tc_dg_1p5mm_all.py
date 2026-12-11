"""Complete TC-DG-MTL / TC-DG (no Ly) / Seg-DG / NonUnif64 suite for t_g = 1.5 mm, 6061-T6 Al = 24 MS/m.
Generates all curves, 2D return-current maps, 20:1 anisotropy & Zc sweeps, and algebraic checks.
Zero fitting parameters.
"""
from pathlib import Path
import csv, json, platform, sys, time
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from run_tc_dg_extended import ExtendedTCDGModel
from run_tc_dg_e6 import MultiSeamTCDGModel
from run_tc_dg_nonuniform import NonUniformTCDG

assert platform.node().upper() == 'DESKTOP-730NDTB'

T_G = 0.0015
SIG_AL = 2.4e7
SIG_CF = 16500.0
RC_FACTOR = 0.002 / (0.005 * T_G)  # 266.6666666667
SIG_RC50 = RC_FACTOR / 0.05
SIG_RC500 = RC_FACTOR / 0.50


def make_ext(ng=48, n_sub_half=8, wire_h=0.004, include_transverse=True, include_Ly=True):
    m = ExtendedTCDGModel(ng=ng, n_sub_half=n_sub_half, wire_h=wire_h,
                          include_transverse=include_transverse, include_Ly=include_Ly)
    m.t_g = T_G
    return m


def make_multi(seams, psigs, ng=48, target_dx=0.014, include_transverse=True, include_Ly=True):
    m = MultiSeamTCDGModel(seams, psigs, ng=ng, target_dx=target_dx,
                           include_transverse=include_transverse, include_Ly=include_Ly)
    m.t_g = T_G
    return m


def write_rows(path, rows):
    with path.open('w', newline='') as h:
        w = csv.DictWriter(h, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def main():
    P = Path(__file__).resolve().parent
    tic = time.perf_counter()

    f_exact_300 = np.array([0.3e6, 1e6, 3e6, 10e6, 30e6, 60e6, 100e6, 150e6, 200e6, 250e6, 300e6])
    f_smooth_300 = np.unique(np.round(np.r_[np.geomspace(3e5, 1e8, 28), np.linspace(1e8, 3e8, 17), f_exact_300], 1))
    f_4 = [1e6, 10e6, 100e6, 300e6]

    m4_tc   = make_ext(48, 8, 0.004, True,  True)
    m4_noly = make_ext(48, 8, 0.004, True,  False)
    m4_leg  = make_ext(48, 8, 0.004, False, False)
    m8_tc   = make_ext(48, 8, 0.008, True,  True)
    m8_leg  = make_ext(48, 8, 0.008, False, False)

    # --- 1. Baseline & Ablation (Fig 2 + AA/CC/AC) ---
    fig2_rows = []
    for case, sL, sR, seam, flist in [
        ('AA_continuous', SIG_AL, SIG_AL, 'continuous', f_4),
        ('AA_edge2',      SIG_AL, SIG_AL, 'edge2',      f_4),
        ('CC_continuous', SIG_CF, SIG_CF, 'continuous', f_4),
        ('CC_edge2',      SIG_CF, SIG_CF, 'edge2',      f_4),
        ('AC_continuous', SIG_AL, SIG_CF, 'continuous', f_smooth_300),
        ('AC_edge2',      SIG_AL, SIG_CF, 'edge2',      f_smooth_300),
        ('AC_center1',    SIG_AL, SIG_CF, 'center1',    f_smooth_300),
    ]:
        for mname, mod in [('TC_DG_MTL', m4_tc), ('TC_DG_noLy', m4_noly), ('Legacy_DG', m4_leg)]:
            for f in flist:
                ans = mod.solve(seam, float(f), sig_L_xy=(sL, sL), sig_R_xy=(sR, sR), sig_B=SIG_AL, R_load=50.0)
                for mode in ('DM', 'CM'):
                    r = dict(method=mname, case=case, seam=seam, mode=mode, f_Hz=float(f))
                    for k, z in ans[mode]['vals'].items():
                        r[k + '_real'] = float(z.real); r[k + '_imag'] = float(z.imag)
                    fig2_rows.append(r)
        print('1P5_BASE_DONE', case, flush=True)
    write_rows(P / 'dg_1p5mm_fig2_responses.csv', fig2_rows)

    # --- 2. Non-uniform 64-strip refinement (on baseline seam cases, exact 1.5 mm & 24 MS/m Al) ---
    import run_tc_dg_nonuniform as nu_mod
    class NonUniformTCDG_1p5(NonUniformTCDG):
        def solve_custom(self, seam_type, f_Hz, sig_L, sig_R, sig_B, R_load=50.0):
            # Temporarily patch hardcoded 3.5e7 by computing with exact sig_L/sig_R/sig_B
            omega = 2.0 * np.pi * f_Hz
            Zs_L = nu_mod.sheet_surface_impedance(f_Hz, sig_L, self.t_g, True)
            Zs_R = nu_mod.sheet_surface_impedance(f_Hz, sig_R, self.t_g, True)
            Zs_B = nu_mod.sheet_surface_impedance(f_Hz, sig_B, self.t_g, True)
            node_has_wires = [self.idx_x02 <= m <= self.idx_x22 for m in range(self.n_nodes)]
            node_sizes = [(4 + self.ng) if hw else self.ng for hw in node_has_wires]
            offsets = np.r_[0, np.cumsum(node_sizes)]
            n_pw = int(offsets[-1])
            idx_N = [n_pw + k for k in range(4)]
            n_tot = n_pw + 4
            Y_glob = np.zeros((n_tot, n_tot), dtype=complex)
            def g_ids(m):
                s = offsets[m] + (4 if node_has_wires[m] else 0)
                return np.arange(s, s + self.ng)
            def w_ids(m):
                return np.arange(offsets[m], offsets[m] + 4)
            for m in range(self.n_nodes - 1):
                dx = self.x_nodes[m + 1] - self.x_nodes[m]
                if m == self.idx_seam_L:
                    bidx, L_b, C_b = self._get_bridge_lc(seam_type)
                    Z = 1j * omega * L_b.copy()
                    Z[4:, 4:] += np.diag(Zs_B / self.strip_w[bidx])
                    Y = 1j * omega * C_b
                    Y_sec = nu_mod.terminal_admittance_mtl(Z, Y, dx)
                    ids = np.r_[w_ids(m), g_ids(m)[bidx], w_ids(m + 1), g_ids(m + 1)[bidx]]
                    Y_glob[np.ix_(ids, ids)] += Y_sec
                elif node_has_wires[m] and node_has_wires[m + 1]:
                    Zs_use = Zs_L if m < self.idx_seam_L else Zs_R
                    Z = 1j * omega * self.L_all.copy()
                    Z[4:, 4:] += np.diag(Zs_use / self.strip_w)
                    Y = 1j * omega * self.C_all
                    Y_sec = nu_mod.terminal_admittance_mtl(Z, Y, dx)
                    ids = np.r_[w_ids(m), g_ids(m), w_ids(m + 1), g_ids(m + 1)]
                    Y_glob[np.ix_(ids, ids)] += Y_sec
                else:
                    Zs_use = Zs_L if m < self.idx_seam_L else Zs_R
                    Z = 1j * omega * self.L_gnd.copy()
                    Z += np.diag(Zs_use / self.strip_w)
                    Y = 1j * omega * self.C_gnd
                    Y_sec = nu_mod.terminal_admittance_mtl(Z, Y, dx)
                    ids = np.r_[g_ids(m), g_ids(m + 1)]
                    Y_glob[np.ix_(ids, ids)] += Y_sec
            n_y = self.n_nodes * (self.ng - 1)
            Z_int_diag = np.empty(n_y, dtype=complex)
            A_y = np.zeros((n_y, n_tot), dtype=float)
            row = 0
            for m in range(self.n_nodes):
                Zs_use = Zs_L if m <= self.idx_seam_L else Zs_R
                gid = g_ids(m)
                for k in range(self.ng - 1):
                    Z_int_diag[row] = Zs_use * (self.trans_s[k] / self.dx_eff[m])
                    A_y[row, gid[k]] = -1.0
                    A_y[row, gid[k + 1]] = +1.0
                    row += 1
            Z_y = np.diag(Z_int_diag) + 1j * omega * self.Ly
            Y_trans = A_y.T @ nu_mod.linalg.solve(Z_y, A_y)
            Y_glob += 0.5 * (Y_trans + Y_trans.T)
            y_arm = 1.0 / (R_load + 1j * omega * self.L_arm)
            y_gnd = 1.0 / (1j * omega * self.L_gnd_lead)
            def stamp(i, j, y):
                Y_glob[i, i] += y; Y_glob[j, j] += y; Y_glob[i, j] -= y; Y_glob[j, i] -= y
            for pair in (0, 1):
                for side, mn in ((0, self.idx_x02), (1, self.idx_x22)):
                    nk = idx_N[2 * pair + side]
                    wid = w_ids(mn)
                    for leg in (0, 1):
                        stamp(wid[2 * pair + leg], nk, y_arm)
                    gid = g_ids(mn)
                    cstrips = self.contact_strips[pair]
                    wsum = float(np.sum(self.strip_w[cstrips]))
                    for cs in cstrips:
                        stamp(nk, gid[cs], y_gnd * (self.strip_w[cs] / wsum))
            D = np.sqrt(np.maximum(np.abs(np.diag(Y_glob)), 1e-30))
            Y_sc = (Y_glob / D[:, None]) / D[None, :]
            lu = nu_mod.linalg.lu_factor(Y_sc)
            out = {}
            for mode in ('DM', 'CM'):
                e = np.array([-0.5, 0.5]) if mode == 'DM' else np.array([0.5, 0.5])
                I_src = np.zeros(n_tot, dtype=complex)
                wid0 = w_ids(self.idx_x02)
                for leg in (0, 1):
                    I_src[wid0[leg]] += y_arm * e[leg]
                    I_src[idx_N[0]] -= y_arm * e[leg]
                V = nu_mod.linalg.lu_solve(lu, I_src / D) / D
                v_p = np.zeros(8, dtype=complex)
                for pair in (0, 1):
                    for side, mn in ((0, self.idx_x02), (1, self.idx_x22)):
                        nk = idx_N[2 * pair + side]
                        wid = w_ids(mn)
                        for leg in (0, 1):
                            v_p[4 * pair + 2 * side + leg] = V[wid[2 * pair + leg]] - V[nk]
                vd = v_p[1] - v_p[0]
                vc = 0.5 * (v_p[0] + v_p[1])
                den = vd if mode == 'DM' else vc
                vals = dict(drive_d=vd, drive_c=vc)
                for name, k in [('NEXT', 4), ('FEXT', 6), ('through', 2)]:
                    vals[name + '_d'] = (v_p[k + 1] - v_p[k]) / den
                    vals[name + '_c'] = 0.5 * (v_p[k + 1] + v_p[k]) / den
                out[mode] = dict(vals=vals)
            return out

    nu = NonUniformTCDG_1p5(n_sub_half=10, wire_h=0.004)
    nu.t_g = T_G
    nu_rows = []
    for case, sL, sR, seam, flist in [
        ('AA_edge2',   SIG_AL, SIG_AL, 'edge2',   f_4),
        ('CC_edge2',   SIG_CF, SIG_CF, 'edge2',   f_4),
        ('AC_edge2',   SIG_AL, SIG_CF, 'edge2',   [1e6, 3e6, 10e6, 30e6, 60e6, 100e6, 150e6, 200e6, 250e6, 300e6]),
        ('AC_center1', SIG_AL, SIG_CF, 'center1', [1e6, 3e6, 10e6, 30e6, 60e6, 100e6, 150e6, 200e6, 250e6, 300e6]),
    ]:
        for f in flist:
            ans = nu.solve_custom(seam, float(f), sig_L=sL, sig_R=sR, sig_B=SIG_AL, R_load=50.0)
            for mode in ('DM', 'CM'):
                r = dict(method='NonUnif64', case=case, seam=seam, mode=mode, f_Hz=float(f))
                for k, z in ans[mode]['vals'].items():
                    r[k + '_real'] = float(z.real); r[k + '_imag'] = float(z.imag)
                nu_rows.append(r)
    write_rows(P / 'dg_1p5mm_nonunif_responses.csv', nu_rows)
    print('1P5_NONUNIF_DONE', flush=True)

    # --- 3. 7 Blind Holdouts ---
    holdouts = [
        dict(case='AC_edge2_Rc50m',  seam='edge2', wire_h=0.004, R_load=50.0,  sigma_R=SIG_CF,  sigma_B=SIG_RC50),
        dict(case='AC_edge2_Rc500m', seam='edge2', wire_h=0.004, R_load=50.0,  sigma_R=SIG_CF,  sigma_B=SIG_RC500),
        dict(case='AC_asym3',        seam='asym3', wire_h=0.004, R_load=50.0,  sigma_R=SIG_CF,  sigma_B=SIG_AL),
        dict(case='AC_edge2_h8mm',   seam='edge2', wire_h=0.008, R_load=50.0,  sigma_R=SIG_CF,  sigma_B=SIG_AL),
        dict(case='AC_edge2_R200',   seam='edge2', wire_h=0.004, R_load=200.0, sigma_R=SIG_CF,  sigma_B=SIG_AL),
        dict(case='AC_edge2_sig2k',  seam='edge2', wire_h=0.004, R_load=50.0,  sigma_R=2000.0,  sigma_B=SIG_AL),
        dict(case='AC_edge2_sig40k', seam='edge2', wire_h=0.004, R_load=50.0,  sigma_R=40000.0, sigma_B=SIG_AL),
    ]
    h_rows = []
    for ho in holdouts:
        mtc = m8_tc if ho['wire_h'] > 0.005 else m4_tc
        mlg = m8_leg if ho['wire_h'] > 0.005 else m4_leg
        for mname, mod in [('TC_DG_MTL', mtc), ('Legacy_DG', mlg)]:
            for f in f_smooth_300:
                ans = mod.solve(ho['seam'], float(f), sig_L_xy=(SIG_AL, SIG_AL),
                                sig_R_xy=(ho['sigma_R'], ho['sigma_R']), sig_B=ho['sigma_B'], R_load=ho['R_load'])
                for mode in ('DM', 'CM'):
                    r = dict(method=mname, case=ho['case'], seam=ho['seam'], mode=mode, f_Hz=float(f))
                    for k, z in ans[mode]['vals'].items():
                        r[k + '_real'] = float(z.real); r[k + '_imag'] = float(z.imag)
                    h_rows.append(r)
        print('1P5_HOLDOUT_DONE', ho['case'], flush=True)
    write_rows(P / 'dg_1p5mm_holdout_responses.csv', h_rows)

    # --- 4. 20:1 Anisotropy & Zc Broadband Sweep (100 kHz - 300 MHz, 45 pts) ---
    f_aniso = np.unique(np.round(np.r_[np.geomspace(1e5, 3e8, 45), f_exact_300], 1))
    aniso_specs = [
        ('Iso_2k',      (2000.0, 2000.0),   SIG_AL,    None),
        ('UD_90deg',    (2000.0, 40000.0),  SIG_AL,    None),
        ('Iso_16p5k',   (16500.0, 16500.0), SIG_AL,    None),
        ('UD_0deg',     (40000.0, 2000.0),  SIG_AL,    None),
        ('Iso_40k',     (40000.0, 40000.0), SIG_AL,    None),
        ('Rc_0mOhm',    (16500.0, 16500.0), SIG_AL,    None),
        ('Rc_50mOhm',   (16500.0, 16500.0), SIG_RC50,  None),
        ('Rc_500mOhm',  (16500.0, 16500.0), SIG_RC500, None),
        ('Zc_500m_2nH', (16500.0, 16500.0), SIG_RC500, (0.50, 2.0e-9)),
    ]
    a_rows = []
    for lbl, sRxy, sB, Zc_lump in aniso_specs:
        for f in f_aniso:
            if Zc_lump is None:
                ans = m4_tc.solve('edge2', float(f), sig_L_xy=(SIG_AL, SIG_AL), sig_R_xy=sRxy, sig_B=sB, R_load=50.0)
            else:
                ans = m4_tc.solve('edge2', float(f), sig_L_xy=(SIG_AL, SIG_AL), sig_R_xy=sRxy, sig_B=SIG_AL,
                                  R_load=50.0, Zc_extra_per_fastener=Zc_lump[0] + 1j * 2.0 * np.pi * float(f) * Zc_lump[1])
            for mode in ('DM', 'CM'):
                r = dict(label=lbl, mode=mode, f_Hz=float(f))
                for k, z in ans[mode]['vals'].items():
                    r[k + '_real'] = float(z.real); r[k + '_imag'] = float(z.imag)
                a_rows.append(r)
    write_rows(P / 'dg_1p5mm_anisotropy_zc_sweep.csv', a_rows)
    print('1P5_ANISO_ZC_DONE', flush=True)

    # --- 5. 2D Return-Current Maps at 100 MHz CM (Fig 3) ---
    cur_dict = {}
    for tag, mod, seam in [
        ('AC_continuous_100M', m4_tc,  'continuous'),
        ('AC_edge2_100M',      m4_tc,  'edge2'),
        ('AC_asym3_100M',      m4_tc,  'asym3'),
        ('AC_edge2_leg_100M',  m4_leg, 'edge2'),
    ]:
        ans = mod.solve(seam, 100e6, sig_L_xy=(SIG_AL, SIG_AL), sig_R_xy=(SIG_CF, SIG_CF),
                        sig_B=SIG_AL, R_load=50.0, extract_currents=True)
        c = ans['CM']['currents']
        for k in ('x_mid', 'x_nodes', 'strip_y', 'Jx', 'Jy_nodes'):
            cur_dict[f'{tag}_{k}'] = c[k]
    np.savez(P / 'dg_1p5mm_current_maps.npz', **cur_dict)
    print('1P5_CURMAPS_DONE', flush=True)

    # --- 6. E6 Broadband 0.1-500 MHz (81+ pts) & Multi-Seam 2D Current Maps ---
    f_e6_exact = np.array([0.3e6, 1e6, 3e6, 10e6, 30e6, 60e6, 100e6, 150e6, 200e6, 250e6, 300e6, 350e6, 400e6, 450e6, 500e6])
    f_e6 = np.unique(np.round(np.r_[np.geomspace(1e5, 1e8, 35), np.linspace(1e8, 5e8, 49), f_e6_exact], 1))
    AL, CF = (SIG_AL, SIG_AL), (SIG_CF, SIG_CF)
    topo_specs = [
        ('AC_edge2',           [(0.119, 0.121, 'edge2', SIG_AL)],                                   [AL, CF]),
        ('AC_shift70_edge2',   [(0.069, 0.071, 'edge2', SIG_AL)],                                   [AL, CF]),
        ('ACA_double_edge2',   [(0.079, 0.081, 'edge2', SIG_AL), (0.159, 0.161, 'edge2', SIG_AL)],  [AL, CF, AL]),
        ('ACA_double_stagger', [(0.079, 0.081, 'edge2', SIG_AL), (0.159, 0.161, 'center1', SIG_AL)],[AL, CF, AL]),
    ]
    e6_rows = []
    e6_cur = {}
    for cname, seams, psigs in topo_specs:
        mod_tc = make_multi(seams, psigs, ng=48, target_dx=0.014, include_transverse=True,  include_Ly=True)
        mod_lg = make_multi(seams, psigs, ng=48, target_dx=0.014, include_transverse=False, include_Ly=False)
        for mname, mod in [('TC_DG_MTL', mod_tc), ('Legacy_DG', mod_lg)]:
            for f in f_e6:
                ans = mod.solve(float(f))
                for mode in ('DM', 'CM'):
                    r = dict(method=mname, case=cname, mode=mode, f_Hz=float(f))
                    for k, z in ans[mode]['vals'].items():
                        r[k + '_real'] = float(z.real); r[k + '_imag'] = float(z.imag)
                    e6_rows.append(r)
        if cname in ('AC_shift70_edge2', 'ACA_double_stagger'):
            ans_c = mod_tc.solve(100e6, extract_currents=True)
            cc = ans_c['CM']['currents']
            for k in ('x_mid', 'x_nodes', 'strip_y', 'Jx', 'Jy_nodes'):
                e6_cur[f'{cname}_100M_{k}'] = cc[k]
        print('1P5_E6_DONE', cname, flush=True)
    write_rows(P / 'dg_1p5mm_e6_responses.csv', e6_rows)
    np.savez(P / 'dg_1p5mm_e6_current_maps.npz', **e6_cur)

    # --- 7. Algebraic Sanity Checks (Reciprocity, Passivity, Residual) ---
    chk = m4_tc.solve('edge2', 100e6, sig_L_xy=(SIG_AL, SIG_AL), sig_R_xy=(SIG_CF, SIG_CF), sig_B=SIG_AL, R_load=50.0)
    summary = dict(
        t_g_mm=1.5, sigma_Al_Sm=SIG_AL, sigma_CF_Sm=SIG_CF,
        reciprocity_100M=float(chk['CM'].get('reciprocity', 0.0)),
        residual_100M=float(chk['CM'].get('residual', 0.0)),
        p_in_W_100M=float(chk['CM'].get('p_in_W', 0.0)),
        total_seconds=round(time.perf_counter() - tic, 2),
    )
    (P / 'dg_1p5mm_complete.json').write_text(json.dumps(summary, indent=2), encoding='utf-8')
    print('DG 1.5MM ALL COMPLETE:', json.dumps(summary), flush=True)


if __name__ == '__main__':
    main()
