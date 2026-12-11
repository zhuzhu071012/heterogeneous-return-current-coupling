"""Task 1: Non-uniform transverse-strip TC-DG-MTL refinement (zero fitting parameters).

Tests whether refining transverse strip widths under the wire pairs & center fastener
(w_g ~ 0.83-1.0 mm) + finer longitudinal clustering near the seam reduces the remaining
1-2 dB residuals on AC_center1 (CM) and DM FEXT, with clean ablation of arm-to-plate
y-directed mutual inductance (M_arm_y).
"""
from pathlib import Path
import csv, json, platform, time
import numpy as np
from scipy import linalg

from tc_dg_mtl import (
    MU0, EPS0,
    partial_inductance_y_patches,
    sheet_surface_impedance,
    terminal_admittance_mtl,
)

assert platform.node().upper() == 'DESKTOP-730NDTB'


def _F_strip(x):
    x = np.asarray(x, float)
    out = np.zeros_like(x)
    m = np.abs(x) > 0.0
    out[m] = 0.5 * x[m] * x[m] * (np.log(np.abs(x[m])) - 1.5)
    return out


def _log_gmd_nonuniform_strips(d, wa, wb):
    """Exact closed-form average of ln|y - y'| over two coplanar strips of widths wa, wb separated by d."""
    return (
        _F_strip(d + 0.5 * (wa + wb))
        - _F_strip(d + 0.5 * (wa - wb))
        - _F_strip(d - 0.5 * (wa - wb))
        + _F_strip(d - 0.5 * (wa + wb))
    ) / (wa * wb)


def _log_gmd_wire_strip(yw, h, ys, w):
    u1 = (ys - 0.5 * w) - yw
    u2 = (ys + 0.5 * w) - yw
    def prim(u):
        return 0.5 * u * np.log(u * u + h * h) - u + h * np.arctan(u / h)
    return (prim(u2) - prim(u1)) / w


def build_nonuniform_lc(wire_y, wire_h, wire_r, strip_y, strip_w, include_wires=True, dummy_z=-100.0):
    nw = len(wire_y) if include_wires else 0
    ns = len(strip_y)
    ntot = nw + ns
    log_d = np.zeros((ntot, ntot), float)
    d0 = np.zeros(ntot, float)

    if include_wires:
        for i in range(nw):
            d0[i] = np.hypot(wire_y[i], wire_h - dummy_z)
            for j in range(nw):
                log_d[i, j] = np.log(wire_r) if i == j else np.log(abs(wire_y[i] - wire_y[j]))
            for k in range(ns):
                val = _log_gmd_wire_strip(wire_y[i], wire_h, strip_y[k], strip_w[k])
                log_d[i, nw + k] = val
                log_d[nw + k, i] = val

    for k in range(ns):
        d0[nw + k] = np.hypot(strip_y[k], 0.0 - dummy_z)
        for m in range(k, ns):
            val = _log_gmd_nonuniform_strips(abs(strip_y[k] - strip_y[m]), strip_w[k], strip_w[m])
            log_d[nw + k, nw + m] = val
            log_d[nw + m, nw + k] = val

    r0 = wire_r
    L = (MU0 / (2.0 * np.pi)) * (np.log(d0[:, None]) + np.log(d0[None, :]) - log_d - np.log(r0))
    L = 0.5 * (L + L.T)
    C = MU0 * EPS0 * linalg.inv(L)
    C = 0.5 * (C + C.T)
    return L, C


def build_nonuniform_y_edges():
    """Graded strip edges covering [-60, +60] mm:
    - Fine ~0.833 mm strips under both wire pairs & center fastener ([-15, +15] mm)
    - Exact alignment at +/-2.5, +/-10, +/-37.5, +/-42.5, +/-47.5 mm
    """
    e1 = np.linspace(-0.060, -0.0425, 5)[:-1]     # ~4.375 mm outer
    e2 = np.linspace(-0.0425, -0.0375, 5)[:-1]    # 1.25 mm on edge fastener (4 strips!)
    e3 = np.linspace(-0.0375, -0.0150, 7)[:-1]    # 3.75 mm transition
    e4 = np.linspace(-0.0150, -0.0025, 16)[:-1]   # 0.833 mm under aggressor pair (exact -0.010!)
    e5 = np.linspace(-0.0025, +0.0025, 7)[:-1]    # 0.833 mm on center fastener (6 strips!)
    e6 = np.linspace(+0.0025, +0.0150, 16)[:-1]   # 0.833 mm under victim pair (exact +0.010!)
    e7 = np.linspace(+0.0150, +0.0375, 7)[:-1]    # 3.75 mm transition
    e8 = np.linspace(+0.0375, +0.0425, 5)[:-1]    # 1.25 mm on edge fastener (4 strips!)
    e9 = np.linspace(+0.0425, +0.0600, 5)         # ~4.375 mm outer
    edges = np.round(np.r_[e1, e2, e3, e4, e5, e6, e7, e8, e9], 12)
    assert len(np.unique(edges)) == len(edges)
    return edges


class NonUniformTCDG:
    def __init__(self, n_sub_half=10, wire_h=0.004, seam_cluster_pow=1.5):
        self.W = 0.120
        self.t_g = 0.0013
        self.y_edges = build_nonuniform_y_edges()
        self.strip_y = 0.5 * (self.y_edges[:-1] + self.y_edges[1:])
        self.strip_w = np.diff(self.y_edges)
        self.ng = len(self.strip_y)
        self.wire_y = np.array([-0.0111, -0.0089, 0.0089, 0.0111])
        self.wire_h = wire_h
        self.wire_r = 0.00055
        self.arm_r = 0.000055

        # Graded longitudinal nodes: clustered near wire ends AND tightly near seam x=0.119/0.121
        u = np.linspace(0.0, 1.0, n_sub_half + 1)
        # Asymmetric clustering: sharper toward seam (u=1 for left, u=0 for right)
        s_left = 1.0 - (1.0 - 0.5 * (1.0 - np.cos(np.pi * u)))**seam_cluster_pow
        s_right = (0.5 * (1.0 - np.cos(np.pi * u)))**seam_cluster_pow
        x_left_active = 0.02 + (0.119 - 0.02) * s_left
        x_right_active = 0.121 + (0.22 - 0.121) * s_right
        self.x_nodes = np.r_[0.0, 0.01, x_left_active, x_right_active, 0.23, 0.24]
        self.idx_x02 = 2
        self.idx_seam_L = 2 + n_sub_half
        self.idx_seam_R = 3 + n_sub_half
        self.idx_x22 = 3 + 2 * n_sub_half
        self.n_nodes = len(self.x_nodes)

        self.L_all, self.C_all = build_nonuniform_lc(self.wire_y, self.wire_h, self.wire_r, self.strip_y, self.strip_w, True)
        self.L_gnd, self.C_gnd = build_nonuniform_lc(self.wire_y, self.wire_h, self.wire_r, self.strip_y, self.strip_w, False)

        self.dx_eff = np.zeros(self.n_nodes)
        for m in range(self.n_nodes):
            dl = (self.x_nodes[m] - self.x_nodes[m - 1]) if (m > 0 and m != self.idx_seam_R) else 0.0
            dr = (self.x_nodes[m + 1] - self.x_nodes[m]) if (m < self.n_nodes - 1 and m != self.idx_seam_L) else 0.0
            self.dx_eff[m] = 0.5 * (dl + dr)

        # Transverse branch lengths s_k = y_{k+1} - y_k (non-uniform!)
        self.trans_s = np.diff(self.strip_y)
        self.trans_yc = 0.5 * (self.strip_y[:-1] + self.strip_y[1:])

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
                centers.append((xc, self.trans_yc[k]))
                widths.append((dxm, self.trans_s[k]))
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
        else:
            raise ValueError(seam_type)

    def _get_bridge_lc(self, seam_type):
        if seam_type not in self._bridge_lc_cache:
            bidx = self.bridge_indices(seam_type)
            L_b, C_b = build_nonuniform_lc(self.wire_y, self.wire_h, self.wire_r, self.strip_y[bidx], self.strip_w[bidx], True)
            self._bridge_lc_cache[seam_type] = (bidx, L_b, C_b)
        return self._bridge_lc_cache[seam_type]

    def solve(self, kind, seam_type, f_Hz, R_load=50.0):
        omega = 2.0 * np.pi * f_Hz
        sig_L = 3.5e7 if kind[0] == 'A' else 16500.0
        sig_R = 3.5e7 if kind[1] == 'A' else 16500.0
        Zs_L = sheet_surface_impedance(f_Hz, sig_L, self.t_g, True)
        Zs_R = sheet_surface_impedance(f_Hz, sig_R, self.t_g, True)
        Zs_B = sheet_surface_impedance(f_Hz, 3.5e7, self.t_g, True)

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
                if seam_type == 'continuous':
                    Zs_use = 0.5 * (Zs_L + Zs_R)
                    Z = 1j * omega * self.L_all.copy()
                    Z[4:, 4:] += np.diag(Zs_use / self.strip_w)
                    Y = 1j * omega * self.C_all
                    Y_sec = terminal_admittance_mtl(Z, Y, dx)
                    ids = np.r_[w_ids(m), g_ids(m), w_ids(m + 1), g_ids(m + 1)]
                    Y_glob[np.ix_(ids, ids)] += Y_sec
                else:
                    bidx, L_b, C_b = self._get_bridge_lc(seam_type)
                    Z = 1j * omega * L_b.copy()
                    Z[4:, 4:] += np.diag(Zs_B / self.strip_w[bidx])
                    Y = 1j * omega * C_b
                    Y_sec = terminal_admittance_mtl(Z, Y, dx)
                    ids = np.r_[w_ids(m), g_ids(m)[bidx], w_ids(m + 1), g_ids(m + 1)[bidx]]
                    Y_glob[np.ix_(ids, ids)] += Y_sec
            elif node_has_wires[m] and node_has_wires[m + 1]:
                Zs_use = Zs_L if m < self.idx_seam_L else Zs_R
                Z = 1j * omega * self.L_all.copy()
                Z[4:, 4:] += np.diag(Zs_use / self.strip_w)
                Y = 1j * omega * self.C_all
                Y_sec = terminal_admittance_mtl(Z, Y, dx)
                ids = np.r_[w_ids(m), g_ids(m), w_ids(m + 1), g_ids(m + 1)]
                Y_glob[np.ix_(ids, ids)] += Y_sec
            else:
                Zs_use = Zs_L if m < self.idx_seam_L else Zs_R
                Z = 1j * omega * self.L_gnd.copy()
                Z += np.diag(Zs_use / self.strip_w)
                Y = 1j * omega * self.C_gnd
                Y_sec = terminal_admittance_mtl(Z, Y, dx)
                ids = np.r_[g_ids(m), g_ids(m + 1)]
                Y_glob[np.ix_(ids, ids)] += Y_sec

        # Transverse network with non-uniform lengths trans_s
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
        Y_trans = A_y.T @ linalg.solve(Z_y, A_y)
        Y_glob += 0.5 * (Y_trans + Y_trans.T)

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
            vals = dict(drive_d=vd, drive_c=vc)
            for name, k in [('NEXT', 4), ('FEXT', 6), ('through', 2)]:
                vals[name + '_d'] = (vp[k + 1] - vp[k]) / den
                vals[name + '_c'] = 0.5 * (vp[k + 1] + vp[k]) / den
            results[mode] = vals
        return results


def main():
    P = Path(__file__).resolve().parent
    tic = time.perf_counter()
    mod = NonUniformTCDG(n_sub_half=10, wire_h=0.004, seam_cluster_pow=1.5)
    t_setup = time.perf_counter() - tic

    freqs = [1e6, 10e6, 100e6, 300e6]
    cases = [
        ('AA', 'continuous'), ('CC', 'continuous'), ('AC', 'continuous'),
        ('AA', 'edge2'), ('CC', 'edge2'), ('AC', 'edge2'), ('AC', 'center1'),
    ]
    rows = []
    t_solve = time.perf_counter()
    for kind, seam in cases:
        for f in freqs:
            ans = mod.solve(kind, seam, f)
            for mode in ('DM', 'CM'):
                r = dict(method='TC_DG_NonUnif', kind=kind, seam=seam, mode=mode, f_Hz=f)
                for k, z in ans[mode].items():
                    r[k + '_real'] = float(z.real)
                    r[k + '_imag'] = float(z.imag)
                rows.append(r)
    t_solve_s = time.perf_counter() - t_solve

    with (P / 'dg_nonuniform_responses.csv').open('w', newline='') as h:
        w = csv.DictWriter(h, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

    summary = dict(ng=mod.ng, n_nodes=mod.n_nodes, setup_seconds=round(t_setup, 3),
                   solve_28cases_seconds=round(t_solve_s, 3), seconds_per_case=round(t_solve_s / 28.0, 3))
    (P / 'dg_nonuniform_summary.json').write_text(json.dumps(summary, indent=2), encoding='utf-8')
    print('NONUNIFORM COMPLETE', json.dumps(summary), flush=True)


if __name__ == '__main__':
    main()
