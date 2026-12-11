"""Part 3 (tiny ~10s script): Algebraic verification (exact reciprocity, passivity, KCL residual)
and exact CPU wall-clock timing on DESKTOP-730NDTB for t_g = 1.5 mm, 6061-T6 Al (24 MS/m).
"""
from pathlib import Path
import json, platform, sys, time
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


def algebraic_check_ext(mod, seam_type, f_Hz, sig_L=SIG_AL, sig_R=SIG_CF, sig_B=SIG_AL, R_load=50.0):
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

    n_y = mod.n_nodes * (mod.ng - 1)
    Z_int_diag = np.empty(n_y, dtype=complex)
    A_y = np.zeros((n_y, n_tot), dtype=float)
    row = 0
    for m in range(mod.n_nodes):
        Zs_use = Zs_Ly if m <= mod.idx_seam_L else Zs_Ry
        z_branch = Zs_use * (mod.w_g / mod.dx_eff[m])
        gid = g_ids(m)
        for k in range(mod.ng - 1):
            Z_int_diag[row] = z_branch
            A_y[row, gid[k]] = -1.0
            A_y[row, gid[k + 1]] = +1.0
            row += 1
    Z_y_mat = np.diag(Z_int_diag) + 1j * omega * mod.Ly
    # Do NOT artificially symmetrize Y_trans so reciprocity test is genuine!
    Y_trans = A_y.T @ linalg.solve(Z_y_mat, A_y)
    Y_glob += Y_trans

    Z_arm = R_load + 1j * omega * mod.L_arm
    Y_arm = 1.0 / Z_arm
    Z_gnd = 1j * omega * mod.L_gnd_lead
    if abs(Z_gnd) < 1e-9:
        Z_gnd = 1e-6
    Y_gnd_half = 0.5 / Z_gnd

    port_meta = []
    for pair in (0, 1):
        for side, m_end in enumerate((mod.idx_x02, mod.idx_x22)):
            n_node = idx_N[2 * pair + side]
            gid = g_ids(m_end)
            for cs in mod.contact_strips[pair]:
                g_node = gid[cs]
                Y_glob[n_node, n_node] += Y_gnd_half
                Y_glob[g_node, g_node] += Y_gnd_half
                Y_glob[n_node, g_node] -= Y_gnd_half
                Y_glob[g_node, n_node] -= Y_gnd_half
            wid = w_ids(m_end)
            for leg in (0, 1):
                p = 4 * pair + 2 * side + leg
                w_node = wid[2 * pair + leg]
                Y_glob[n_node, n_node] += Y_arm
                Y_glob[w_node, w_node] += Y_arm
                Y_glob[n_node, w_node] -= Y_arm
                Y_glob[w_node, n_node] -= Y_arm
                port_meta.append((p, n_node, w_node))

    reciprocity_matrix_rel = float(np.max(np.abs(Y_glob - Y_glob.T)) / np.max(np.abs(Y_glob)))

    scale = np.sqrt(np.maximum(np.abs(np.diag(Y_glob)), 1e-30))
    Y_norm = Y_glob / scale[:, None] / scale[None, :]
    lu = linalg.lu_factor(Y_norm)

    # Drive aggressor CM (ports 0,1)
    e = np.zeros(8); e[:2] = [0.5, 0.5]
    rhs = np.zeros(n_tot, dtype=complex)
    for p, n_node, w_node in port_meta:
        if e[p] != 0.0:
            rhs[w_node] += e[p] * Y_arm
            rhs[n_node] -= e[p] * Y_arm
    V = linalg.lu_solve(lu, rhs / scale) / scale
    kcl_res_rel = float(linalg.norm(Y_glob @ V - rhs) / linalg.norm(rhs))

    ip = np.zeros(8, dtype=complex)
    for p, n_node, w_node in port_meta:
        ip[p] = (e[p] + V[n_node] - V[w_node]) * Y_arm
    vp = e - R_load * ip
    p_in_W = float(0.5 * np.real(np.vdot(ip[:2], vp[:2])))

    # Drive victim CM (ports 4,5) for port-level reciprocity check
    ev = np.zeros(8); ev[4:6] = [0.5, 0.5]
    rhs_v = np.zeros(n_tot, dtype=complex)
    for p, n_node, w_node in port_meta:
        if ev[p] != 0.0:
            rhs_v[w_node] += ev[p] * Y_arm
            rhs_v[n_node] -= ev[p] * Y_arm
    Vv = linalg.lu_solve(lu, rhs_v / scale) / scale
    ipv = np.zeros(8, dtype=complex)
    for p, n_node, w_node in port_meta:
        ipv[p] = (ev[p] + Vv[n_node] - Vv[w_node]) * Y_arm
    vpv = ev - R_load * ipv

    z_12 = 0.5 * (vp[4] + vp[5]) / (ip[0] + ip[1])
    z_21 = 0.5 * (vpv[0] + vpv[1]) / (ipv[4] + ipv[5])
    reciprocity_port_rel = float(abs(z_12 - z_21) / max(abs(z_12), 1e-30))

    # Passivity: Hermitian part eigenvalues
    H = 0.5 * (Y_glob + Y_glob.conj().T)
    eigs = np.sort(linalg.eigvalsh(H))

    return dict(
        f_Hz=float(f_Hz),
        n_dof=int(n_tot),
        n_y_branches=int(n_y),
        reciprocity_matrix_rel=reciprocity_matrix_rel,
        reciprocity_port_rel=reciprocity_port_rel,
        kcl_residual_rel=kcl_res_rel,
        p_in_W=p_in_W,
        min_eig_all=float(eigs[0]),
        min_eig_nonref=float(eigs[1]),
    )


def main():
    P = Path(__file__).resolve().parent
    t0 = time.perf_counter()
    m4_tc = ExtendedTCDGModel(ng=48, n_sub_half=8, wire_h=0.004, include_transverse=True, include_Ly=True)
    m4_tc.t_g = T_G
    t_setup_single = time.perf_counter() - t0

    AL, CF = (SIG_AL, SIG_AL), (SIG_CF, SIG_CF)
    t0 = time.perf_counter()
    m_stagger = MultiSeamTCDGModel(
        [(0.079, 0.081, 'edge2', SIG_AL), (0.159, 0.161, 'center1', SIG_AL)],
        [AL, CF, AL], ng=48, target_dx=0.014, include_transverse=True, include_Ly=True
    )
    m_stagger.t_g = T_G
    t_setup_multi = time.perf_counter() - t0

    alg_checks = {}
    for f_chk in (1e6, 10e6, 100e6, 300e6):
        alg_checks[f'{int(f_chk/1e6)}MHz'] = algebraic_check_ext(m4_tc, 'edge2', f_chk)

    # Also test exact reciprocity on asymmetric 3-fastener topology (asym3) at 100 MHz!
    alg_checks['100MHz_asym3'] = algebraic_check_ext(m4_tc, 'asym3', 100e6)

    # Per-frequency wall-clock benchmark on DESKTOP-730NDTB
    m4_tc.solve('edge2', 100e6, sig_L_xy=(SIG_AL, SIG_AL), sig_R_xy=(SIG_CF, SIG_CF), sig_B=SIG_AL, R_load=50.0)
    t0 = time.perf_counter()
    for _ in range(10):
        m4_tc.solve('edge2', 100e6, sig_L_xy=(SIG_AL, SIG_AL), sig_R_xy=(SIG_CF, SIG_CF), sig_B=SIG_AL, R_load=50.0)
    t_single_s = (time.perf_counter() - t0) / 10.0

    m_stagger.solve(100e6)
    t0 = time.perf_counter()
    for _ in range(10):
        m_stagger.solve(100e6)
    t_multi_s = (time.perf_counter() - t0) / 10.0

    summary = dict(
        t_g_mm=1.5,
        sigma_Al_Sm=SIG_AL,
        sigma_CF_Sm=SIG_CF,
        algebraic_checks=alg_checks,
        timing_server_s=dict(
            setup_single_seam_s=round(t_setup_single, 3),
            setup_multi_seam_s=round(t_setup_multi, 3),
            per_freq_single_seam_s=round(t_single_s, 4),
            per_freq_multi_seam_s=round(t_multi_s, 4),
        ),
    )
    (P / 'dg_1p5mm_complete.json').write_text(json.dumps(summary, indent=2), encoding='utf-8')
    print('DG 1.5MM PART3 COMPLETE:', json.dumps(summary, indent=2), flush=True)


if __name__ == '__main__':
    main()
