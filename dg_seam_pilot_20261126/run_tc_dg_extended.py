"""Step 3b: Extended TC-DG-MTL — 2D return-current field extraction, fastener contact impedance Z_c,
anisotropic CFRP (sigma_x != sigma_y), and blind holdout predictions (zero fitting parameters).
"""
from pathlib import Path
import csv, json, platform, time
import numpy as np
from scipy import linalg

from tc_dg_mtl import (
    MU0, EPS0,
    partial_inductance_y_patches,
    build_section_lc,
    sheet_surface_impedance,
    terminal_admittance_mtl,
)

assert platform.node().upper() == 'DESKTOP-730NDTB'


class ExtendedTCDGModel:
    """TC-DG-MTL supporting arbitrary wire height, loads, asymmetric fasteners,
    fastener contact impedance Z_c (sheet or lumped), anisotropic conductivity (sigma_x, sigma_y),
    and full 2D plate surface current (Jx, Jy) reconstruction.
    """

    def __init__(self, ng=48, n_sub_half=8, wire_h=0.004, include_transverse=True, include_Ly=True):
        self.W = 0.120
        self.t_g = 0.0013
        self.ng = ng
        self.w_g = self.W / ng
        self.strip_y = -0.5 * self.W + (np.arange(ng) + 0.5) * self.w_g
        self.wire_y = np.array([-0.0111, -0.0089, 0.0089, 0.0111])
        self.wire_h = wire_h
        self.wire_r = 0.00055
        self.arm_r = 0.000055
        self.include_transverse = include_transverse
        self.include_Ly = include_Ly

        u = np.linspace(0.0, 1.0, n_sub_half + 1)
        s_grid = 0.5 * (1.0 - np.cos(np.pi * u))
        x_left_active = 0.02 + (0.119 - 0.02) * s_grid
        x_right_active = 0.121 + (0.22 - 0.121) * s_grid
        self.x_nodes = np.r_[0.0, x_left_active, x_right_active, 0.24]
        self.idx_x02 = 1
        self.idx_seam_L = 1 + n_sub_half
        self.idx_seam_R = 2 + n_sub_half
        self.idx_x22 = 2 + 2 * n_sub_half
        self.n_nodes = len(self.x_nodes)

        self.L_all, self.C_all = build_section_lc(self.wire_y, self.wire_h, self.wire_r, self.strip_y, self.w_g, True)
        self.L_gnd, self.C_gnd = build_section_lc(self.wire_y, self.wire_h, self.wire_r, self.strip_y, self.w_g, False)

        self.dx_eff = np.zeros(self.n_nodes)
        for m in range(self.n_nodes):
            dl = (self.x_nodes[m] - self.x_nodes[m - 1]) if (m > 0 and m != self.idx_seam_R) else 0.0
            dr = (self.x_nodes[m + 1] - self.x_nodes[m]) if (m < self.n_nodes - 1 and m != self.idx_seam_L) else 0.0
            self.dx_eff[m] = 0.5 * (dl + dr)

        self.Ly = None
        if self.include_transverse and self.include_Ly:
            centers, widths = [], []
            for m in range(self.n_nodes):
                xm, dxm = self.x_nodes[m], self.dx_eff[m]
                if m == 0:
                    xc = 0.5 * dxm
                elif m == self.idx_seam_L:
                    xc = 0.119 - 0.5 * dxm
                elif m == self.idx_seam_R:
                    xc = 0.121 + 0.5 * dxm
                elif m == self.n_nodes - 1:
                    xc = 0.24 - 0.5 * dxm
                else:
                    xc = xm
                for k in range(self.ng - 1):
                    yc = 0.5 * (self.strip_y[k] + self.strip_y[k + 1])
                    centers.append((xc, yc))
                    widths.append((dxm, self.w_g))
            self.Ly = partial_inductance_y_patches(np.array(centers), np.array(widths))

        self.L_arm = (MU0 * 0.0011 / (2.0 * np.pi)) * (np.log(2.0 * 0.0011 / self.arm_r) - 1.0)
        self.L_gnd_lead = (MU0 * self.wire_h / (2.0 * np.pi)) * (np.log(2.0 * self.wire_h / self.arm_r) - 1.0)

        self.contact_strips = {
            0: np.argsort(np.abs(self.strip_y - (-0.01)))[:2],
            1: np.argsort(np.abs(self.strip_y - (+0.01)))[:2],
        }
        self._bridge_lc_cache = {}

    def bridge_indices(self, seam_type):
        if seam_type == 'continuous':
            return np.arange(self.ng)
        elif seam_type == 'edge2':
            return np.flatnonzero(((self.strip_y > -0.0425) & (self.strip_y < -0.0375)) |
                                  ((self.strip_y > 0.0375) & (self.strip_y < 0.0425)))
        elif seam_type == 'center1':
            return np.flatnonzero((self.strip_y > -0.0025) & (self.strip_y < 0.0025))
        elif seam_type == 'asym3':
            return np.flatnonzero(((self.strip_y > -0.0475) & (self.strip_y < -0.0425)) |
                                  ((self.strip_y > 0.0075) & (self.strip_y < 0.0125)) |
                                  ((self.strip_y > 0.0425) & (self.strip_y < 0.0475)))
        else:
            raise ValueError(seam_type)

    def _get_bridge_lc(self, seam_type):
        if seam_type not in self._bridge_lc_cache:
            bidx = self.bridge_indices(seam_type)
            L_b, C_b = build_section_lc(self.wire_y, self.wire_h, self.wire_r, self.strip_y[bidx], self.w_g, True)
            self._bridge_lc_cache[seam_type] = (bidx, L_b, C_b)
        return self._bridge_lc_cache[seam_type]

    def solve(
        self,
        seam_type,
        f_Hz,
        sig_L_xy=(3.5e7, 3.5e7),
        sig_R_xy=(16500.0, 16500.0),
        sig_B=3.5e7,
        R_load=50.0,
        Zc_extra_per_fastener=0.0,
        extract_currents=False,
    ):
        """Solve DM & CM with anisotropic (sigma_x, sigma_y) on L/R and optional fastener Z_c."""
        omega = 2.0 * np.pi * f_Hz
        Zs_Lx = sheet_surface_impedance(f_Hz, sig_L_xy[0], self.t_g, True)
        Zs_Ly = sheet_surface_impedance(f_Hz, sig_L_xy[1], self.t_g, True)
        Zs_Rx = sheet_surface_impedance(f_Hz, sig_R_xy[0], self.t_g, True)
        Zs_Ry = sheet_surface_impedance(f_Hz, sig_R_xy[1], self.t_g, True)
        Zs_B = sheet_surface_impedance(f_Hz, sig_B, self.t_g, True)

        node_has_wires = [1 <= m <= self.idx_x22 for m in range(self.n_nodes)]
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

        span_records = []
        for m in range(self.n_nodes - 1):
            dx = self.x_nodes[m + 1] - self.x_nodes[m]
            if m == self.idx_seam_L:
                if seam_type == 'continuous':
                    Zs_use = 0.5 * (Zs_Lx + Zs_Rx)
                    Z = 1j * omega * self.L_all.copy()
                    Z[4:, 4:] += (Zs_use / self.w_g) * np.eye(self.ng)
                    Y = 1j * omega * self.C_all
                    Y_sec = terminal_admittance_mtl(Z, Y, dx)
                    ids = np.r_[w_ids(m), g_ids(m), w_ids(m + 1), g_ids(m + 1)]
                    Y_glob[np.ix_(ids, ids)] += Y_sec
                    span_records.append((m, 'all', np.arange(self.ng), ids, Y_sec))
                else:
                    bidx, L_b, C_b = self._get_bridge_lc(seam_type)
                    nb = len(bidx)
                    # Optional extra lumped Zc per 5mm fastener (each 5mm fastener = 2 strips in parallel -> 2*Zc per strip, distributed over dx=2mm)
                    z_extra_pul = (2.0 * Zc_extra_per_fastener) / dx
                    Z = 1j * omega * L_b.copy()
                    Z[4:, 4:] += (Zs_B / self.w_g + z_extra_pul) * np.eye(nb)
                    Y = 1j * omega * C_b
                    Y_sec = terminal_admittance_mtl(Z, Y, dx)
                    ids = np.r_[w_ids(m), g_ids(m)[bidx], w_ids(m + 1), g_ids(m + 1)[bidx]]
                    Y_glob[np.ix_(ids, ids)] += Y_sec
                    span_records.append((m, 'bridge', bidx, ids, Y_sec))
            elif node_has_wires[m] and node_has_wires[m + 1]:
                Zs_use = Zs_Lx if m < self.idx_seam_L else Zs_Rx
                Z = 1j * omega * self.L_all.copy()
                Z[4:, 4:] += (Zs_use / self.w_g) * np.eye(self.ng)
                Y = 1j * omega * self.C_all
                Y_sec = terminal_admittance_mtl(Z, Y, dx)
                ids = np.r_[w_ids(m), g_ids(m), w_ids(m + 1), g_ids(m + 1)]
                Y_glob[np.ix_(ids, ids)] += Y_sec
                span_records.append((m, 'all', np.arange(self.ng), ids, Y_sec))
            else:
                Zs_use = Zs_Lx if m < self.idx_seam_L else Zs_Rx
                Z = 1j * omega * self.L_gnd.copy()
                Z += (Zs_use / self.w_g) * np.eye(self.ng)
                Y = 1j * omega * self.C_gnd
                Y_sec = terminal_admittance_mtl(Z, Y, dx)
                ids = np.r_[g_ids(m), g_ids(m + 1)]
                Y_glob[np.ix_(ids, ids)] += Y_sec
                span_records.append((m, 'gnd', np.arange(self.ng), ids, Y_sec))

        Z_y_mat = None
        A_y = None
        if self.include_transverse:
            n_y = self.n_nodes * (self.ng - 1)
            Z_int_diag = np.empty(n_y, dtype=complex)
            A_y = np.zeros((n_y, n_tot), dtype=float)
            row = 0
            for m in range(self.n_nodes):
                Zs_use = Zs_Ly if m <= self.idx_seam_L else Zs_Ry
                z_branch = Zs_use * (self.w_g / self.dx_eff[m])
                gid = g_ids(m)
                for k in range(self.ng - 1):
                    Z_int_diag[row] = z_branch
                    A_y[row, gid[k]] = -1.0
                    A_y[row, gid[k + 1]] = +1.0
                    row += 1
            Z_y_mat = np.diag(Z_int_diag) + (1j * omega * self.Ly if self.include_Ly else 0.0)
            Y_trans = A_y.T @ linalg.solve(Z_y_mat, A_y)
            Y_glob += 0.5 * (Y_trans + Y_trans.T)
        else:
            Rg = 0.001
            Y_star = (np.eye(self.ng) - np.ones((self.ng, self.ng)) / self.ng) / Rg
            for m in (0, self.n_nodes - 1):
                gid = g_ids(m)
                Y_glob[np.ix_(gid, gid)] += Y_star

        Z_arm = R_load + 1j * omega * self.L_arm
        Y_arm = 1.0 / Z_arm
        Z_gnd = 1j * omega * self.L_gnd_lead
        if abs(Z_gnd) < 1e-9:
            Z_gnd = 1e-6
        Y_gnd_half = 0.5 / Z_gnd

        port_meta = []
        for pair in (0, 1):
            for side, m_end in enumerate((self.idx_x02, self.idx_x22)):
                n_node = idx_N[2 * pair + side]
                gid = g_ids(m_end)
                for cs in self.contact_strips[pair]:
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

        scale = np.sqrt(np.maximum(np.abs(np.diag(Y_glob)), 1e-30))
        Y_norm = Y_glob / scale[:, None] / scale[None, :]
        lu = linalg.lu_factor(Y_norm)

        results = {}
        for mode in ('DM', 'CM'):
            e = np.zeros(8)
            e[:2] = [-0.5, 0.5] if mode == 'DM' else [0.5, 0.5]
            rhs = np.zeros(n_tot, dtype=complex)
            for p, n_node, w_node in port_meta:
                if e[p] != 0.0:
                    rhs[w_node] += e[p] * Y_arm
                    rhs[n_node] -= e[p] * Y_arm
            V = linalg.lu_solve(lu, rhs / scale) / scale
            ip = np.zeros(8, dtype=complex)
            for p, n_node, w_node in port_meta:
                ip[p] = (e[p] + V[n_node] - V[w_node]) * Y_arm
            vp = e - R_load * ip
            vd = vp[1] - vp[0]
            vc = 0.5 * (vp[0] + vp[1])
            den = vd if mode == 'DM' else vc
            Zin = den / ((ip[1] - ip[0]) / 2.0 if mode == 'DM' else (ip[0] + ip[1]))
            vals = dict(drive_d=vd, drive_c=vc, Zin=Zin)
            for name, k in [('NEXT', 4), ('FEXT', 6), ('through', 2)]:
                vals[name + '_d'] = (vp[k + 1] - vp[k]) / den
                vals[name + '_c'] = 0.5 * (vp[k + 1] + vp[k]) / den

            cur_map = None
            if extract_currents:
                # Reconstruct Jx (n_spans x ng) at span midpoints and Jy (n_nodes x (ng-1)) at node edges
                x_mid = 0.5 * (self.x_nodes[:-1] + self.x_nodes[1:])
                Jx = np.zeros((len(x_mid), self.ng), dtype=complex)
                for m, stype, bidx, ids, Y_sec in span_records:
                    I_port = Y_sec @ V[ids]
                    n_half = len(ids) // 2
                    # I_port[:n_half] enters span at left (+x); I_port[n_half:] enters span at right (-x)
                    I_avg = 0.5 * (I_port[:n_half] - I_port[n_half:])
                    if stype == 'gnd':
                        Jx[m, :] = I_avg / self.w_g
                    else:
                        Jx[m, bidx] = I_avg[4:] / self.w_g

                Jy_nodes = np.zeros((self.n_nodes, self.ng - 1), dtype=complex)
                if self.include_transverse:
                    I_y = linalg.solve(Z_y_mat, A_y @ V).reshape(self.n_nodes, self.ng - 1)
                    # Note: A_y = V_{k+1} - V_k, so I_y = (V_{k+1}-V_k)/Z_y flows from k+1 -> k (-y direction!)
                    # Positive +y current is -I_y!
                    Jy_nodes = (-I_y) / self.dx_eff[:, None]
                cur_map = dict(x_mid=x_mid, x_nodes=self.x_nodes, strip_y=self.strip_y,
                               Jx=Jx, Jy_nodes=Jy_nodes)

            results[mode] = dict(vals=vals, current_map=cur_map)
        return results


def main():
    P = Path(__file__).resolve().parent
    tic = time.perf_counter()
    freqs = [1e6, 10e6, 100e6, 300e6]

    # Build models (h=4mm and h=8mm)
    m4 = ExtendedTCDGModel(ng=48, n_sub_half=8, wire_h=0.004, include_transverse=True, include_Ly=True)
    m4_leg = ExtendedTCDGModel(ng=48, n_sub_half=8, wire_h=0.004, include_transverse=False, include_Ly=False)
    m8 = ExtendedTCDGModel(ng=48, n_sub_half=8, wire_h=0.008, include_transverse=True, include_Ly=True)
    m8_leg = ExtendedTCDGModel(ng=48, n_sub_half=8, wire_h=0.008, include_transverse=False, include_Ly=False)

    # --- Part A: Blind holdout predictions matching run_feko_holdout.py ---
    holdouts = [
        dict(case='AC_edge2_Rc50m',  seam='edge2', wire_h=0.004, R_load=50.0,  sigma_R=16500.0, sigma_B=307.6923076923 / 0.05),
        dict(case='AC_edge2_Rc500m', seam='edge2', wire_h=0.004, R_load=50.0,  sigma_R=16500.0, sigma_B=307.6923076923 / 0.50),
        dict(case='AC_asym3',        seam='asym3', wire_h=0.004, R_load=50.0,  sigma_R=16500.0, sigma_B=3.5e7),
        dict(case='AC_edge2_h8mm',   seam='edge2', wire_h=0.008, R_load=50.0,  sigma_R=16500.0, sigma_B=3.5e7),
        dict(case='AC_edge2_R200',   seam='edge2', wire_h=0.004, R_load=200.0, sigma_R=16500.0, sigma_B=3.5e7),
        dict(case='AC_edge2_sig2k',  seam='edge2', wire_h=0.004, R_load=50.0,  sigma_R=2000.0,  sigma_B=3.5e7),
        dict(case='AC_edge2_sig40k', seam='edge2', wire_h=0.004, R_load=50.0,  sigma_R=40000.0, sigma_B=3.5e7),
    ]
    h_rows = []
    t_hold = time.perf_counter()
    for h in holdouts:
        mod_tc = m8 if h['wire_h'] > 0.005 else m4
        mod_lg = m8_leg if h['wire_h'] > 0.005 else m4_leg
        for mname, mod in [('TC_DG_MTL', mod_tc), ('Legacy_DG', mod_lg)]:
            for f in freqs:
                ans = mod.solve(
                    h['seam'], f,
                    sig_L_xy=(3.5e7, 3.5e7),
                    sig_R_xy=(h['sigma_R'], h['sigma_R']),
                    sig_B=h['sigma_B'],
                    R_load=h['R_load'],
                )
                for mode in ('DM', 'CM'):
                    r = dict(method=mname, case=h['case'], seam=h['seam'], mode=mode, f_Hz=f)
                    for k, z in ans[mode]['vals'].items():
                        r[k + '_real'] = float(z.real)
                        r[k + '_imag'] = float(z.imag)
                    h_rows.append(r)
    t_hold_s = time.perf_counter() - t_hold

    with (P / 'dg_holdout_responses.csv').open('w', newline='') as f_out:
        w = csv.DictWriter(f_out, fieldnames=list(h_rows[0]))
        w.writeheader()
        w.writerows(h_rows)

    # --- Part B: CFRP Anisotropy & Contact Impedance Parametric Sweep (dense 35-pt log sweep 100kHz-300MHz) ---
    f_dense = np.geomspace(1e5, 3e8, 35)
    aniso_specs = [
        ('Iso_16p5k',  (16500.0, 16500.0), 3.5e7, 0.0),
        ('Iso_2k',     (2000.0,  2000.0),  3.5e7, 0.0),
        ('Iso_40k',    (40000.0, 40000.0), 3.5e7, 0.0),
        ('UD_0deg',    (40000.0, 2000.0),  3.5e7, 0.0),   # fibers along x (wires), low transverse sigma_y
        ('UD_90deg',   (2000.0,  40000.0), 3.5e7, 0.0),   # fibers along y (transverse), high transverse sigma_y
        ('Rc_0mOhm',   (16500.0, 16500.0), 3.5e7, 0.0),
        ('Rc_50mOhm',  (16500.0, 16500.0), 307.6923076923 / 0.05, 0.0),
        ('Rc_500mOhm', (16500.0, 16500.0), 307.6923076923 / 0.50, 0.0),
        ('Zc_500m_2nH',(16500.0, 16500.0), 3.5e7, 'lumped_500m_2nH'),
    ]
    a_rows = []
    t_aniso = time.perf_counter()
    for label, sR, sB, extra in aniso_specs:
        for f in f_dense:
            zc_ex = (0.5 + 1j * 2.0 * np.pi * f * 2e-9) if extra == 'lumped_500m_2nH' else 0.0
            ans = m4.solve('edge2', float(f), sig_L_xy=(3.5e7, 3.5e7), sig_R_xy=sR, sig_B=sB,
                           R_load=50.0, Zc_extra_per_fastener=zc_ex)
            for mode in ('CM', 'DM'):
                r = dict(label=label, mode=mode, f_Hz=float(f))
                for k, z in ans[mode]['vals'].items():
                    r[k + '_real'] = float(z.real)
                    r[k + '_imag'] = float(z.imag)
                a_rows.append(r)
    t_aniso_s = time.perf_counter() - t_aniso

    with (P / 'dg_anisotropy_zc_sweep.csv').open('w', newline='') as f_out:
        w = csv.DictWriter(f_out, fieldnames=list(a_rows[0]))
        w.writeheader()
        w.writerows(a_rows)

    # --- Part C: Extract 2D Return-Current Fields for Visualization (CM @ 10 MHz & 100 MHz) ---
    # Use a finer uniform-ish grid n_sub_half=14 so 2D streamlines look razor-sharp!
    m_viz = ExtendedTCDGModel(ng=48, n_sub_half=14, wire_h=0.004, include_transverse=True, include_Ly=True)
    m_viz_leg = ExtendedTCDGModel(ng=48, n_sub_half=14, wire_h=0.004, include_transverse=False, include_Ly=False)

    cur_arrays = {}
    viz_cases = [
        ('AC_continuous_100M', m_viz,     'continuous', 100e6, (16500.0, 16500.0)),
        ('AC_edge2_100M',      m_viz,     'edge2',      100e6, (16500.0, 16500.0)),
        ('AC_center1_100M',    m_viz,     'center1',    100e6, (16500.0, 16500.0)),
        ('AC_asym3_100M',      m_viz,     'asym3',      100e6, (16500.0, 16500.0)),
        ('AC_edge2_leg_100M',  m_viz_leg, 'edge2',      100e6, (16500.0, 16500.0)),
        ('AC_edge2_UD0_1M',    m_viz,     'edge2',      1e6,   (40000.0, 2000.0)),
        ('AC_edge2_UD90_1M',   m_viz,     'edge2',      1e6,   (2000.0,  40000.0)),
    ]
    for tag, mod, seam, f, sR in viz_cases:
        ans = mod.solve(seam, f, sig_L_xy=(3.5e7, 3.5e7), sig_R_xy=sR, sig_B=3.5e7, extract_currents=True)
        cm = ans['CM']['current_map']
        cur_arrays[tag + '_x_mid'] = cm['x_mid']
        cur_arrays[tag + '_x_nodes'] = cm['x_nodes']
        cur_arrays[tag + '_strip_y'] = cm['strip_y']
        cur_arrays[tag + '_Jx'] = cm['Jx']
        cur_arrays[tag + '_Jy_nodes'] = cm['Jy_nodes']

    np.savez_compressed(P / 'dg_current_maps.npz', **cur_arrays)
    summary = dict(
        holdout_rows=len(h_rows),
        holdout_seconds=round(t_hold_s, 3),
        anisotropy_zc_rows=len(a_rows),
        anisotropy_zc_seconds=round(t_aniso_s, 3),
        total_seconds=round(time.perf_counter() - tic, 3),
    )
    (P / 'dg_extended_summary.json').write_text(json.dumps(summary, indent=2), encoding='utf-8')
    print('DG EXTENDED COMPLETE', json.dumps(summary), flush=True)


if __name__ == '__main__':
    main()
