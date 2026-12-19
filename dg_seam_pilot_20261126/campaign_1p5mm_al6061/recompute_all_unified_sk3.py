"""Recompute ALL 1.5-mm Al6061 TC-DG-MTL, Ablation, Holdout, Multi-Seam, NonUnif64,
Anisotropy/Zc, Surface PEEC, Algebraic Checks, and 2D Current Maps under the
UNIFIED FEKO SK3 thin-sheet surface impedance:

    Z_s(omega) = (gamma / sigma) * coth(gamma * t_g)    [two_sided = False]

and save true 50-Ohm-loaded FEKO LD50 2D surface current maps (z=0 triangles only)
into feko_1p5mm_current_maps_ld50.npz.

Zero fitting parameters. Runs cleanly locally with zero hostname locks.
"""
from pathlib import Path
import csv, json, sys, time
import numpy as np
from scipy import linalg, sparse

CAMP = Path(__file__).resolve().parent
ROOT = CAMP.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(CAMP))

from tc_dg_mtl import (
    MU0, EPS0, SQRTPI,
    partial_inductance_y_patches,
    build_section_lc,
    sheet_surface_impedance,
    terminal_admittance_mtl,
    _interval_gaussian, _self_tail_2d,
)
from numpy.polynomial.legendre import leggauss
import analyze_golden_ld50 as gld

T_G = 0.0015
SIG_AL = 2.4e7
SIG_CF = 16500.0
RC_FACTOR = 0.002 / (0.005 * T_G)  # 266.6666666667
SIG_RC50 = RC_FACTOR / 0.05
SIG_RC500 = RC_FACTOR / 0.50


def dB(z):
    return float(20.0 * np.log10(max(abs(z), 1e-30)))


def wrap_deg(d):
    return float((d + 180.0) % 360.0 - 180.0)


def write_rows(path, rows):
    with Path(path).open('w', newline='') as h:
        w = csv.DictWriter(h, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


class UnifiedSingleSeamModel:
    """Single-seam TC-DG-MTL supporting all 4 ablation stages, orthotropic sigma, Zc, and non-uniform strips."""

    def __init__(self, strip_edges=None, ng=48, n_sub_half=8, wire_h=0.004,
                 mode_trans='full', shared_Ly=None, *, unclipped=False):
        """mode_trans: 'none' (Seg-DG), 'noLy', 'diagLy', 'full'."""
        self.W = 0.120
        self.t_g = T_G
        if strip_edges is None:
            strip_edges = np.linspace(-0.5 * self.W, 0.5 * self.W, ng + 1)
        self.strip_edges = np.asarray(strip_edges, dtype=float)
        self.strip_y = 0.5 * (self.strip_edges[:-1] + self.strip_edges[1:])
        self.strip_w = np.diff(self.strip_edges)
        self.ng = len(self.strip_y)
        self.trans_s = np.diff(self.strip_y)
        self.wire_y = np.array([-0.0111, -0.0089, 0.0089, 0.0111])
        self.wire_h = wire_h
        self.wire_r = 0.00055
        self.arm_r = 0.000055
        self.mode_trans = mode_trans
        self.unclipped = unclipped
        self._unbroken = None
        self._n_sub_half = n_sub_half
        if unclipped and shared_Ly is not None:
            raise ValueError("Cannot reuse a clipped inductance matrix on a continuous plate")

        u = np.linspace(0.0, 1.0, n_sub_half + 1)
        s_grid = 0.5 * (1.0 - np.cos(np.pi * u))
        x_left = 0.02 + (0.119 - 0.02) * s_grid
        x_right = 0.121 + (0.22 - 0.121) * s_grid
        self.x_nodes = np.r_[0.0, x_left, x_right, 0.24]
        self.idx_x02 = 1
        self.idx_seam_L = 1 + n_sub_half
        self.idx_seam_R = 2 + n_sub_half
        self.idx_x22 = 2 + 2 * n_sub_half
        self.n_nodes = len(self.x_nodes)

        self.L_all, self.C_all = self._build_lc_general(self.strip_y, self.strip_w, True)
        self.L_gnd, self.C_gnd = self._build_lc_general(self.strip_y, self.strip_w, False)

        self.dx_eff = np.zeros(self.n_nodes)
        self.x_cell_center = np.zeros(self.n_nodes)
        for m in range(self.n_nodes):
            xl = self.x_nodes[m] if (m == 0 or (not unclipped and m == self.idx_seam_R)) else 0.5 * (self.x_nodes[m - 1] + self.x_nodes[m])
            xr = self.x_nodes[m] if (m == self.n_nodes - 1 or (not unclipped and m == self.idx_seam_L)) else 0.5 * (self.x_nodes[m] + self.x_nodes[m + 1])
            self.dx_eff[m] = xr - xl
            self.x_cell_center[m] = 0.5 * (xl + xr)

        self.Ly = None
        if mode_trans in ('diagLy', 'stationLy', 'nocrossLy', 'full'):
            if shared_Ly is not None:
                self.Ly = shared_Ly
            else:
                centers, widths = [], []
                for m in range(self.n_nodes):
                    xc, dxm = self.x_cell_center[m], self.dx_eff[m]
                    for k in range(self.ng - 1):
                        yc = 0.5 * (self.strip_y[k] + self.strip_y[k + 1])
                        centers.append((xc, yc))
                        widths.append((dxm, self.trans_s[k]))
                self.Ly = partial_inductance_y_patches(np.array(centers), np.array(widths))

        self.L_arm = (MU0 * 0.0011 / (2.0 * np.pi)) * (np.log(2.0 * 0.0011 / self.arm_r) - 1.0)
        self.L_gnd_lead = (MU0 * self.wire_h / (2.0 * np.pi)) * (np.log(2.0 * self.wire_h / self.arm_r) - 1.0)
        # Fixed 5-mm injection window centered at y = +/- 10 mm (width-weighted conductance, mesh-invariant!)
        self.contact_strips = {}
        for p_idx, y_c in ((0, -0.01), (1, +0.01)):
            in_win = np.flatnonzero(np.abs(self.strip_y - y_c) < 0.0025 + 1e-12)
            self.contact_strips[p_idx] = in_win if len(in_win) > 0 else np.argsort(np.abs(self.strip_y - y_c))[:2]
        self._bridge_lc_cache = {}
        self._ytrans_cache = {}

    def _build_lc_general(self, sy, sw, include_wires):
        """Exact GMD per-unit-length L, C supporting both uniform and non-uniform flat strip widths."""
        if np.allclose(sw, sw[0], rtol=1e-12, atol=1e-15):
            return build_section_lc(self.wire_y, self.wire_h, self.wire_r, sy, float(sw[0]), include_wires)

        def F(x):
            x = np.asarray(x, float)
            out = np.zeros_like(x)
            m = np.abs(x) > 0.0
            out[m] = 0.5 * x[m] * x[m] * (np.log(np.abs(x[m])) - 1.5)
            return out

        def log_gmd_ss(d, wa, wb):
            return (F(d + 0.5 * (wa + wb)) - F(d + 0.5 * (wa - wb))
                    - F(d - 0.5 * (wa - wb)) + F(d - 0.5 * (wa + wb))) / (wa * wb)

        def log_gmd_ws(yw, h, ys, w):
            u1 = (ys - 0.5 * w) - yw
            u2 = (ys + 0.5 * w) - yw
            prim = lambda u: 0.5 * u * np.log(u * u + h * h) - u + h * np.arctan(u / h)
            return (prim(u2) - prim(u1)) / w

        nw = 4 if include_wires else 0
        ns = len(sy)
        ntot = nw + ns
        log_d = np.zeros((ntot, ntot), float)
        d0 = np.zeros(ntot, float)
        dummy_z = -100.0
        if include_wires:
            for i in range(nw):
                d0[i] = np.hypot(self.wire_y[i], self.wire_h - dummy_z)
                for j in range(nw):
                    log_d[i, j] = np.log(self.wire_r) if i == j else np.log(abs(self.wire_y[i] - self.wire_y[j]))
                for k in range(ns):
                    v = log_gmd_ws(self.wire_y[i], self.wire_h, sy[k], sw[k])
                    log_d[i, nw + k] = log_d[nw + k, i] = v
        for k in range(ns):
            d0[nw + k] = np.hypot(sy[k], -dummy_z)
            for m in range(ns):
                log_d[nw + k, nw + m] = log_gmd_ss(abs(sy[k] - sy[m]), sw[k], sw[m])
        L = (MU0 / (2.0 * np.pi)) * (np.log(d0[:, None]) + np.log(d0[None, :]) - log_d - np.log(self.wire_r))
        L = 0.5 * (L + L.T)
        C = MU0 * EPS0 * linalg.inv(L)
        C = 0.5 * (C + C.T)
        return L, C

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
        raise ValueError(seam_type)

    def _get_bridge_lc(self, seam_type):
        if seam_type not in self._bridge_lc_cache:
            bidx = self.bridge_indices(seam_type)
            L_b, C_b = self._build_lc_general(self.strip_y[bidx], self.strip_w[bidx], True)
            self._bridge_lc_cache[seam_type] = (bidx, L_b, C_b)
        return self._bridge_lc_cache[seam_type]

    def solve(self, seam_type, f_Hz, sig_L_xy=(SIG_AL, SIG_AL), sig_R_xy=(SIG_CF, SIG_CF),
              sig_B=SIG_AL, R_load=50.0, Zc_extra_per_fastener=0.0,
              extract_currents=False, check_algebraic=False, *, end_ties=None, clip_virtual=False):
        """Continuous plates tile the full length. clip_virtual is only for the legacy sensitivity test.
        end_ties=None preserves each baseline. Override it to hold the end network fixed.
        """
        if self.unclipped and (seam_type != 'continuous' or clip_virtual):
            raise ValueError("Unclipped geometry requires a continuous sheet")
        if seam_type == 'continuous' and not self.unclipped and not clip_virtual and self.mode_trans != 'none':
            if self._unbroken is None:
                self._unbroken = UnifiedSingleSeamModel(strip_edges=self.strip_edges,
                    n_sub_half=self._n_sub_half, wire_h=self.wire_h,
                    mode_trans=self.mode_trans, unclipped=True)
            return self._unbroken.solve(seam_type, f_Hz, sig_L_xy, sig_R_xy, sig_B, R_load,
                Zc_extra_per_fastener, extract_currents, check_algebraic, end_ties=end_ties)
        if end_ties is None:
            end_ties = self.mode_trans == 'none' 
        omega = 2.0 * np.pi * f_Hz
        # UNIFIED FEKO SK3 one-sided thin-sheet impedance: two_sided=False
        Zs_Lx = sheet_surface_impedance(f_Hz, sig_L_xy[0], self.t_g, False)
        Zs_Ly = sheet_surface_impedance(f_Hz, sig_L_xy[1], self.t_g, False)
        Zs_Rx = sheet_surface_impedance(f_Hz, sig_R_xy[0], self.t_g, False)
        Zs_Ry = sheet_surface_impedance(f_Hz, sig_R_xy[1], self.t_g, False)
        Zs_B = sheet_surface_impedance(f_Hz, sig_B, self.t_g, False)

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

        span_records = []
        for m in range(self.n_nodes - 1):
            dx = self.x_nodes[m + 1] - self.x_nodes[m]
            if m == self.idx_seam_L:
                if seam_type == 'continuous':
                    Zs_use = 0.5 * (Zs_Lx + Zs_Rx)
                    Z = 1j * omega * self.L_all.copy()
                    Z[4:, 4:] += np.diag(Zs_use / self.strip_w)
                    Y = 1j * omega * self.C_all
                    Y_sec = terminal_admittance_mtl(Z, Y, dx)
                    ids = np.r_[w_ids(m), g_ids(m), w_ids(m + 1), g_ids(m + 1)]
                    Y_glob[np.ix_(ids, ids)] += Y_sec
                    span_records.append((m, 'all', np.arange(self.ng), ids, Y_sec))
                else:
                    bidx, L_b, C_b = self._get_bridge_lc(seam_type)
                    Z = 1j * omega * L_b.copy()
                    diag_b = Zs_B / self.strip_w[bidx]
                    if Zc_extra_per_fastener != 0.0:
                        # Group contiguous bridge strips into individual fasteners so arbitrary w_f is exact
                        splits = np.where(np.diff(bidx) > 1)[0] + 1
                        for grp in np.split(np.arange(len(bidx)), splits):
                            wf = float(np.sum(self.strip_w[bidx[grp]]))
                            diag_b[grp] = diag_b[grp] + (Zc_extra_per_fastener / dx) * (wf / self.strip_w[bidx[grp]])
                    Z[4:, 4:] += np.diag(diag_b)
                    Y = 1j * omega * C_b
                    Y_sec = terminal_admittance_mtl(Z, Y, dx)
                    ids = np.r_[w_ids(m), g_ids(m)[bidx], w_ids(m + 1), g_ids(m + 1)[bidx]]
                    Y_glob[np.ix_(ids, ids)] += Y_sec
                    span_records.append((m, 'bridge', bidx, ids, Y_sec))
            elif node_has_wires[m] and node_has_wires[m + 1]:
                Zs_use = Zs_Lx if m < self.idx_seam_L else Zs_Rx
                Z = 1j * omega * self.L_all.copy()
                Z[4:, 4:] += np.diag(Zs_use / self.strip_w)
                Y = 1j * omega * self.C_all
                Y_sec = terminal_admittance_mtl(Z, Y, dx)
                ids = np.r_[w_ids(m), g_ids(m), w_ids(m + 1), g_ids(m + 1)]
                Y_glob[np.ix_(ids, ids)] += Y_sec
                span_records.append((m, 'all', np.arange(self.ng), ids, Y_sec))
            else:
                Zs_use = Zs_Lx if m < self.idx_seam_L else Zs_Rx
                Z = 1j * omega * self.L_gnd.copy() + np.diag(Zs_use / self.strip_w)
                Y = 1j * omega * self.C_gnd
                Y_sec = terminal_admittance_mtl(Z, Y, dx)
                ids = np.r_[g_ids(m), g_ids(m + 1)]
                Y_glob[np.ix_(ids, ids)] += Y_sec
                span_records.append((m, 'gnd', np.arange(self.ng), ids, Y_sec))

        Z_y_mat = None
        A_y = None
        if self.mode_trans != 'none':
            n_y = self.n_nodes * (self.ng - 1)
            cache_key = (self.mode_trans, float(f_Hz), float(sig_L_xy[1]), float(sig_R_xy[1]))
            if (not extract_currents) and (not check_algebraic) and (cache_key in self._ytrans_cache):
                Y_trans = self._ytrans_cache[cache_key]
            else:
                Z_int_diag = np.empty(n_y, dtype=complex)
                rows_i, cols_j, vals_v = [], [], []
                row = 0
                for m in range(self.n_nodes):
                    Zs_use = Zs_Ly if m <= self.idx_seam_L else Zs_Ry
                    gid = g_ids(m)
                    for k in range(self.ng - 1):
                        Z_int_diag[row] = Zs_use * (self.trans_s[k] / self.dx_eff[m])
                        rows_i.extend((row, row))
                        cols_j.extend((gid[k], gid[k + 1]))
                        vals_v.extend((-1.0, +1.0))
                        row += 1
                A_y_sp = sparse.csc_matrix((vals_v, (rows_i, cols_j)), shape=(n_y, n_tot))
                if extract_currents:
                    A_y = A_y_sp.toarray()
                if self.mode_trans == 'noLy':
                    Z_y_mat = np.diag(Z_int_diag)
                    Y_trans = (A_y_sp.T @ sparse.diags(1.0 / Z_int_diag) @ A_y_sp).toarray()
                elif self.mode_trans == 'diagLy':
                    z_diag = Z_int_diag + 1j * omega * np.diag(self.Ly)
                    Z_y_mat = np.diag(z_diag)
                    Y_trans = (A_y_sp.T @ sparse.diags(1.0 / z_diag) @ A_y_sp).toarray()
                elif self.mode_trans == 'stationLy':
                    nb = self.ng - 1
                    stat_ids = np.repeat(np.arange(self.n_nodes), nb)
                    Ly_stat = self.Ly * (stat_ids[:, None] == stat_ids[None, :])
                    Z_y_mat = np.diag(Z_int_diag) + 1j * omega * Ly_stat
                    # Block-diagonal solve: M independent (ng-1)x(ng-1) solves
                    Z_inv = np.zeros_like(Z_y_mat)
                    for m_b in range(self.n_nodes):
                        s0, s1 = m_b * nb, (m_b + 1) * nb
                        Z_inv[s0:s1, s0:s1] = linalg.inv(Z_y_mat[s0:s1, s0:s1], overwrite_a=False)
                    Y_trans = (A_y_sp.T @ (A_y_sp.T @ Z_inv.T).T)
                elif self.mode_trans == 'nocrossLy':
                    nb = self.ng - 1
                    side_ids = np.repeat(np.arange(self.n_nodes) <= self.idx_seam_L, nb)
                    Ly_nc = self.Ly * (side_ids[:, None] == side_ids[None, :])
                    Z_y_mat = np.diag(Z_int_diag) + 1j * omega * Ly_nc
                    Z_inv = linalg.inv(Z_y_mat, overwrite_a=False)
                    Y_trans = (A_y_sp.T @ (A_y_sp.T @ Z_inv.T).T)
                else:
                    Z_y_mat = np.diag(Z_int_diag) + 1j * omega * self.Ly
                    Z_inv = linalg.inv(Z_y_mat, overwrite_a=False)
                    Y_trans = (A_y_sp.T @ (A_y_sp.T @ Z_inv.T).T)
                if (not extract_currents) and (not check_algebraic):
                    self._ytrans_cache[cache_key] = Y_trans
            if check_algebraic:
                Y_glob += Y_trans
            else:
                Y_glob += 0.5 * (Y_trans + Y_trans.T)
        if end_ties:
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
        Y_gnd = 1.0 / Z_gnd

        port_meta = []
        for pair in (0, 1):
            for side, m_end in enumerate((self.idx_x02, self.idx_x22)):
                n_node = idx_N[2 * pair + side]
                gid = g_ids(m_end)
                cstrips = self.contact_strips[pair]
                wsum = float(np.sum(self.strip_w[cstrips]))
                for cs in cstrips:
                    y_c = Y_gnd * (self.strip_w[cs] / wsum)
                    g_node = gid[cs]
                    Y_glob[n_node, n_node] += y_c; Y_glob[g_node, g_node] += y_c
                    Y_glob[n_node, g_node] -= y_c; Y_glob[g_node, n_node] -= y_c
                wid = w_ids(m_end)
                for leg in (0, 1):
                    p = 4 * pair + 2 * side + leg
                    w_node = wid[2 * pair + leg]
                    Y_glob[n_node, n_node] += Y_arm; Y_glob[w_node, w_node] += Y_arm
                    Y_glob[n_node, w_node] -= Y_arm; Y_glob[w_node, n_node] -= Y_arm
                    port_meta.append((p, n_node, w_node))

        alg = None
        if check_algebraic:
            recip_mat = float(np.max(np.abs(Y_glob - Y_glob.T)) / np.max(np.abs(Y_glob)))
            H = 0.5 * (Y_glob + Y_glob.conj().T)
            eigs = np.sort(linalg.eigvalsh(H))
            alg = dict(recip_mat=recip_mat, min_eig_all=float(eigs[0]), min_eig_nonref=float(eigs[1]))

        scale = np.sqrt(np.maximum(np.abs(np.diag(Y_glob)), 1e-30))
        lu = linalg.lu_factor((Y_glob / scale[:, None]) / scale[None, :])

        out = {}
        for mode in ('DM', 'CM'):
            e = np.zeros(8); e[:2] = [-0.5, 0.5] if mode == 'DM' else [0.5, 0.5]
            rhs = np.zeros(n_tot, dtype=complex)
            for p, nn, wn in port_meta:
                if e[p] != 0.0:
                    rhs[wn] += e[p] * Y_arm; rhs[nn] -= e[p] * Y_arm
            V = linalg.lu_solve(lu, rhs / scale) / scale
            if check_algebraic and mode == 'CM':
                alg['kcl_res'] = float(linalg.norm(Y_glob @ V - rhs) / linalg.norm(rhs))
            ip = np.array([(e[p] + V[nn] - V[wn]) * Y_arm for p, nn, wn in port_meta])
            vp = e - R_load * ip
            vd = vp[1] - vp[0]; vc = 0.5 * (vp[0] + vp[1])
            den = vd if mode == 'DM' else vc
            Zin = den / ((ip[1] - ip[0]) / 2.0 if mode == 'DM' else (ip[0] + ip[1]))
            vals = dict(drive_d=vd, drive_c=vc, Zin=Zin)
            for name, k in [('NEXT', 4), ('FEXT', 6), ('through', 2)]:
                vals[name + '_d'] = (vp[k + 1] - vp[k]) / den
                vals[name + '_c'] = 0.5 * (vp[k + 1] + vp[k]) / den
            cur = None
            if extract_currents and mode == 'CM':
                x_mid = 0.5 * (self.x_nodes[:-1] + self.x_nodes[1:])
                Jx = np.zeros((len(x_mid), self.ng), dtype=complex)
                for m, stype, bidx, ids, Y_sec in span_records:
                    I_port = Y_sec @ V[ids]
                    nh = len(ids) // 2
                    I_avg = 0.5 * (I_port[:nh] - I_port[nh:])
                    if stype == 'gnd':
                        Jx[m, :] = I_avg / self.strip_w
                    else:
                        Jx[m, bidx] = I_avg[4:] / self.strip_w[bidx]
                Jy_nodes = np.zeros((self.n_nodes, self.ng - 1), dtype=complex)
                if self.mode_trans != 'none':
                    I_y = linalg.solve(Z_y_mat, A_y @ V).reshape(self.n_nodes, self.ng - 1)
                    Jy_nodes = (-I_y) / self.dx_eff[:, None]
                cur = dict(x_mid=x_mid, x_nodes=self.x_nodes, strip_y=self.strip_y, Jx=Jx, Jy_nodes=Jy_nodes)
            out[mode] = dict(vals=vals, currents=cur)
        if check_algebraic:
            out['algebraic'] = alg
        return out


class UnifiedMultiSeamModel:
    """Multi-seam & shifted-seam TC-DG-MTL / Seg-DG with unified FEKO SK3 sheet impedance (two_sided=False)."""

    def __init__(self, seams, panel_sigs, ng=48, target_dx=0.014, include_transverse=True):
        self.W = 0.120; self.t_g = T_G; self.ng = ng; self.w_g = self.W / ng
        self.strip_y = -0.5 * self.W + (np.arange(ng) + 0.5) * self.w_g
        self.wire_y = np.array([-0.0111, -0.0089, 0.0089, 0.0111])
        self.wire_h = 0.004; self.wire_r = 0.00055; self.arm_r = 0.000055
        self.seams = seams; self.panel_sigs = panel_sigs
        self.include_transverse = include_transverse

        x_list = [0.0, 0.01, 0.02]
        self.idx_x02 = 2
        self.seam_left_indices = []; self.seam_right_indices = []
        cur_x = 0.02
        for xL, xR, _, _ in seams:
            n_sub = max(5, int(round((xL - cur_x) / target_dx)))
            u = np.linspace(0.0, 1.0, n_sub + 1)
            s = 0.5 * (1.0 - np.cos(np.pi * u))
            x_list.extend((cur_x + (xL - cur_x) * s)[1:].tolist())
            self.seam_left_indices.append(len(x_list) - 1)
            x_list.append(xR)
            self.seam_right_indices.append(len(x_list) - 1)
            cur_x = xR
        n_sub = max(5, int(round((0.22 - cur_x) / target_dx)))
        u = np.linspace(0.0, 1.0, n_sub + 1)
        s = 0.5 * (1.0 - np.cos(np.pi * u))
        x_list.extend((cur_x + (0.22 - cur_x) * s)[1:].tolist())
        self.idx_x22 = len(x_list) - 1
        x_list.extend([0.23, 0.24])
        self.x_nodes = np.array(x_list, dtype=float)
        self.n_nodes = len(self.x_nodes)

        seam_L_set = set(self.seam_left_indices); seam_R_set = set(self.seam_right_indices)
        self.node_panel = np.zeros(self.n_nodes, dtype=int)
        p_idx = 0
        for m in range(self.n_nodes):
            if m in seam_R_set:
                p_idx += 1
            self.node_panel[m] = p_idx

        self.L_all, self.C_all = build_section_lc(self.wire_y, self.wire_h, self.wire_r, self.strip_y, self.w_g, True)
        self.L_gnd, self.C_gnd = build_section_lc(self.wire_y, self.wire_h, self.wire_r, self.strip_y, self.w_g, False)

        self.dx_eff = np.zeros(self.n_nodes)
        self.x_cell_center = np.zeros(self.n_nodes)
        for m in range(self.n_nodes):
            xl = self.x_nodes[m] if (m == 0 or m in seam_R_set) else 0.5 * (self.x_nodes[m - 1] + self.x_nodes[m])
            xr = self.x_nodes[m] if (m == self.n_nodes - 1 or m in seam_L_set) else 0.5 * (self.x_nodes[m] + self.x_nodes[m + 1])
            self.dx_eff[m] = xr - xl
            self.x_cell_center[m] = 0.5 * (xl + xr)

        self.Ly = None
        if self.include_transverse:
            centers, widths = [], []
            for m in range(self.n_nodes):
                xc, dxm = self.x_cell_center[m], self.dx_eff[m]
                for k in range(self.ng - 1):
                    centers.append((xc, 0.5 * (self.strip_y[k] + self.strip_y[k + 1])))
                    widths.append((dxm, self.w_g))
            self.Ly = partial_inductance_y_patches(np.array(centers), np.array(widths))

        self.L_arm = (MU0 * 0.0011 / (2.0 * np.pi)) * (np.log(2.0 * 0.0011 / self.arm_r) - 1.0)
        self.L_gnd_lead = (MU0 * self.wire_h / (2.0 * np.pi)) * (np.log(2.0 * self.wire_h / self.arm_r) - 1.0)
        self.contact_strips = {
            0: np.argsort(np.abs(self.strip_y - (-0.01)))[:2],
            1: np.argsort(np.abs(self.strip_y - (+0.01)))[:2],
        }
        self._bridge_lc_cache = {}
        self._ytrans_cache = {}
        self._seam_map = {idx_L: s for idx_L, s in zip(self.seam_left_indices, seams)}

    def bridge_indices(self, seam_type):
        if seam_type == 'edge2':
            return np.flatnonzero(((self.strip_y > -0.0425) & (self.strip_y < -0.0375)) |
                                  ((self.strip_y > 0.0375) & (self.strip_y < 0.0425)))
        elif seam_type == 'center1':
            return np.flatnonzero((self.strip_y > -0.0025) & (self.strip_y < 0.0025))
        raise ValueError(seam_type)

    def _get_bridge_lc(self, seam_type):
        if seam_type not in self._bridge_lc_cache:
            bidx = self.bridge_indices(seam_type)
            L_b, C_b = build_section_lc(self.wire_y, self.wire_h, self.wire_r, self.strip_y[bidx], self.w_g, True)
            self._bridge_lc_cache[seam_type] = (bidx, L_b, C_b)
        return self._bridge_lc_cache[seam_type]

    def solve(self, f_Hz, R_load=50.0, extract_currents=False):
        omega = 2.0 * np.pi * f_Hz
        Zs_x = [sheet_surface_impedance(f_Hz, sx, self.t_g, False) for sx, _ in self.panel_sigs]
        Zs_y = [sheet_surface_impedance(f_Hz, sy, self.t_g, False) for _, sy in self.panel_sigs]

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

        span_records = []
        for m in range(self.n_nodes - 1):
            dx = self.x_nodes[m + 1] - self.x_nodes[m]
            if m in self._seam_map:
                _, _, stype, sigB = self._seam_map[m]
                Zs_B = sheet_surface_impedance(f_Hz, sigB, self.t_g, False)
                bidx, L_b, C_b = self._get_bridge_lc(stype)
                Z = 1j * omega * L_b.copy()
                Z[4:, 4:] += (Zs_B / self.w_g) * np.eye(len(bidx))
                Y_sec = terminal_admittance_mtl(Z, 1j * omega * C_b, dx)
                ids = np.r_[w_ids(m), g_ids(m)[bidx], w_ids(m + 1), g_ids(m + 1)[bidx]]
                Y_glob[np.ix_(ids, ids)] += Y_sec
                span_records.append((m, 'bridge', bidx, ids, Y_sec))
            elif node_has_wires[m] and node_has_wires[m + 1]:
                p = self.node_panel[m]
                Z = 1j * omega * self.L_all.copy()
                Z[4:, 4:] += (Zs_x[p] / self.w_g) * np.eye(self.ng)
                Y_sec = terminal_admittance_mtl(Z, 1j * omega * self.C_all, dx)
                ids = np.r_[w_ids(m), g_ids(m), w_ids(m + 1), g_ids(m + 1)]
                Y_glob[np.ix_(ids, ids)] += Y_sec
                span_records.append((m, 'all', np.arange(self.ng), ids, Y_sec))
            else:
                p = self.node_panel[m]
                Z = 1j * omega * self.L_gnd.copy() + (Zs_x[p] / self.w_g) * np.eye(self.ng)
                Y_sec = terminal_admittance_mtl(Z, 1j * omega * self.C_gnd, dx)
                ids = np.r_[g_ids(m), g_ids(m + 1)]
                Y_glob[np.ix_(ids, ids)] += Y_sec
                span_records.append((m, 'gnd', np.arange(self.ng), ids, Y_sec))

        Z_y_mat = None; A_y = None
        if self.include_transverse:
            n_y = self.n_nodes * (self.ng - 1)
            Z_int_diag = np.empty(n_y, dtype=complex)
            A_y = np.zeros((n_y, n_tot), dtype=float)
            row = 0
            for m in range(self.n_nodes):
                p = self.node_panel[m]
                zb = Zs_y[p] * (self.w_g / self.dx_eff[m])
                gid = g_ids(m)
                for k in range(self.ng - 1):
                    Z_int_diag[row] = zb
                    A_y[row, gid[k]] = -1.0; A_y[row, gid[k + 1]] = +1.0
                    row += 1
            Z_y_mat = np.diag(Z_int_diag) + 1j * omega * self.Ly
            Z_inv = linalg.inv(Z_y_mat, overwrite_a=False)
            A_y_sp = sparse.csc_matrix(A_y)
            Y_trans = (A_y_sp.T @ (A_y_sp.T @ Z_inv.T).T)
            Y_glob += 0.5 * (Y_trans + Y_trans.T)
        else:
            Rg = 0.001
            Y_star = (np.eye(self.ng) - np.ones((self.ng, self.ng)) / self.ng) / Rg
            for m in (0, self.n_nodes - 1):
                gid = g_ids(m)
                Y_glob[np.ix_(gid, gid)] += Y_star

        Y_arm = 1.0 / (R_load + 1j * omega * self.L_arm)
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
                    gn = gid[cs]
                    Y_glob[n_node, n_node] += Y_gnd_half; Y_glob[gn, gn] += Y_gnd_half
                    Y_glob[n_node, gn] -= Y_gnd_half; Y_glob[gn, n_node] -= Y_gnd_half
                wid = w_ids(m_end)
                for leg in (0, 1):
                    p = 4 * pair + 2 * side + leg
                    wn = wid[2 * pair + leg]
                    Y_glob[n_node, n_node] += Y_arm; Y_glob[wn, wn] += Y_arm
                    Y_glob[n_node, wn] -= Y_arm; Y_glob[wn, n_node] -= Y_arm
                    port_meta.append((p, n_node, wn))

        scale = np.sqrt(np.maximum(np.abs(np.diag(Y_glob)), 1e-30))
        lu = linalg.lu_factor((Y_glob / scale[:, None]) / scale[None, :])

        out = {}
        for mode in ('DM', 'CM'):
            e = np.zeros(8); e[:2] = [-0.5, 0.5] if mode == 'DM' else [0.5, 0.5]
            rhs = np.zeros(n_tot, dtype=complex)
            for p, nn, wn in port_meta:
                if e[p] != 0.0:
                    rhs[wn] += e[p] * Y_arm; rhs[nn] -= e[p] * Y_arm
            V = linalg.lu_solve(lu, rhs / scale) / scale
            ip = np.array([(e[p] + V[nn] - V[wn]) * Y_arm for p, nn, wn in port_meta])
            vp = e - R_load * ip
            vd = vp[1] - vp[0]; vc = 0.5 * (vp[0] + vp[1])
            den = vd if mode == 'DM' else vc
            Zin = den / ((ip[1] - ip[0]) / 2.0 if mode == 'DM' else (ip[0] + ip[1]))
            vals = dict(drive_d=vd, drive_c=vc, Zin=Zin)
            for name, k in [('NEXT', 4), ('FEXT', 6), ('through', 2)]:
                vals[name + '_d'] = (vp[k + 1] - vp[k]) / den
                vals[name + '_c'] = 0.5 * (vp[k + 1] + vp[k]) / den
            cur = None
            if extract_currents and mode == 'CM':
                x_mid = 0.5 * (self.x_nodes[:-1] + self.x_nodes[1:])
                Jx = np.zeros((len(x_mid), self.ng), dtype=complex)
                for m, stype, bidx, ids, Y_sec in span_records:
                    I_port = Y_sec @ V[ids]
                    nh = len(ids) // 2
                    I_avg = 0.5 * (I_port[:nh] - I_port[nh:])
                    if stype == 'gnd':
                        Jx[m, :] = I_avg / self.w_g
                    else:
                        Jx[m, bidx] = I_avg[4:] / self.w_g
                Jy_nodes = np.zeros((self.n_nodes, self.ng - 1), dtype=complex)
                if self.include_transverse:
                    I_y = linalg.solve(Z_y_mat, A_y @ V).reshape(self.n_nodes, self.ng - 1)
                    Jy_nodes = (-I_y) / self.dx_eff[:, None]
                cur = dict(x_mid=x_mid, x_nodes=self.x_nodes, strip_y=self.strip_y, Jx=Jx, Jy_nodes=Jy_nodes)
            out[mode] = dict(vals=vals, current_map=cur)
        return out


def build_nonunif64_edges():
    """True 64-strip non-uniform mesh graded to 0.5 mm at fastener edges with EXACT bridge boundaries
    at +/-42.5, +/-37.5, +/-2.5 mm and EXACT 5-mm injection windows at +/-12.5, +/-7.5 mm."""
    # Exact 64 strips (65 edges) symmetric about y = 0:
    # Half-plate [0, 60] mm -> 32 strips:
    #   [0, 2.5]    : 2 strips of 1.25 mm (exact center bridge half)
    #   [2.5, 7.5]  : 4 strips of 1.25 mm
    #   [7.5, 12.5] : 4 strips of 1.25 mm (exact 5-mm ground-pin injection window!)
    #   [12.5, 35.0]: 9 strips of 2.50 mm
    #   [35.0, 37.5]: 2 strips of 1.25 mm
    #   [37.5, 38.5]: 2 strips of 0.50 mm (0.5 mm refinement at inner edge of edge2 bridge!)
    #   [38.5, 41.5]: 2 strips of 1.50 mm (bridge interior)
    #   [41.5, 42.5]: 2 strips of 0.50 mm (0.5 mm refinement at outer edge of edge2 bridge!)
    #   [42.5, 45.0]: 2 strips of 1.25 mm
    #   [45.0, 60.0]: 3 strips of 5.00 mm
    # Total on [0, 60] mm = 2+4+4+9+2+2+2+2+2+3 = 32 strips -> 64 strips total!
    pos = np.concatenate([
        np.linspace(0.0, 0.0125, 11),
        np.linspace(0.0125, 0.0350, 10)[1:],
        np.linspace(0.0350, 0.0375, 3)[1:],
        np.linspace(0.0375, 0.0385, 3)[1:],
        np.linspace(0.0385, 0.0415, 3)[1:],
        np.linspace(0.0415, 0.0425, 3)[1:],
        np.linspace(0.0425, 0.0450, 3)[1:],
        np.linspace(0.0450, 0.0600, 4)[1:],
    ])
    edges = np.unique(np.round(np.concatenate([-pos[::-1], pos]), 9))
    assert len(edges) == 65, f'Expected 64 strips (65 edges), got {len(edges)-1}'
    return edges


def run_surface_peec_sk3(f_list):
    """Run Surface PEEC (Ng=48, L_tot=0.24 m, Case S1) with UNIFIED FEKO SK3 sheet impedance."""
    # Inline clean copy of SurfacePEECModel without hostname assert
    gl, gw = leggauss(8)
    smin, smax = 1e-4, 1e8
    logs = np.arange(np.log10(smin), np.log10(smax) + 0.5)
    nodes, weights = [], []
    for lo, hi in zip(logs[:-1], logs[1:]):
        u = 0.5 * (lo + hi) + 0.5 * (hi - lo) * gl
        s = 10.0**u
        nodes.extend(s)
        weights.extend((2.0 / SQRTPI) * np.log(10.0) * s * gw * 0.5 * (hi - lo))
    nodes, weights = np.asarray(nodes), np.asarray(weights)

    def coulomb_avg_3d(xc, yc, zc, ax, ay, is_wire, r_w):
        n = len(xc)
        dx = np.abs(xc[:, None] - xc[None, :])
        dy = np.abs(yc[:, None] - yc[None, :])
        dz = np.abs(zc[:, None] - zc[None, :])
        both_wire = is_wire[:, None] & is_wire[None, :]
        same_wire = both_wire & (dy < 1e-12)
        d2_z = np.where(same_wire, r_w, dz) ** 2
        ax_i = np.broadcast_to(ax[:, None], (n, n)); ax_j = np.broadcast_to(ax[None, :], (n, n))
        ay_i = np.broadcast_to(ay[:, None], (n, n)); ay_j = np.broadcast_to(ay[None, :], (n, n))
        ux, ix = np.unique(np.column_stack((dx.ravel(), np.minimum(ax_i.ravel(), ax_j.ravel()),
                                            np.maximum(ax_i.ravel(), ax_j.ravel()))), axis=0, return_inverse=True)
        uy, iy = np.unique(np.column_stack((dy.ravel(), np.minimum(ay_i.ravel(), ay_j.ravel()),
                                            np.maximum(ay_i.ravel(), ay_j.ravel()))), axis=0, return_inverse=True)
        uz, iz = np.unique(d2_z.ravel(), return_inverse=True)
        invR = np.full(n * n, (2.0 / SQRTPI) * smin, dtype=float)
        for s, w in zip(nodes, weights):
            invR += w * _interval_gaussian(s, ux[:, 0], ux[:, 1], ux[:, 2])[ix] * \
                    _interval_gaussian(s, uy[:, 0], uy[:, 1], uy[:, 2])[iy] * np.exp(-(s * s) * uz)[iz]
        invR = invR.reshape(n, n)
        for i in range(n):
            if not is_wire[i]:
                invR[i, i] += _self_tail_2d(ax[i], ay[i], smax)
        return 0.5 * (invR + invR.T)

    L_tot = 0.240; W = 0.120; ng = 48; w_g = W / ng
    strip_y = -0.5 * W + (np.arange(ng) + 0.5) * w_g
    wire_y = np.array([-0.0111, -0.0089, 0.0089, 0.0111])
    wire_h = 0.004; wire_r = 0.00055; arm_r = 0.000055
    t_c = 0.5 * (1.0 - np.cos(np.pi * np.linspace(0.0, 1.0, 9)))
    x_nodes = np.r_[0.0, 0.02 + 0.099 * t_c, 0.121 + 0.099 * t_c, 0.24]
    n_nodes = len(x_nodes)
    idx_x02 = 1; idx_seam_L = 9; idx_seam_R = 10; idx_x22 = 18
    dx_eff = np.zeros(n_nodes); x_cell_center = np.zeros(n_nodes)
    for m in range(n_nodes):
        xl = x_nodes[m] if m in (0, idx_seam_R) else 0.5 * (x_nodes[m - 1] + x_nodes[m])
        xr = x_nodes[m] if m in (n_nodes - 1, idx_seam_L) else 0.5 * (x_nodes[m] + x_nodes[m + 1])
        dx_eff[m] = xr - xl; x_cell_center[m] = 0.5 * (xl + xr)
    node_has_wires = [idx_x02 <= m <= idx_x22 for m in range(n_nodes)]
    dx_w_eff, x_w_center = {}, {}
    for m in range(idx_x02, idx_x22 + 1):
        xl = x_nodes[m] if m == idx_x02 else 0.5 * (x_nodes[m - 1] + x_nodes[m])
        xr = x_nodes[m] if m == idx_x22 else 0.5 * (x_nodes[m] + x_nodes[m + 1])
        dx_w_eff[m] = xr - xl; x_w_center[m] = 0.5 * (xl + xr)
    bidx_edge2 = np.where((np.abs(strip_y + 0.040) <= 0.0025 + 1e-9) |
                          (np.abs(strip_y - 0.040) <= 0.0025 + 1e-9))[0]
    node_sizes = [(4 + ng) if hw else ng for hw in node_has_wires]
    offsets = np.r_[0, np.cumsum(node_sizes)]
    n_cell = int(offsets[-1]); idx_N = [n_cell + k for k in range(4)]; n_tot = n_cell + 4

    px, py, pz, pax, pay, pisw = [], [], [], [], [], []
    for m in range(n_nodes):
        if node_has_wires[m]:
            for w in range(4):
                px.append(x_w_center[m]); py.append(wire_y[w]); pz.append(wire_h)
                pax.append(dx_w_eff[m]); pay.append(1e-7); pisw.append(True)
        for k in range(ng):
            px.append(x_cell_center[m]); py.append(strip_y[k]); pz.append(0.0)
            pax.append(dx_eff[m]); pay.append(w_g); pisw.append(False)
    P_3D = coulomb_avg_3d(np.array(px), np.array(py), np.array(pz),
                          np.array(pax), np.array(pay), np.array(pisw), wire_r) / (4.0 * np.pi * EPS0)
    C_3D = linalg.inv(P_3D); C_3D = 0.5 * (C_3D + C_3D.T)

    bx_x, bx_y, bx_z, bx_ax, bx_ay, bx_isw, bx_meta = [], [], [], [], [], [], []
    for m in range(n_nodes - 1):
        ell = x_nodes[m + 1] - x_nodes[m]; xm = 0.5 * (x_nodes[m] + x_nodes[m + 1])
        if node_has_wires[m] and node_has_wires[m + 1]:
            wL = offsets[m]; wR = offsets[m + 1]
            for w in range(4):
                bx_x.append(xm); bx_y.append(wire_y[w]); bx_z.append(wire_h)
                bx_ax.append(ell); bx_ay.append(1e-7); bx_isw.append(True)
                bx_meta.append((wL + w, wR + w, ell, True, 'W'))
        gL = offsets[m] + (4 if node_has_wires[m] else 0)
        gR = offsets[m + 1] + (4 if node_has_wires[m + 1] else 0)
        strips_m = bidx_edge2 if m == idx_seam_L else range(ng)
        reg = 'B' if m == idx_seam_L else ('L' if m < idx_seam_L else 'R')
        for k in strips_m:
            bx_x.append(xm); bx_y.append(strip_y[k]); bx_z.append(0.0)
            bx_ax.append(ell); bx_ay.append(w_g); bx_isw.append(False)
            bx_meta.append((gL + k, gR + k, ell, False, reg))
    bx_ax_arr = np.array(bx_ax)
    L_x3D = (MU0 / (4.0 * np.pi)) * (bx_ax_arr[:, None] * bx_ax_arr[None, :]) * \
            coulomb_avg_3d(np.array(bx_x), np.array(bx_y), np.array(bx_z),
                           bx_ax_arr, np.array(bx_ay), np.array(bx_isw), wire_r)
    A_x = np.zeros((len(bx_meta), n_tot))
    for i, (nL, nR, _, _, _) in enumerate(bx_meta):
        A_x[i, nL] = -1.0; A_x[i, nR] = +1.0

    by_x, by_y, by_z, by_ax, by_ay, by_isw, by_meta = [], [], [], [], [], [], []
    for m in range(n_nodes):
        g0 = offsets[m] + (4 if node_has_wires[m] else 0)
        reg = 'L' if m <= idx_seam_L else 'R'
        for k in range(ng - 1):
            by_x.append(x_cell_center[m]); by_y.append(0.5 * (strip_y[k] + strip_y[k + 1])); by_z.append(0.0)
            by_ax.append(dx_eff[m]); by_ay.append(w_g); by_isw.append(False)
            by_meta.append((g0 + k, g0 + k + 1, dx_eff[m], reg))
    by_ay_arr = np.array(by_ay)
    L_y3D = (MU0 / (4.0 * np.pi)) * (by_ay_arr[:, None] * by_ay_arr[None, :]) * \
            coulomb_avg_3d(np.array(by_x), np.array(by_y), np.array(by_z),
                           np.array(by_ax), by_ay_arr, np.array(by_isw), wire_r)
    A_y = np.zeros((len(by_meta), n_tot))
    for i, (nk, nkp1, _, _) in enumerate(by_meta):
        A_y[i, nk] = -1.0; A_y[i, nkp1] = +1.0

    L_arm = (MU0 * 0.0011 / (2.0 * np.pi)) * (np.log(0.0022 / arm_r) - 1.0)
    L_gnd = (MU0 * wire_h / (2.0 * np.pi)) * (np.log(2.0 * wire_h / arm_r) - 1.0)
    cstrips = [np.argsort(np.abs(strip_y + 0.010))[:2], np.argsort(np.abs(strip_y - 0.010))[:2]]

    rows = []
    for f_Hz in f_list:
        omega = 2.0 * np.pi * f_Hz
        Zs_L = sheet_surface_impedance(f_Hz, SIG_AL, T_G, False)
        Zs_R = sheet_surface_impedance(f_Hz, SIG_CF, T_G, False)
        Zs_B = sheet_surface_impedance(f_Hz, SIG_AL, T_G, False)
        Zx_diag = np.zeros(len(bx_meta), dtype=complex)
        for i, (_, _, ell, isw, reg) in enumerate(bx_meta):
            if not isw:
                Zx_diag[i] = (Zs_L if reg == 'L' else (Zs_R if reg == 'R' else Zs_B)) * (ell / w_g)
        Zy_diag = np.array([(Zs_L if reg == 'L' else Zs_R) * (w_g / dxe) for _, _, dxe, reg in by_meta], dtype=complex)
        Y_glob = A_x.T @ linalg.solve(np.diag(Zx_diag) + 1j * omega * L_x3D, A_x) + \
                 A_y.T @ linalg.solve(np.diag(Zy_diag) + 1j * omega * L_y3D, A_y)
        Y_glob[:n_cell, :n_cell] += 1j * omega * C_3D
        Y_glob = 0.5 * (Y_glob + Y_glob.T)
        Y_arm = 1.0 / (50.0 + 1j * omega * L_arm)
        Y_gnd_half = 0.5 / (1j * omega * L_gnd)
        pmeta = []
        for pair in (0, 1):
            for side, me in enumerate((idx_x02, idx_x22)):
                nn = idx_N[2 * pair + side]; g0 = offsets[me] + 4; w0 = offsets[me]
                for cs in cstrips[pair]:
                    gn = g0 + cs
                    Y_glob[nn, nn] += Y_gnd_half; Y_glob[gn, gn] += Y_gnd_half
                    Y_glob[nn, gn] -= Y_gnd_half; Y_glob[gn, nn] -= Y_gnd_half
                for leg in (0, 1):
                    p = 4 * pair + 2 * side + leg; wn = w0 + 2 * pair + leg
                    Y_glob[nn, nn] += Y_arm; Y_glob[wn, wn] += Y_arm
                    Y_glob[nn, wn] -= Y_arm; Y_glob[wn, nn] -= Y_arm
                    pmeta.append((p, nn, wn))
        sc = np.sqrt(np.maximum(np.abs(np.diag(Y_glob)), 1e-30))
        lu = linalg.lu_factor((Y_glob / sc[:, None]) / sc[None, :])
        for mode in ('DM', 'CM'):
            e = np.zeros(8); e[:2] = [-0.5, 0.5] if mode == 'DM' else [0.5, 0.5]
            rhs = np.zeros(n_tot, dtype=complex)
            for p, nn, wn in pmeta:
                if e[p] != 0.0:
                    rhs[wn] += e[p] * Y_arm; rhs[nn] -= e[p] * Y_arm
            V = linalg.lu_solve(lu, rhs / sc) / sc
            ip = np.array([(e[p] + V[nn] - V[wn]) * Y_arm for p, nn, wn in pmeta])
            vp = e - 50.0 * ip
            den = (vp[1] - vp[0]) if mode == 'DM' else 0.5 * (vp[0] + vp[1])
            r = dict(method='Surface_PEEC', case='AC_edge2', mode=mode, f_Hz=float(f_Hz))
            for name, k in [('NEXT', 4), ('FEXT', 6), ('through', 2)]:
                zd = (vp[k + 1] - vp[k]) / den; zc = 0.5 * (vp[k + 1] + vp[k]) / den
                r[name + '_d_real'] = float(zd.real); r[name + '_d_imag'] = float(zd.imag)
                r[name + '_c_real'] = float(zc.real); r[name + '_c_imag'] = float(zc.imag)
            rows.append(r)
    return rows


def main():
    t0 = time.perf_counter()

    # Load both FEKO CSVs (original 158-pt and dense 265-pt) to ensure EVERY FEKO frequency is included!
    def load_feko(fname):
        d = {}
        with (CAMP / fname).open() as h:
            for r in csv.DictReader(h):
                if r['level'] == 'M1':
                    d[(r['case'], r['mode'], float(r['f_Hz']))] = r
        return d

    feko_orig = load_feko('feko_1p5mm_responses.csv')
    feko_dense = load_feko('feko_1p5mm_responses_dense.csv')

    all_feko_freqs_300 = sorted({k[2] for k in feko_dense if k[2] <= 300.1e6})
    all_feko_freqs_500 = sorted({k[2] for k in feko_dense if k[2] <= 500.1e6})
    f_smooth_300 = np.unique(np.round(np.r_[np.geomspace(3e5, 1e8, 20), np.linspace(1e8, 3e8, 12), all_feko_freqs_300], 1))
    f_e6 = np.unique(np.round(np.r_[np.geomspace(1e5, 1e8, 22), np.linspace(1e8, 5e8, 25), all_feko_freqs_500], 1))
    f_4 = [1e6, 10e6, 100e6, 300e6]

    print('Building single-seam models (sharing Ly)...', flush=True)
    m4_tc = UnifiedSingleSeamModel(ng=48, n_sub_half=8, wire_h=0.004, mode_trans='full')
    m4_diag = UnifiedSingleSeamModel(ng=48, n_sub_half=8, wire_h=0.004, mode_trans='diagLy', shared_Ly=m4_tc.Ly)
    m4_noly = UnifiedSingleSeamModel(ng=48, n_sub_half=8, wire_h=0.004, mode_trans='noLy')
    m4_leg = UnifiedSingleSeamModel(ng=48, n_sub_half=8, wire_h=0.004, mode_trans='none')
    m8_tc = UnifiedSingleSeamModel(ng=48, n_sub_half=8, wire_h=0.008, mode_trans='full', shared_Ly=m4_tc.Ly)
    m8_tc._ytrans_cache = m4_tc._ytrans_cache
    m8_leg = UnifiedSingleSeamModel(ng=48, n_sub_half=8, wire_h=0.008, mode_trans='none')

    # --- 1. Baseline & Ablation (fig2 + diagLy) ---
    fig2_rows, diag_rows = [], []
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
                ans = mod.solve(seam, float(f), sig_L_xy=(sL, sL), sig_R_xy=(sR, sR), sig_B=SIG_AL)
                for mode in ('DM', 'CM'):
                    r = dict(method=mname, case=case, seam=seam, mode=mode, f_Hz=float(f))
                    for k, z in ans[mode]['vals'].items():
                        r[k + '_real'] = float(z.real); r[k + '_imag'] = float(z.imag)
                    fig2_rows.append(r)
        if case in ('AC_edge2', 'AC_center1', 'AC_continuous'):
            for f in flist:
                ans = m4_diag.solve(seam, float(f), sig_L_xy=(sL, sL), sig_R_xy=(sR, sR), sig_B=SIG_AL)
                for mode in ('DM', 'CM'):
                    r = dict(method='TC_DG_diagLy', case=case, seam=seam, mode=mode, f_Hz=float(f))
                    for k, z in ans[mode]['vals'].items():
                        r[k + '_real'] = float(z.real); r[k + '_imag'] = float(z.imag)
                    diag_rows.append(r)
    write_rows(CAMP / 'dg_1p5mm_fig2_responses.csv', fig2_rows)
    write_rows(CAMP / 'dg_1p5mm_diag_ly_responses.csv', diag_rows)
    print(f'[1/7] Baseline & 4-stage ablation done ({time.perf_counter()-t0:.1f}s)', flush=True)

    # --- 2. 7 Blind Holdouts ---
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
        flist = sorted({k[2] for k in feko_dense if k[0] == ho['case']} | set(f_smooth_300))
        for mname, mod in [('TC_DG_MTL', mtc), ('Legacy_DG', mlg)]:
            for f in flist:
                ans = mod.solve(ho['seam'], float(f), sig_L_xy=(SIG_AL, SIG_AL),
                                sig_R_xy=(ho['sigma_R'], ho['sigma_R']), sig_B=ho['sigma_B'], R_load=ho['R_load'])
                for mode in ('DM', 'CM'):
                    r = dict(method=mname, case=ho['case'], seam=ho['seam'], mode=mode, f_Hz=float(f))
                    for k, z in ans[mode]['vals'].items():
                        r[k + '_real'] = float(z.real); r[k + '_imag'] = float(z.imag)
                    h_rows.append(r)
    write_rows(CAMP / 'dg_1p5mm_holdout_responses.csv', h_rows)
    print(f'[2/7] 7 Blind holdouts done ({time.perf_counter()-t0:.1f}s)', flush=True)

    # --- 3. 20:1 Anisotropy & Zc Broadband Sweep (Fig. 5) ---
    f_aniso = np.unique(np.round(np.r_[np.geomspace(1e5, 3e8, 45), all_feko_freqs_300], 1))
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
                ans = m4_tc.solve('edge2', float(f), sig_L_xy=(SIG_AL, SIG_AL), sig_R_xy=sRxy, sig_B=sB)
            else:
                ans = m4_tc.solve('edge2', float(f), sig_L_xy=(SIG_AL, SIG_AL), sig_R_xy=sRxy, sig_B=SIG_AL,
                                  Zc_extra_per_fastener=Zc_lump[0] + 1j * 2.0 * np.pi * float(f) * Zc_lump[1])
            for mode in ('DM', 'CM'):
                r = dict(label=lbl, mode=mode, f_Hz=float(f))
                for k, z in ans[mode]['vals'].items():
                    r[k + '_real'] = float(z.real); r[k + '_imag'] = float(z.imag)
                a_rows.append(r)
    write_rows(CAMP / 'dg_1p5mm_anisotropy_zc_sweep.csv', a_rows)
    print(f'[3/7] Anisotropy & Zc sweep done ({time.perf_counter()-t0:.1f}s)', flush=True)

    # --- 4. E6 Multi-Seam & Shifted-Seam (0.1 - 500 MHz) + 100 MHz Current Maps ---
    AL, CF = (SIG_AL, SIG_AL), (SIG_CF, SIG_CF)
    topo_specs = [
        ('AC_edge2',           [(0.119, 0.121, 'edge2', SIG_AL)],                                    [AL, CF]),
        ('AC_shift70_edge2',   [(0.069, 0.071, 'edge2', SIG_AL)],                                    [AL, CF]),
        ('ACA_double_edge2',   [(0.079, 0.081, 'edge2', SIG_AL), (0.159, 0.161, 'edge2', SIG_AL)],   [AL, CF, AL]),
        ('ACA_double_stagger', [(0.079, 0.081, 'edge2', SIG_AL), (0.159, 0.161, 'center1', SIG_AL)], [AL, CF, AL]),
    ]
    e6_rows = []; e6_cur = {}
    for cname, seams, psigs in topo_specs:
        mod_tc = UnifiedMultiSeamModel(seams, psigs, ng=48, target_dx=0.014, include_transverse=True)
        mod_lg = UnifiedMultiSeamModel(seams, psigs, ng=48, target_dx=0.014, include_transverse=False)
        for mname, mod in [('TC_DG_MTL', mod_tc), ('Legacy_DG', mod_lg)]:
            for f in f_e6:
                ex = (mname == 'TC_DG_MTL' and abs(f - 100e6) < 1.0)
                ans = mod.solve(float(f), extract_currents=ex)
                for mode in ('DM', 'CM'):
                    r = dict(method=mname, case=cname, mode=mode, f_Hz=float(f))
                    for k, z in ans[mode]['vals'].items():
                        r[k + '_real'] = float(z.real); r[k + '_imag'] = float(z.imag)
                    e6_rows.append(r)
                if ex:
                    cm = ans['CM']['current_map']
                    for k in ('x_mid', 'x_nodes', 'strip_y', 'Jx', 'Jy_nodes'):
                        e6_cur[f'{cname}_100M_{k}'] = cm[k]
    write_rows(CAMP / 'dg_1p5mm_e6_responses.csv', e6_rows)
    np.savez_compressed(CAMP / 'dg_1p5mm_e6_current_maps.npz', **e6_cur)

    # Single-seam 100 MHz current maps (unified SK3)
    cur_dict = {}
    for tag, mod, seam in [
        ('AC_continuous_100M', m4_tc, 'continuous'),
        ('AC_edge2_100M',      m4_tc, 'edge2'),
        ('AC_asym3_100M',      m4_tc, 'asym3'),
        ('AC_edge2_leg_100M',  m4_leg, 'edge2'),
    ]:
        ans = mod.solve(seam, 100e6, sig_L_xy=(SIG_AL, SIG_AL), sig_R_xy=(SIG_CF, SIG_CF),
                        sig_B=SIG_AL, extract_currents=True)
        c = ans['CM']['currents']
        for k in ('x_mid', 'x_nodes', 'strip_y', 'Jx', 'Jy_nodes'):
            cur_dict[f'{tag}_{k}'] = c[k]
    np.savez_compressed(CAMP / 'dg_1p5mm_current_maps.npz', **cur_dict)
    print(f'[4/7] E6 & 100-MHz TC-DG current maps done ({time.perf_counter()-t0:.1f}s)', flush=True)

    # --- 5. Save True 50-Ohm-Loaded FEKO LD50 Current Maps (z=0 plate triangles only!) ---
    fk_ld50_cur = {}
    for tag, fname in [
        ('AC_continuous_100M',      'AC_continuous_100M_LD50.out'),
        ('AC_edge2_100M',           'AC_edge2_100M_LD50.out'),
        ('AC_asym3_100M',           'AC_asym3_100M_LD50.out'),
        ('ACA_double_stagger_100M', 'ACA_double_stagger_100M_LD50.out'),
    ]:
        p = gld.parse_feko_ld50_out(CAMP / fname)
        fk_ld50_cur[tag + '_x'] = p['tri_x']
        fk_ld50_cur[tag + '_y'] = p['tri_y']
        fk_ld50_cur[tag + '_Jx'] = p['tri_Jx']
        fk_ld50_cur[tag + '_Jy'] = p['tri_Jy']
    np.savez_compressed(CAMP / 'feko_1p5mm_current_maps_ld50.npz', **fk_ld50_cur)
    print(f'[5/7] True 50-Ohm FEKO LD50 current maps saved ({time.perf_counter()-t0:.1f}s)', flush=True)

    # --- 6. True NonUnif64 Transverse Refinement (fixed M=20, 0.5-mm min) + Algebraic Checks + Surface PEEC (SK3) ---
    nu_edges = build_nonunif64_edges()
    nu_mod = UnifiedSingleSeamModel(strip_edges=nu_edges, n_sub_half=8, wire_h=0.004, mode_trans='full')
    nu_rows = []
    for case, sL, sR, seam, flist in [
        ('AA_edge2',   SIG_AL, SIG_AL, 'edge2',   f_4),
        ('CC_edge2',   SIG_CF, SIG_CF, 'edge2',   f_4),
        ('AC_edge2',   SIG_AL, SIG_CF, 'edge2',   [1e6, 3e6, 10e6, 30e6, 60e6, 100e6, 150e6, 200e6, 250e6, 300e6]),
        ('AC_center1', SIG_AL, SIG_CF, 'center1', [1e6, 3e6, 10e6, 30e6, 60e6, 100e6, 150e6, 200e6, 250e6, 300e6]),
    ]:
        for f in flist:
            ans = nu_mod.solve(seam, float(f), sig_L_xy=(sL, sL), sig_R_xy=(sR, sR), sig_B=SIG_AL)
            for mode in ('DM', 'CM'):
                r = dict(method='NonUnif64', case=case, seam=seam, mode=mode, f_Hz=float(f))
                for k, z in ans[mode]['vals'].items():
                    r[k + '_real'] = float(z.real); r[k + '_imag'] = float(z.imag)
                nu_rows.append(r)
    write_rows(CAMP / 'dg_1p5mm_nonunif_responses.csv', nu_rows)

    alg_checks = {}
    for f in (1e6, 10e6, 100e6, 300e6):
        ans = m4_tc.solve('edge2', float(f), check_algebraic=True)
        alg_checks[f'{int(f/1e6)}MHz'] = ans['algebraic']

    f_s1_all = sorted({k[2] for k in feko_dense if k[0] == 'AC_edge2' and k[1] == 'CM' and k[2] <= 300.1e6})
    peec_rows = run_surface_peec_sk3(f_s1_all)
    write_rows(CAMP / 'peec_1p5mm_caseS1_responses.csv', peec_rows)
    print(f'[6/7] NonUnif64, Algebraic checks & Surface PEEC (SK3) done ({time.perf_counter()-t0:.1f}s)', flush=True)

    # --- 7. Compute & Print Comprehensive Metrics Summary ---
    def idx_map(rows, key_fn):
        return {key_fn(r): r for r in rows}

    m_fig2 = idx_map(fig2_rows, lambda r: (r['method'], r['case'], r['mode'], float(r['f_Hz'])))
    m_diag = idx_map(diag_rows, lambda r: (r['case'], r['mode'], float(r['f_Hz'])))
    m_hold = idx_map(h_rows,    lambda r: (r['method'], r['case'], r['mode'], float(r['f_Hz'])))
    m_e6   = idx_map(e6_rows,   lambda r: (r['method'], r['case'], r['mode'], float(r['f_Hz'])))
    m_nu   = idx_map(nu_rows,   lambda r: (r['case'], r['mode'], float(r['f_Hz'])))
    m_peec = idx_map(peec_rows, lambda r: (r['case'], r['mode'], float(r['f_Hz'])))
    m_an   = idx_map(a_rows,    lambda r: (r['label'], r['mode'], float(r['f_Hz'])))

    def zc(r, k):
        return complex(float(r[k + '_real']), float(r[k + '_imag']))

    def eval_suite(feko_dict, pred_fn, cases, mode, fmin=0.0, fmax=1e12):
        key_n = 'NEXT_c' if mode == 'CM' else 'NEXT_d'
        key_f = 'FEXT_c' if mode == 'CM' else 'FEXT_d'
        dn, df, dph = [], [], []
        for c in cases:
            fl = sorted(k[2] for k in feko_dict if k[0] == c and k[1] == mode and fmin - 1 <= k[2] <= fmax + 1)
            for f in fl:
                rf = feko_dict[(c, mode, f)]
                rp = pred_fn(c, mode, f)
                if rp is None:
                    continue
                zn_f, zn_p = zc(rf, key_n), zc(rp, key_n)
                zf_f, zf_p = zc(rf, key_f), zc(rp, key_f)
                dn.append(abs(dB(zn_p) - dB(zn_f)))
                df.append(abs(dB(zf_p) - dB(zf_f)))
                dph.append(abs(wrap_deg(np.degrees(np.angle(zn_p)) - np.degrees(np.angle(zn_f)))))
        return dict(n=len(dn), mean_N=round(float(np.mean(dn)), 2), mean_F=round(float(np.mean(df)), 2),
                    max_dB=round(float(max(max(dn), max(df))), 2), phase=round(float(np.mean(dph)), 1))

    summary = dict(algebraic=alg_checks)
    for tag_fk, fk in [('ORIG_158', feko_orig), ('DENSE_265', feko_dense)]:
        s = {}
        # Case S1 4-stage ablation + PEEC (<= 300 MHz)
        s['S1_SegDG']  = eval_suite(fk, lambda c, m, f: m_fig2.get(('Legacy_DG', c, m, f)),  ['AC_edge2'], 'CM', 0, 300e6)
        s['S1_noLy']   = eval_suite(fk, lambda c, m, f: m_fig2.get(('TC_DG_noLy', c, m, f)), ['AC_edge2'], 'CM', 0, 300e6)
        s['S1_diagLy'] = eval_suite(fk, lambda c, m, f: m_diag.get((c, m, f)),               ['AC_edge2'], 'CM', 0, 300e6)
        s['S1_PEEC']   = eval_suite(fk, lambda c, m, f: m_peec.get((c, m, f)),               ['AC_edge2'], 'CM', 0, 300e6)
        s['S1_TCDG']   = eval_suite(fk, lambda c, m, f: m_fig2.get(('TC_DG_MTL', c, m, f)),  ['AC_edge2'], 'CM', 0, 300e6)
        # S2 alone & S1+S2 combined (<= 300 MHz)
        s['S2_TCDG']   = eval_suite(fk, lambda c, m, f: m_fig2.get(('TC_DG_MTL', c, m, f)),  ['AC_center1'], 'CM', 0, 300e6)
        s['S1S2_SegDG']  = eval_suite(fk, lambda c, m, f: m_fig2.get(('Legacy_DG', c, m, f)),  ['AC_edge2', 'AC_center1'], 'CM', 0, 300e6)
        s['S1S2_noLy']   = eval_suite(fk, lambda c, m, f: m_fig2.get(('TC_DG_noLy', c, m, f)), ['AC_edge2', 'AC_center1'], 'CM', 0, 300e6)
        s['S1S2_diagLy'] = eval_suite(fk, lambda c, m, f: m_diag.get((c, m, f)),               ['AC_edge2', 'AC_center1'], 'CM', 0, 300e6)
        s['S1S2_TCDG']   = eval_suite(fk, lambda c, m, f: m_fig2.get(('TC_DG_MTL', c, m, f)),  ['AC_edge2', 'AC_center1'], 'CM', 0, 300e6)
        # Continuous
        s['Cont_SegDG'] = eval_suite(fk, lambda c, m, f: m_fig2.get(('Legacy_DG', c, m, f)), ['AC_continuous'], 'CM', 0, 300e6)
        s['Cont_TCDG']  = eval_suite(fk, lambda c, m, f: m_fig2.get(('TC_DG_MTL', c, m, f)), ['AC_continuous'], 'CM', 0, 300e6)
        # 7 Blind holdouts (CM & DM)
        hnames = [h['case'] for h in holdouts]
        s['Hold_CM_SegDG'] = eval_suite(fk, lambda c, m, f: m_hold.get(('Legacy_DG', c, m, f)), hnames, 'CM', 0, 300e6)
        s['Hold_CM_TCDG']  = eval_suite(fk, lambda c, m, f: m_hold.get(('TC_DG_MTL', c, m, f)), hnames, 'CM', 0, 300e6)
        s['Hold_DM_SegDG'] = eval_suite(fk, lambda c, m, f: m_hold.get(('Legacy_DG', c, m, f)), hnames, 'DM', 0, 300e6)
        s['Hold_DM_TCDG']  = eval_suite(fk, lambda c, m, f: m_hold.get(('TC_DG_MTL', c, m, f)), hnames, 'DM', 0, 300e6)
        for hn in hnames:
            s['Hold_ind_' + hn] = eval_suite(fk, lambda c, m, f: m_hold.get(('TC_DG_MTL', c, m, f)), [hn], 'CM', 0, 300e6)
        # 4 E6 topologies (<= 300 and <= 500 MHz)
        e6names = ['AC_edge2', 'AC_shift70_edge2', 'ACA_double_edge2', 'ACA_double_stagger']
        s['E6_300_SegDG'] = eval_suite(fk, lambda c, m, f: m_e6.get(('Legacy_DG', c, m, f)), e6names, 'CM', 0, 300e6)
        s['E6_300_TCDG']  = eval_suite(fk, lambda c, m, f: m_e6.get(('TC_DG_MTL', c, m, f)), e6names, 'CM', 0, 300e6)
        s['E6_500_SegDG'] = eval_suite(fk, lambda c, m, f: m_e6.get(('Legacy_DG', c, m, f)), e6names, 'CM', 0, 500e6)
        s['E6_500_TCDG']  = eval_suite(fk, lambda c, m, f: m_e6.get(('TC_DG_MTL', c, m, f)), e6names, 'CM', 0, 500e6)
        s['M3_300_TCDG']  = eval_suite(fk, lambda c, m, f: m_e6.get(('TC_DG_MTL', c, m, f)), ['ACA_double_stagger'], 'CM', 0, 300e6)
        s['M3_500_TCDG']  = eval_suite(fk, lambda c, m, f: m_e6.get(('TC_DG_MTL', c, m, f)), ['ACA_double_stagger'], 'CM', 0, 500e6)
        # NonUnif64 vs Unif48 (28 pts on AA_edge2, CC_edge2, AC_edge2, AC_center1)
        s['Refine_Unif48']    = eval_suite(fk, lambda c, m, f: m_fig2.get(('TC_DG_MTL', c, m, f)), ['AA_edge2', 'CC_edge2', 'AC_edge2', 'AC_center1'], 'CM', 1e6, 300e6)
        s['Refine_NonUnif64'] = eval_suite(fk, lambda c, m, f: m_nu.get((c, m, f)),                ['AA_edge2', 'CC_edge2', 'AC_edge2', 'AC_center1'], 'CM', 1e6, 300e6)
        summary[tag_fk] = s

    # Anisotropy crossover & Zc lifts (Fig. 5)
    ud0 = np.array([dB(zc(m_an[('UD_0deg', 'CM', float(f))], 'NEXT_c')) for f in f_aniso])
    ud90 = np.array([dB(zc(m_an[('UD_90deg', 'CM', float(f))], 'NEXT_c')) for f in f_aniso])
    diff_ud = ud90 - ud0
    idx_cross = int(np.where(diff_ud[:-1] * diff_ud[1:] <= 0)[0][0])
    f1, f2 = f_aniso[idx_cross], f_aniso[idx_cross + 1]
    d1, d2 = diff_ud[idx_cross], diff_ud[idx_cross + 1]
    f_cross_MHz = float(np.exp(np.log(f1) + (0.0 - d1) / (d2 - d1) * (np.log(f2) - np.log(f1))) / 1e6)

    rc0 = np.array([dB(zc(m_an[('Rc_0mOhm', 'CM', float(f))], 'NEXT_c')) for f in f_aniso])
    rc500 = np.array([dB(zc(m_an[('Rc_500mOhm', 'CM', float(f))], 'NEXT_c')) for f in f_aniso])
    zc2nh = np.array([dB(zc(m_an[('Zc_500m_2nH', 'CM', float(f))], 'NEXT_c')) for f in f_aniso])
    hi_mask = f_aniso >= 30e6
    summary['fig5_physics'] = dict(
        f_cross_MHz=round(f_cross_MHz, 2),
        max_ud90_over_ud0_dB=round(float(np.max(ud90 - ud0)), 2),
        max_ud0_over_ud90_dB=round(float(np.max(ud0 - ud90)), 2),
        rc500_lift_100kHz_dB=round(float(rc500[0] - rc0[0]), 2),
        lc2nh_lift_30to300MHz_min_dB=round(float(np.min(zc2nh[hi_mask] - rc500[hi_mask])), 2),
        lc2nh_lift_30to300MHz_max_dB=round(float(np.max(zc2nh[hi_mask] - rc500[hi_mask])), 2),
    )

    # Seam elevation over unbroken continuous plate (10-300 MHz, FEKO)
    elev = []
    for f in sorted(k[2] for k in feko_dense if k[0] == 'AC_edge2' and k[1] == 'CM' and 10e6 - 1 <= k[2] <= 300.1e6):
        if ('AC_continuous', 'CM', f) in feko_dense:
            elev.append(dB(zc(feko_dense[('AC_edge2', 'CM', f)], 'NEXT_c')) -
                        dB(zc(feko_dense[('AC_continuous', 'CM', f)], 'NEXT_c')))
    summary['seam_elevation_10to300MHz_dB'] = [round(min(elev), 2), round(max(elev), 2)]

    (CAMP / 'metrics_1p5mm_al6061_unified_sk3.json').write_text(json.dumps(summary, indent=2), encoding='utf-8')
    print(f'[7/7] ALL UNIFIED SK3 DATASETS & METRICS COMPLETE in {time.perf_counter()-t0:.1f}s!')
    print(json.dumps(summary, indent=2))


if __name__ == '__main__':
    main()
