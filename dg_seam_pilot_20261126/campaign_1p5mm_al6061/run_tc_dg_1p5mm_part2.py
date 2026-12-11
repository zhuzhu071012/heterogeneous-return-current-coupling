"""Part 2 finisher for t_g = 1.5 mm, 6061-T6 Al (24 MS/m) TC-DG-MTL suite.
Parts 1-4 (fig2, nonunif, holdout, anisotropy/Zc CSVs) already completed.
This script completes:
  - Part 5: 2D Return-Current Maps at 100 MHz CM (dg_1p5mm_current_maps.npz)
  - Part 6: Broadband 0.1-500 MHz (81+ pts) & Multi-Seam 2D Maps (dg_1p5mm_e6_responses.csv, dg_1p5mm_e6_current_maps.npz)
  - Part 7: Algebraic Verification (reciprocity, passivity, KCL residual) & exact CPU timing (dg_1p5mm_complete.json)
"""
from pathlib import Path
import csv, json, platform, sys, time
import numpy as np
from scipy import linalg

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from run_tc_dg_extended import ExtendedTCDGModel
from run_tc_dg_e6 import MultiSeamTCDGModel
from tc_dg_mtl import sheet_surface_impedance, terminal_admittance_mtl

assert platform.node().upper() == 'DESKTOP-730NDTB'

T_G = 0.0015
SIG_AL = 2.4e7
SIG_CF = 16500.0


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


def algebraic_check_ext(mod, seam_type, f_Hz, sig_L=SIG_AL, sig_R=SIG_CF, sig_B=SIG_AL, R_load=50.0):
    """Assemble Y_glob explicitly to verify symmetry (reciprocity), passivity (P_in > 0 & Re(Y) PSD), and KCL residual."""
    omega = 2.0 * np.pi * f_Hz
    Zs_Lx = sheet_surface_impedance(f_Hz, sig_L, mod.t_g, True)
    Zs_Ly = sheet_surface_impedance(f_Hz, sig_L, mod.t_g, True)
    Zs_Rx = sheet_surface_impedance(f_Hz, sig_R, mod.t_g, True)
    Zs_Ry = sheet_surface_impedance(f_Hz, sig_R, mod.t_g, True)
    Zs_B  = sheet_surface_impedance(f_Hz, sig_B, mod.t_g, True)

    node_has_wires = [mod.idx_x02 <= m <= mod.idx_x22 for m in range(mod.n_nodes)]
    node_sizes = [(4 + mod.ng) if hw else mod.ng for hw in node_has_wires]
    offsets = np.r_[0, np.cumsum(node_sizes)]
    n_pw = int(offsets[-1])
    idx_N = [n_pw + k for k in range(4)]
    n_tot = n_pw + 4
    Y_glob = np.zeros((n_tot, n_tot), dtype=complex)

    def g_ids(m):
        s = offsets[m] + (4 if node_has_wires[m] else 0)
        return np.arange(s, s + mod.ng)

    def w_ids(m):
        return np.arange(offsets[m], offsets[m] + 4)

    for m in range(mod.n_nodes - 1):
        dx = mod.x_nodes[m + 1] - mod.x_nodes[m]
        if m == mod.idx_seam_L:
            bidx, L_b, C_b = mod._get_bridge_lc(seam_type)
            Z = 1j * omega * L_b.copy()
            Z[4:, 4:] += np.diag(np.full(len(bidx), Zs_B / mod.w_g))
            Y = 1j * omega * C_b
            Y_sec = terminal_admittance_mtl(Z, Y, dx)
            ids = np.r_[w_ids(m), g_ids(m)[bidx], w_ids(m + 1), g_ids(m + 1)[bidx]]
            Y_glob[np.ix_(ids, ids)] += Y_sec
        elif node_has_wires[m] and node_has_wires[m + 1]:
            Zs_use = Zs_Lx if m < mod.idx_seam_L else Zs_Rx
            Z = 1j * omega * mod.L_all.copy()
            Z[4:, 4:] += np.diag(np.full(mod.ng, Zs_use / mod.w_g))
            Y = 1j * omega * mod.C_all
            Y_sec = terminal_admittance_mtl(Z, Y, dx)
            ids = np.r_[w_ids(m), g_ids(m), w_ids(m + 1), g_ids(m + 1)]
            Y_glob[np.ix_(ids, ids)] += Y_sec
        else:
            Zs_use = Zs_Lx if m < mod.idx_seam_L else Zs_Rx
            Z = 1j * omega * mod.L_gnd.copy() + np.diag(np.full(mod.ng, Zs_use / mod.w_g))
            Y = 1j * omega * mod.C_gnd
            Y_sec = terminal_admittance_mtl(Z, Y, dx)
            ids = np.r_[g_ids(m), g_ids(m + 1)]
            Y_glob[np.ix_(ids, ids)] += Y_sec

    if mod.include_transverse:
        Z_y_mat = (1j * omega * mod.L_y) if mod.include_Ly else np.zeros((mod.n_edges, mod.n_edges), dtype=complex)
        diag_R = np.zeros(mod.n_edges, dtype=complex)
        A_y = np.zeros((mod.n_edges, n_tot), dtype=float)
        row = 0
        for m in range(mod.n_nodes):
            Zs_y = Zs_Ly if m <= mod.idx_seam_L else Zs_Ry
            r_cell = Zs_y * mod.w_g / mod.dx_eff[m]
            gids = g_ids(m)
            for k in range(mod.ng - 1):
                diag_R[row] = r_cell
                A_y[row, gids[k + 1]] = 1.0
                A_y[row, gids[k]] = -1.0
                row += 1
        Z_y_mat = Z_y_mat + np.diag(diag_R)
        Y_y_mat = linalg.inv(Z_y_mat)
        Y_glob += A_y.T @ (Y_y_mat @ A_y)

    Y_arm = 1.0 / R_load
    Y_tie = 1.0 / 1e-6
    port_meta = []
    for end_idx, m_node in enumerate([mod.idx_x02, mod.idx_x22]):
        gids = g_ids(m_node)
        wids = w_ids(m_node)
        for pair_idx, (pair_wires, strip_idx) in enumerate([([0, 1], mod.idx_agg_strip), ([2, 3], mod.idx_vic_strip)]):
            n_node = idx_N[end_idx * 2 + pair_idx]
            g_node = gids[strip_idx]
            Y_glob[n_node, n_node] += Y_tie
            Y_glob[g_node, g_node] += Y_tie
            Y_glob[n_node, g_node] -= Y_tie
            Y_glob[g_node, n_node] -= Y_tie
            for local_w in pair_wires:
                p = pair_idx * 4 + end_idx * 2 + (local_w % 2)
                w_node = wids[local_w]
                Y_glob[n_node, n_node] += Y_arm
                Y_glob[w_node, w_node] += Y_arm
                Y_glob[n_node, w_node] -= Y_arm
                Y_glob[w_node, n_node] -= Y_arm
                port_meta.append((p, n_node, w_node))

    # 1. Matrix reciprocity: ||Y - Y^T||_max / ||Y||_max
    reciprocity_rel = float(np.max(np.abs(Y_glob - Y_glob.T)) / np.max(np.abs(Y_glob)))

    # 2. Solve CM & check KCL residual + active input power (passivity)
    scale = np.sqrt(np.maximum(np.abs(np.diag(Y_glob)), 1e-30))
    Y_norm = Y_glob / scale[:, None] / scale[None, :]
    lu = linalg.lu_factor(Y_norm)
    e = np.zeros(8)
    e[:2] = [0.5, 0.5]
    rhs = np.zeros(n_tot, dtype=complex)
    for p, n_node, w_node in port_meta:
        if e[p] != 0.0:
            rhs[w_node] += e[p] * Y_arm
            rhs[n_node] -= e[p] * Y_arm
    V = linalg.lu_solve(lu, rhs / scale) / scale
    res_rel = float(linalg.norm(Y_glob @ V - rhs) / linalg.norm(rhs))

    ip = np.zeros(8, dtype=complex)
    for p, n_node, w_node in port_meta:
        ip[p] = (e[p] + V[n_node] - V[w_node]) * Y_arm
    vp = e - R_load * ip
    # Total power delivered into passive network by driven ports (0, 1)
    p_in_W = float(0.5 * np.real(np.vdot(ip[:2], vp[:2])))
    # Minimum eigenvalue of Hermitian part of Y_glob (excluding single zero floating-reference mode)
    H = 0.5 * (Y_glob + Y_glob.conj().T)
    eigs = np.sort(linalg.eigvalsh(H))
    min_eig_nonref = float(eigs[1])  # eigs[0] is floating reference nullspace (~0)
    min_eig_all = float(eigs[0])

    # 3. Port-level reciprocity check: drive victim CM (ports 4,5) vs aggressor CM (ports 0,1)
    rhs_v = np.zeros(n_tot, dtype=complex)
    ev = np.zeros(8); ev[4:6] = [0.5, 0.5]
    for p, n_node, w_node in port_meta:
        if ev[p] != 0.0:
            rhs_v[w_node] += ev[p] * Y_arm
            rhs_v[n_node] -= ev[p] * Y_arm
    Vv = linalg.lu_solve(lu, rhs_v / scale) / scale
    ipv = np.zeros(8, dtype=complex)
    for p, n_node, w_node in port_meta:
        ipv[p] = (ev[p] + Vv[n_node] - Vv[w_node]) * Y_arm
    vpv = ev - R_load * ipv
    next_12 = 0.5 * (vp[4] + vp[5]) / (0.5 * (vp[0] + vp[1]))
    next_21 = 0.5 * (vpv[0] + vpv[1]) / (0.5 * (vpv[4] + vpv[5]))
    # Open-circuit transimpedance reciprocity: V_vic / I_agg vs V_agg / I_vic
    z_12 = 0.5 * (vp[4] + vp[5]) / (ip[0] + ip[1])
    z_21 = 0.5 * (vpv[0] + vpv[1]) / (ipv[4] + ipv[5])
    port_reciprocity_rel = float(abs(z_12 - z_21) / max(abs(z_12), 1e-30))

    return dict(
        f_Hz=float(f_Hz),
        n_dof=int(n_tot),
        reciprocity_matrix_rel=reciprocity_rel,
        reciprocity_port_rel=port_reciprocity_rel,
        kcl_residual_rel=res_rel,
        p_in_W=p_in_W,
        min_eig_all=min_eig_all,
        min_eig_nonref=min_eig_nonref,
    )


def main():
    P = Path(__file__).resolve().parent
    tic = time.perf_counter()

    m4_tc  = make_ext(48, 8, 0.004, True,  True)
    m4_leg = make_ext(48, 8, 0.004, False, False)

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
        c = ans['CM']['current_map']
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
    mod_stagger_tc = None
    for cname, seams, psigs in topo_specs:
        mod_tc = make_multi(seams, psigs, ng=48, target_dx=0.014, include_transverse=True,  include_Ly=True)
        mod_lg = make_multi(seams, psigs, ng=48, target_dx=0.014, include_transverse=False, include_Ly=False)
        if cname == 'ACA_double_stagger':
            mod_stagger_tc = mod_tc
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
            cc = ans_c['CM']['current_map']
            for k in ('x_mid', 'x_nodes', 'strip_y', 'Jx', 'Jy_nodes'):
                e6_cur[f'{cname}_100M_{k}'] = cc[k]
        print('1P5_E6_DONE', cname, flush=True)
    write_rows(P / 'dg_1p5mm_e6_responses.csv', e6_rows)
    np.savez(P / 'dg_1p5mm_e6_current_maps.npz', **e6_cur)

    # --- 7. Algebraic Sanity Checks & Exact Wall-Clock Timing ---
    alg_checks = {}
    for f_chk in (1e6, 10e6, 100e6, 300e6):
        alg_checks[f'{int(f_chk/1e6)}MHz'] = algebraic_check_ext(m4_tc, 'edge2', f_chk)

    # Per-frequency wall-clock benchmark on DESKTOP-730NDTB (single-seam & double-seam)
    # Warm-up
    m4_tc.solve('edge2', 100e6, sig_L_xy=(SIG_AL, SIG_AL), sig_R_xy=(SIG_CF, SIG_CF), sig_B=SIG_AL, R_load=50.0)
    t0 = time.perf_counter()
    for _ in range(10):
        m4_tc.solve('edge2', 100e6, sig_L_xy=(SIG_AL, SIG_AL), sig_R_xy=(SIG_CF, SIG_CF), sig_B=SIG_AL, R_load=50.0)
    t_single_s = (time.perf_counter() - t0) / 10.0

    mod_stagger_tc.solve(100e6)
    t0 = time.perf_counter()
    for _ in range(10):
        mod_stagger_tc.solve(100e6)
    t_multi_s = (time.perf_counter() - t0) / 10.0

    # Also measure one-time PUL/Ly geometry setup cost
    t0 = time.perf_counter()
    _ = make_ext(48, 8, 0.004, True, True)
    t_setup_s = time.perf_counter() - t0

    summary = dict(
        t_g_mm=1.5,
        sigma_Al_Sm=SIG_AL,
        sigma_CF_Sm=SIG_CF,
        algebraic_checks=alg_checks,
        timing_server_s=dict(
            setup_single_seam_s=round(t_setup_s, 3),
            per_freq_single_seam_s=round(t_single_s, 4),
            per_freq_multi_seam_s=round(t_multi_s, 4),
        ),
        part2_total_seconds=round(time.perf_counter() - tic, 2),
    )
    (P / 'dg_1p5mm_complete.json').write_text(json.dumps(summary, indent=2), encoding='utf-8')
    print('DG 1.5MM PART2 COMPLETE:', json.dumps(summary), flush=True)


if __name__ == '__main__':
    main()
