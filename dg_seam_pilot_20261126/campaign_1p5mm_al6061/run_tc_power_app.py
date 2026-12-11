"""Engineering Application (Option A): Asymmetric HV Power Bus (r=1.5 mm, h=6 mm, 50/10 Ohm)
to Low-Voltage CAN Differential Pair (r=0.4 mm, h=4 mm, 60/60 Ohm -> 120 Ohm diff)
crossing a 4-fastener 1.5-mm 6061-T6 Al - CFRP bulkhead (Rc = 50 mOhm per bolt):
  - PWR_healthy4   : 4 fasteners at y = {-45, -15, +15, +45} mm
  - PWR_fault_open : bolt under HV power bus (y = -15 mm) failed open -> {-45, +15, +45} mm

Computes TC-DG-MTL & Seg-DG across all broadband + exact 25 odd PWM harmonics (f0 = 2.5 MHz,
2.5..122.5 MHz) for zero-interpolation time-domain comparison against full-wave FEKO MoM!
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
    MU0, EPS0,
    partial_inductance_y_patches,
    sheet_surface_impedance,
    terminal_admittance_mtl,
)

T_G = 0.0015
SIG_AL = 2.4e7
SIG_CF = 16500.0
RC_FACTOR = 0.002 / (0.005 * T_G)
SIG_RC50 = RC_FACTOR / 0.05  # 5333.3333 S/m -> exact 50 mOhm per 5x2x1.5 mm fastener

# Asymmetric mixed-gauge, mixed-height wire configuration
WIRE_Y = np.array([-0.018, -0.012, +0.014, +0.016], dtype=float)
WIRE_H = np.array([0.006, 0.006, 0.004, 0.004], dtype=float)
WIRE_R = np.array([0.0015, 0.0015, 0.0004, 0.0004], dtype=float)
# End-arm & vertical-pin radii matching FEKO geometry identically
PAIR_CY = np.array([-0.015, +0.015], dtype=float)
PAIR_H  = np.array([0.006, 0.004], dtype=float)
PAIR_ARM_LEN = np.array([0.003, 0.001], dtype=float)
PAIR_ARM_R   = np.array([0.00015, 0.000055], dtype=float)
# Per-port load resistance [P1, P2 (HV near), P3, P4 (HV far), P5, P6 (CAN near), P7, P8 (CAN far)]
R_PORTS = np.array([50.0, 50.0, 10.0, 10.0, 60.0, 60.0, 60.0, 60.0], dtype=float)


def _F_strip(x):
    x = np.asarray(x, float)
    out = np.zeros_like(x)
    m = np.abs(x) > 0.0
    out[m] = 0.5 * x[m] * x[m] * (np.log(np.abs(x[m])) - 1.5)
    return out


def _log_gmd_ss(d, w):
    return (_F_strip(d + w) - 2.0 * _F_strip(d) + _F_strip(d - w)) / (w * w)


def _log_gmd_ws(yw, h, ys, w):
    u1 = (ys - 0.5 * w) - yw
    u2 = (ys + 0.5 * w) - yw
    prim = lambda u: 0.5 * u * np.log(u * u + h * h) - u + h * np.arctan(u / h)
    return (prim(u2) - prim(u1)) / w


def build_asym_section_lc(wire_y, wire_h, wire_r, strip_y, strip_w, include_wires=True, dummy_z=-100.0):
    """Exact p.u.l. L, C for mixed-radius, mixed-height cylindrical wires above coplanar flat strips."""
    nw = len(wire_y) if include_wires else 0
    ns = len(strip_y)
    ntot = nw + ns
    log_d = np.zeros((ntot, ntot), float)
    d0 = np.zeros(ntot, float)
    r0 = 0.00055

    if include_wires:
        for i in range(nw):
            d0[i] = np.hypot(wire_y[i], wire_h[i] - dummy_z)
            for j in range(nw):
                if i == j:
                    log_d[i, j] = np.log(wire_r[i])
                else:
                    log_d[i, j] = np.log(np.hypot(wire_y[i] - wire_y[j], wire_h[i] - wire_h[j]))
            for k in range(ns):
                v = _log_gmd_ws(wire_y[i], wire_h[i], strip_y[k], strip_w)
                log_d[i, nw + k] = log_d[nw + k, i] = v

    for k in range(ns):
        d0[nw + k] = np.hypot(strip_y[k], -dummy_z)
        for m in range(ns):
            log_d[nw + k, nw + m] = _log_gmd_ss(abs(strip_y[k] - strip_y[m]), strip_w)

    L = (MU0 / (2.0 * np.pi)) * (np.log(d0[:, None]) + np.log(d0[None, :]) - log_d - np.log(r0))
    L = 0.5 * (L + L.T)
    C = MU0 * EPS0 * linalg.inv(L)
    C = 0.5 * (C + C.T)
    return L, C


class PowerSignalTCDG:
    """Asymmetric HV power-to-CAN TC-DG-MTL / Seg-DG solver (unified SK3, two_sided=False)."""

    def __init__(self, ng=48, n_sub_half=8, include_transverse=True, shared_Ly=None):
        self.W = 0.120; self.t_g = T_G; self.ng = ng; self.w_g = self.W / ng
        self.strip_y = -0.5 * self.W + (np.arange(ng) + 0.5) * self.w_g
        self.include_transverse = include_transverse

        u = np.linspace(0.0, 1.0, n_sub_half + 1)
        s = 0.5 * (1.0 - np.cos(np.pi * u))
        self.x_nodes = np.r_[0.0, 0.02 + 0.099 * s, 0.121 + 0.099 * s, 0.24]
        self.idx_x02 = 1; self.idx_seam_L = 1 + n_sub_half; self.idx_seam_R = 2 + n_sub_half; self.idx_x22 = 2 + 2 * n_sub_half
        self.n_nodes = len(self.x_nodes)

        self.L_all, self.C_all = build_asym_section_lc(WIRE_Y, WIRE_H, WIRE_R, self.strip_y, self.w_g, True)
        self.L_gnd, self.C_gnd = build_asym_section_lc(WIRE_Y, WIRE_H, WIRE_R, self.strip_y, self.w_g, False)

        self.dx_eff = np.zeros(self.n_nodes)
        for m in range(self.n_nodes):
            dl = (self.x_nodes[m] - self.x_nodes[m - 1]) if (m > 0 and m != self.idx_seam_R) else 0.0
            dr = (self.x_nodes[m + 1] - self.x_nodes[m]) if (m < self.n_nodes - 1 and m != self.idx_seam_L) else 0.0
            self.dx_eff[m] = 0.5 * (dl + dr)

        self.Ly = None
        if include_transverse:
            if shared_Ly is not None:
                self.Ly = shared_Ly
            else:
                centers, widths = [], []
                for m in range(self.n_nodes):
                    xm, dxm = self.x_nodes[m], self.dx_eff[m]
                    xc = 0.5 * dxm if m == 0 else (0.119 - 0.5 * dxm if m == self.idx_seam_L else
                         (0.121 + 0.5 * dxm if m == self.idx_seam_R else (0.24 - 0.5 * dxm if m == self.n_nodes - 1 else xm)))
                    for k in range(self.ng - 1):
                        centers.append((xc, 0.5 * (self.strip_y[k] + self.strip_y[k + 1])))
                        widths.append((dxm, self.w_g))
                self.Ly = partial_inductance_y_patches(np.array(centers), np.array(widths))

        self.L_arm = (MU0 * PAIR_ARM_LEN / (2.0 * np.pi)) * (np.log(2.0 * PAIR_ARM_LEN / PAIR_ARM_R) - 1.0)
        self.L_gnd_lead = (MU0 * PAIR_H / (2.0 * np.pi)) * (np.log(2.0 * PAIR_H / PAIR_ARM_R) - 1.0)
        self.contact_strips = {
            0: np.argsort(np.abs(self.strip_y - PAIR_CY[0]))[:2],
            1: np.argsort(np.abs(self.strip_y - PAIR_CY[1]))[:2],
        }
        self._bridge_cache = {}
        self._ytrans_cache = {}

    def bridge_indices(self, case):
        if case == 'PWR_healthy4':
            centers = (-0.045, -0.015, +0.015, +0.045)
        elif case == 'PWR_fault_open':
            centers = (-0.045, +0.015, +0.045)
        else:
            raise ValueError(case)
        mask = np.zeros(self.ng, dtype=bool)
        for c in centers:
            mask |= (self.strip_y > c - 0.0025) & (self.strip_y < c + 0.0025)
        return np.flatnonzero(mask)

    def _get_bridge_lc(self, case):
        if case not in self._bridge_cache:
            bidx = self.bridge_indices(case)
            L_b, C_b = build_asym_section_lc(WIRE_Y, WIRE_H, WIRE_R, self.strip_y[bidx], self.w_g, True)
            self._bridge_cache[case] = (bidx, L_b, C_b)
        return self._bridge_cache[case]

    def solve_cm(self, case, f_Hz, sig_B=SIG_RC50):
        """Solve CM HV power-bus drive e = [1, 1, 0, 0, 0, 0, 0, 0] V behind R_PORTS = [50,50,10,10,60,60,60,60] Ohm."""
        omega = 2.0 * np.pi * f_Hz
        Zs_L = sheet_surface_impedance(f_Hz, SIG_AL, self.t_g, False)
        Zs_R = sheet_surface_impedance(f_Hz, SIG_CF, self.t_g, False)
        Zs_B = sheet_surface_impedance(f_Hz, sig_B, self.t_g, False)

        node_has_wires = [self.idx_x02 <= m <= self.idx_x22 for m in range(self.n_nodes)]
        node_sizes = [(4 + self.ng) if hw else self.ng for hw in node_has_wires]
        offsets = np.r_[0, np.cumsum(node_sizes)]
        n_pw = int(offsets[-1])
        idx_N = [n_pw + k for k in range(4)]
        n_tot = n_pw + 4
        Y_glob = np.zeros((n_tot, n_tot), dtype=complex)

        g_ids = lambda m: np.arange(offsets[m] + (4 if node_has_wires[m] else 0),
                                    offsets[m] + (4 if node_has_wires[m] else 0) + self.ng)
        w_ids = lambda m: np.arange(offsets[m], offsets[m] + 4)

        for m in range(self.n_nodes - 1):
            dx = self.x_nodes[m + 1] - self.x_nodes[m]
            if m == self.idx_seam_L:
                bidx, L_b, C_b = self._get_bridge_lc(case)
                Z = 1j * omega * L_b.copy()
                Z[4:, 4:] += (Zs_B / self.w_g) * np.eye(len(bidx))
                Y_sec = terminal_admittance_mtl(Z, 1j * omega * C_b, dx)
                ids = np.r_[w_ids(m), g_ids(m)[bidx], w_ids(m + 1), g_ids(m + 1)[bidx]]
                Y_glob[np.ix_(ids, ids)] += Y_sec
            elif node_has_wires[m] and node_has_wires[m + 1]:
                Zs_use = Zs_L if m < self.idx_seam_L else Zs_R
                Z = 1j * omega * self.L_all.copy()
                Z[4:, 4:] += (Zs_use / self.w_g) * np.eye(self.ng)
                Y_sec = terminal_admittance_mtl(Z, 1j * omega * self.C_all, dx)
                ids = np.r_[w_ids(m), g_ids(m), w_ids(m + 1), g_ids(m + 1)]
                Y_glob[np.ix_(ids, ids)] += Y_sec
            else:
                Zs_use = Zs_L if m < self.idx_seam_L else Zs_R
                Z = 1j * omega * self.L_gnd.copy() + (Zs_use / self.w_g) * np.eye(self.ng)
                Y_sec = terminal_admittance_mtl(Z, 1j * omega * self.C_gnd, dx)
                ids = np.r_[g_ids(m), g_ids(m + 1)]
                Y_glob[np.ix_(ids, ids)] += Y_sec

        if self.include_transverse:
            ckey = float(f_Hz)
            if ckey in self._ytrans_cache:
                Y_trans = self._ytrans_cache[ckey]
            else:
                n_y = self.n_nodes * (self.ng - 1)
                Z_int_diag = np.empty(n_y, dtype=complex)
                ri, cj, vv = [], [], []
                row = 0
                for m in range(self.n_nodes):
                    Zs_use = Zs_L if m <= self.idx_seam_L else Zs_R
                    zb = Zs_use * (self.w_g / self.dx_eff[m])
                    gid = g_ids(m)
                    for k in range(self.ng - 1):
                        Z_int_diag[row] = zb
                        ri.extend((row, row)); cj.extend((gid[k], gid[k + 1])); vv.extend((-1.0, +1.0))
                        row += 1
                A_sp = sparse.csc_matrix((vv, (ri, cj)), shape=(n_y, n_tot))
                Z_inv = linalg.inv(np.diag(Z_int_diag) + 1j * omega * self.Ly, overwrite_a=True)
                Y_trans = (A_sp.T @ (A_sp.T @ Z_inv.T).T)
                self._ytrans_cache[ckey] = Y_trans
            Y_glob += 0.5 * (Y_trans + Y_trans.T)
        else:
            Y_star = (np.eye(self.ng) - np.ones((self.ng, self.ng)) / self.ng) / 0.001
            for m in (0, self.n_nodes - 1):
                gid = g_ids(m)
                Y_glob[np.ix_(gid, gid)] += Y_star

        port_meta = []
        for pair in (0, 1):
            Y_gnd_half = 0.5 / (1j * omega * self.L_gnd_lead[pair])
            for side, m_end in enumerate((self.idx_x02, self.idx_x22)):
                nn = idx_N[2 * pair + side]
                gid = g_ids(m_end)
                for cs in self.contact_strips[pair]:
                    gn = gid[cs]
                    Y_glob[nn, nn] += Y_gnd_half; Y_glob[gn, gn] += Y_gnd_half
                    Y_glob[nn, gn] -= Y_gnd_half; Y_glob[gn, nn] -= Y_gnd_half
                wid = w_ids(m_end)
                for leg in (0, 1):
                    p = 4 * pair + 2 * side + leg
                    Y_arm = 1.0 / (R_PORTS[p] + 1j * omega * self.L_arm[pair])
                    wn = wid[2 * pair + leg]
                    Y_glob[nn, nn] += Y_arm; Y_glob[wn, wn] += Y_arm
                    Y_glob[nn, wn] -= Y_arm; Y_glob[wn, nn] -= Y_arm
                    port_meta.append((p, nn, wn, Y_arm))

        sc = np.sqrt(np.maximum(np.abs(np.diag(Y_glob)), 1e-30))
        lu = linalg.lu_factor((Y_glob / sc[:, None]) / sc[None, :])

        # Unit open-circuit Thévenin CM excitation on HV power bus: e = [1, 1, 0..0] V
        e = np.array([1.0, 1.0, 0, 0, 0, 0, 0, 0], dtype=complex)
        rhs = np.zeros(n_tot, dtype=complex)
        for p, nn, wn, Y_arm in port_meta:
            if e[p] != 0.0:
                rhs[wn] += e[p] * Y_arm; rhs[nn] -= e[p] * Y_arm
        V = linalg.lu_solve(lu, rhs / sc) / sc
        ip = np.array([(e[p] + V[nn] - V[wn]) * Y_arm for p, nn, wn, Y_arm in port_meta])
        vp = e - R_PORTS * ip

        # Transfer functions referenced to OPEN-CIRCUIT Thévenin source voltage V_oc = 1 V
        # (exact for time-domain PWM voltage source behind 50-Ohm LISN!) AND loaded ratio v_next / v_drv
        v_drv_c = 0.5 * (vp[0] + vp[1])
        v_next_c = 0.5 * (vp[4] + vp[5])
        v_fext_c = 0.5 * (vp[6] + vp[7])
        v_next_d = vp[5] - vp[4]
        return dict(
            H_next_oc=v_next_c,
            H_fext_oc=v_fext_c,
            H_next_dm_oc=v_next_d,
            XT_next_c=v_next_c / v_drv_c,
            XT_fext_c=v_fext_c / v_drv_c,
            v_drv_c=v_drv_c,
        )


def get_freq_grid():
    """31 exact FEKO frequencies: 25 exact odd PWM harmonics (2.5..122.5 MHz, f0=2.5 MHz)
    + 4 CISPR-25 low-freq points (0.15, 0.3, 0.6, 1.0 MHz) + 2 high-freq points (200, 300 MHz).
    """
    f_harm = np.array([(2 * k + 1) * 2.5e6 for k in range(25)], dtype=float)
    f_extra = np.array([0.15e6, 0.3e6, 0.6e6, 1.0e6, 200e6, 300e6], dtype=float)
    return np.unique(np.r_[f_extra, f_harm])


def main():
    t0 = time.perf_counter()
    f_feko = get_freq_grid()
    f_smooth = np.unique(np.round(np.r_[np.geomspace(1.5e5, 3e8, 36), f_feko], 1))

    mod_tc = PowerSignalTCDG(ng=48, n_sub_half=8, include_transverse=True)
    mod_lg = PowerSignalTCDG(ng=48, n_sub_half=8, include_transverse=False)

    rows = []
    for case in ('PWR_healthy4', 'PWR_fault_open'):
        for mname, mod in [('TC_DG_MTL', mod_tc), ('Legacy_DG', mod_lg)]:
            for f in f_smooth:
                ans = mod.solve_cm(case, float(f))
                r = dict(method=mname, case=case, f_Hz=float(f))
                for k, z in ans.items():
                    r[k + '_real'] = float(z.real); r[k + '_imag'] = float(z.imag)
                rows.append(r)
        print(f'POWER APP TC DONE {case} ({time.perf_counter()-t0:.1f}s)', flush=True)

    with (CAMP / 'dg_1p5mm_power_app.csv').open('w', newline='') as h:
        w = csv.DictWriter(h, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

    # Print quick preview of Healthy vs Faulted jump at 10, 30, 100 MHz!
    mp = {(r['method'], r['case'], float(r['f_Hz'])): r for r in rows}
    dB = lambda r, k: 20.0 * np.log10(max(abs(complex(r[k + '_real'], r[k + '_imag'])), 1e-30))
    for f in (1e6, 10e6, 32.5e6, 102.5e6, 200e6):
        f_hit = float(f_smooth[np.argmin(np.abs(f_smooth - f))])
        h_tc = dB(mp[('TC_DG_MTL', 'PWR_healthy4', f_hit)], 'H_next_oc')
        f_tc = dB(mp[('TC_DG_MTL', 'PWR_fault_open', f_hit)], 'H_next_oc')
        h_lg = dB(mp[('Legacy_DG', 'PWR_healthy4', f_hit)], 'H_next_oc')
        f_lg = dB(mp[('Legacy_DG', 'PWR_fault_open', f_hit)], 'H_next_oc')
        print(f'f={f_hit/1e6:6.2f} MHz | H_next_oc: TC Healthy={h_tc:6.2f} dB, Fault={f_tc:6.2f} dB (delta={f_tc-h_tc:+5.2f} dB) | '
              f'SegDG Healthy={h_lg:6.2f}, Fault={f_lg:6.2f} dB')


if __name__ == '__main__':
    main()
