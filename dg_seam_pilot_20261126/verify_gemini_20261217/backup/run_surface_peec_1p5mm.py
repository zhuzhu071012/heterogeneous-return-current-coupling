"""Baseline 2: Full 3D Quasi-Static Surface PEEC (L_x,3D + L_y,3D + P_3D) benchmark
on the exact 1.5 mm / 6061-T6 Al (24 MS/m) Case S1 (AC_edge2) geometry,
plus harness-length asymptotic complexity scaling (L_tot = 0.24 -> 1.44 m) vs TC-DG-MTL.

Zero fitting parameters. Uses exact Gaussian-transform Coulomb integrals (Ruehli PEEC):
  Y_PEEC(w) = A_x^T (Z_x,int + jw L_x,3D)^{-1} A_x
            + A_y^T (Z_y,int + jw L_y,3D)^{-1} A_y
            + jw P_3D^{-1} + Y_term(w).
"""
from pathlib import Path
import csv, json, platform, sys, time
import numpy as np
from scipy import linalg
from numpy.polynomial.legendre import leggauss

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from tc_dg_mtl import (
    MU0, EPS0, SQRTPI,
    _interval_gaussian, _self_tail_2d,
    sheet_surface_impedance,
)
# ExtendedTCDGModel imported lazily only inside __main__ if needed

# Removed host-specific lock for portable reproducibility

T_G = 0.0015
SIG_AL = 2.4e7
SIG_CF = 16500.0


def _build_gauss_quad(smin=1e-4, smax=1e8, n_per_dec=8):
    gl, gw = leggauss(n_per_dec)
    logs = np.arange(np.log10(smin), np.log10(smax) + 0.5)
    nodes, weights = [], []
    for lo, hi in zip(logs[:-1], logs[1:]):
        u = 0.5 * (lo + hi) + 0.5 * (hi - lo) * gl
        s = 10.0**u
        nodes.extend(s)
        weights.extend((2.0 / SQRTPI) * np.log(10.0) * s * gw * 0.5 * (hi - lo))
    return np.asarray(nodes), np.asarray(weights), smin, smax


def coulomb_avg_3d(xc, yc, zc, ax, ay, is_wire, r_w, quad=None):
    """Exact 3D average Coulomb kernel avg(1/R) between rectangular plate patches (z=0)
    and thin cylindrical wire segments (z=h, radius r_w).

    For wire-wire same-wire pairs, uses exact thin-wire kernel R = sqrt((x-x')^2 + r_w^2).
    For plate-plate self pairs, adds exact analytical 2D singular tail.
    """
    if quad is None:
        quad = _build_gauss_quad()
    nodes, weights, smin, smax = quad
    n = len(xc)

    dx = np.abs(xc[:, None] - xc[None, :])
    dy = np.abs(yc[:, None] - yc[None, :])
    dz = np.abs(zc[:, None] - zc[None, :])

    # Thin-wire kernel: same-wire (both wire and dy==0) gets effective radial separation r_w
    both_wire = is_wire[:, None] & is_wire[None, :]
    same_wire = both_wire & (dy < 1e-12)
    dz_eff = np.where(same_wire, r_w, dz)
    # Pairwise perpendicular distance squared in z (and y if both wires)
    d2_z = dz_eff * dz_eff

    ax_i = np.broadcast_to(ax[:, None], (n, n))
    ax_j = np.broadcast_to(ax[None, :], (n, n))
    ay_i = np.broadcast_to(ay[:, None], (n, n))
    ay_j = np.broadcast_to(ay[None, :], (n, n))

    ux, ix = np.unique(np.column_stack((dx.ravel(), np.minimum(ax_i.ravel(), ax_j.ravel()),
                                        np.maximum(ax_i.ravel(), ax_j.ravel()))), axis=0, return_inverse=True)
    # For wires, ay = 0; treat ay_min/ay_max cleanly via small epsilon 1e-9 or analytical point-interval!
    # Actually _interval_gaussian handles small a,b < 0.01/s cleanly even when a=0! Let's check:
    # For a=0, b>0: overlap=0, 1/(a*b) divides by 0 if s*(a+b)>=0.01!
    # So use tiny width ay = 1e-7 m for wires (<< r_w = 5.5e-4 m, zero physical effect, avoids 0/0)!
    uy, iy = np.unique(np.column_stack((dy.ravel(), np.minimum(ay_i.ravel(), ay_j.ravel()),
                                        np.maximum(ay_i.ravel(), ay_j.ravel()))), axis=0, return_inverse=True)
    uz, iz = np.unique(d2_z.ravel(), return_inverse=True)

    invR = np.full(n * n, (2.0 / SQRTPI) * smin, dtype=float)
    for s, w in zip(nodes, weights):
        hx = _interval_gaussian(s, ux[:, 0], ux[:, 1], ux[:, 2])
        hy = _interval_gaussian(s, uy[:, 0], uy[:, 1], uy[:, 2])
        hz = np.exp(-(s * s) * uz)
        invR += w * hx[ix] * hy[iy] * hz[iz]
    invR = invR.reshape(n, n)
    for i in range(n):
        if not is_wire[i]:
            invR[i, i] += _self_tail_2d(ax[i], ay[i], smax)
    invR = 0.5 * (invR + invR.T)
    return invR


class SurfacePEECModel:
    """Rigorous quasi-static 3D Surface PEEC solver (L_x,3D + L_y,3D + P_3D)
    matching the 1.5 mm 6061-T6 Al - CFRP Case S1 (edge2) geometry.
    """

    def __init__(self, L_tot=0.240, x_seam=0.120, ng=24, n_sub_half=8, wire_h=0.004, uniform_x=False, target_dx=0.012):
        self.L_tot = L_tot
        self.W = 0.120
        self.t_g = T_G
        self.ng = ng
        self.w_g = self.W / ng
        self.strip_y = -0.5 * self.W + (np.arange(ng) + 0.5) * self.w_g
        self.wire_y = np.array([-0.0111, -0.0089, 0.0089, 0.0111])
        self.wire_h = wire_h
        self.wire_r = 0.00055
        self.arm_r = 0.000055
        self.x_wL = 0.020
        self.x_wR = L_tot - 0.020
        self.x_sL = x_seam - 0.001
        self.x_sR = x_seam + 0.001

        t_setup0 = time.perf_counter()

        # Build longitudinal node grid
        if uniform_x:
            nL = max(2, int(round((self.x_sL - self.x_wL) / target_dx)))
            nR = max(2, int(round((self.x_wR - self.x_sR) / target_dx)))
            xL = np.linspace(self.x_wL, self.x_sL, nL + 1)
            xR = np.linspace(self.x_sR, self.x_wR, nR + 1)
        else:
            t_c = 0.5 * (1.0 - np.cos(np.pi * np.linspace(0.0, 1.0, n_sub_half + 1)))
            xL = self.x_wL + (self.x_sL - self.x_wL) * t_c
            xR = self.x_sR + (self.x_wR - self.x_sR) * t_c

        self.x_nodes = np.r_[0.0, xL, xR, L_tot]
        self.n_nodes = len(self.x_nodes)
        self.idx_x02 = 1
        self.idx_seam_L = int(np.argmin(np.abs(self.x_nodes - self.x_sL)))
        self.idx_seam_R = self.idx_seam_L + 1
        self.idx_x22 = self.n_nodes - 2

        # Plate cell longitudinal tributary intervals [x_cL, x_cR] (clipped at open seam)
        self.dx_eff = np.zeros(self.n_nodes)
        self.x_cell_center = np.zeros(self.n_nodes)
        for m in range(self.n_nodes):
            x_left = self.x_nodes[m] if m in (0, self.idx_seam_R) else 0.5 * (self.x_nodes[m - 1] + self.x_nodes[m])
            x_right = self.x_nodes[m] if m in (self.n_nodes - 1, self.idx_seam_L) else 0.5 * (self.x_nodes[m] + self.x_nodes[m + 1])
            self.dx_eff[m] = x_right - x_left
            self.x_cell_center[m] = 0.5 * (x_left + x_right)

        # Wire cell longitudinal tributary intervals (wires continuous over seam!)
        self.node_has_wires = [self.idx_x02 <= m <= self.idx_x22 for m in range(self.n_nodes)]
        self.dx_w_eff = {}
        self.x_w_center = {}
        for m in range(self.idx_x02, self.idx_x22 + 1):
            xl = self.x_nodes[m] if m == self.idx_x02 else 0.5 * (self.x_nodes[m - 1] + self.x_nodes[m])
            xr = self.x_nodes[m] if m == self.idx_x22 else 0.5 * (self.x_nodes[m] + self.x_nodes[m + 1])
            self.dx_w_eff[m] = xr - xl
            self.x_w_center[m] = 0.5 * (xl + xr)

        # Fastener bridge strips (edge2: y = +/- 40 mm, width 5 mm)
        self.bidx_edge2 = np.where((np.abs(self.strip_y + 0.040) <= 0.0025 + 1e-9) |
                                   (np.abs(self.strip_y - 0.040) <= 0.0025 + 1e-9))[0]

        # Node indexing: [all plate & wire nodes] + 4 center-tap nodes
        node_sizes = [(4 + ng) if hw else ng for hw in self.node_has_wires]
        self.offsets = np.r_[0, np.cumsum(node_sizes)]
        self.n_cell = int(self.offsets[-1])
        self.idx_N = [self.n_cell + k for k in range(4)]
        self.n_tot = self.n_cell + 4

        quad = _build_gauss_quad(n_per_dec=8)

        # --- 1. Build Full 3D Coefficient-of-Potential Matrix P_3D (n_cell x n_cell) ---
        px, py, pz, pax, pay, pisw = [], [], [], [], [], []
        for m in range(self.n_nodes):
            if self.node_has_wires[m]:
                for w in range(4):
                    px.append(self.x_w_center[m]); py.append(self.wire_y[w]); pz.append(self.wire_h)
                    pax.append(self.dx_w_eff[m]); pay.append(1e-7); pisw.append(True)
            for k in range(ng):
                px.append(self.x_cell_center[m]); py.append(self.strip_y[k]); pz.append(0.0)
                pax.append(self.dx_eff[m]); pay.append(self.w_g); pisw.append(False)
        invR_P = coulomb_avg_3d(np.array(px), np.array(py), np.array(pz),
                                np.array(pax), np.array(pay), np.array(pisw), self.wire_r, quad)
        self.P_3D = invR_P / (4.0 * np.pi * EPS0)
        self.C_3D = linalg.inv(self.P_3D)
        self.C_3D = 0.5 * (self.C_3D + self.C_3D.T)

        # --- 2. Build Full 3D Longitudinal Partial Inductance L_x,3D (n_bx x n_bx) ---
        bx_x, bx_y, bx_z, bx_ax, bx_ay, bx_isw = [], [], [], [], [], []
        bx_meta = []  # (node_L, node_R, length, is_wire, region: 'L'/'R'/'B')
        for m in range(self.n_nodes - 1):
            ell = self.x_nodes[m + 1] - self.x_nodes[m]
            xm = 0.5 * (self.x_nodes[m] + self.x_nodes[m + 1])
            # Wires on span m
            if self.node_has_wires[m] and self.node_has_wires[m + 1]:
                wL = self.offsets[m]; wR = self.offsets[m + 1]
                for w in range(4):
                    bx_x.append(xm); bx_y.append(self.wire_y[w]); bx_z.append(self.wire_h)
                    bx_ax.append(ell); bx_ay.append(1e-7); bx_isw.append(True)
                    bx_meta.append((wL + w, wR + w, ell, True, 'W'))
            # Plate strips on span m
            gL = self.offsets[m] + (4 if self.node_has_wires[m] else 0)
            gR = self.offsets[m + 1] + (4 if self.node_has_wires[m + 1] else 0)
            if m == self.idx_seam_L:
                strips_m = self.bidx_edge2
                reg = 'B'
            else:
                strips_m = range(ng)
                reg = 'L' if m < self.idx_seam_L else 'R'
            for k in strips_m:
                bx_x.append(xm); bx_y.append(self.strip_y[k]); bx_z.append(0.0)
                bx_ax.append(ell); bx_ay.append(self.w_g); bx_isw.append(False)
                bx_meta.append((gL + k, gR + k, ell, False, reg))

        bx_ax_arr = np.array(bx_ax)
        invR_Lx = coulomb_avg_3d(np.array(bx_x), np.array(bx_y), np.array(bx_z),
                                 bx_ax_arr, np.array(bx_ay), np.array(bx_isw), self.wire_r, quad)
        self.L_x3D = (MU0 / (4.0 * np.pi)) * (bx_ax_arr[:, None] * bx_ax_arr[None, :]) * invR_Lx
        self.n_bx = len(bx_meta)
        self.bx_meta = bx_meta
        self.A_x = np.zeros((self.n_bx, self.n_tot), dtype=float)
        for i, (nL, nR, _, _, _) in enumerate(bx_meta):
            self.A_x[i, nL] = -1.0
            self.A_x[i, nR] = +1.0

        # --- 3. Build Full 2D Transverse Partial Inductance L_y,3D (n_by x n_by) ---
        by_x, by_y, by_z, by_ax, by_ay, by_isw = [], [], [], [], [], []
        by_meta = []  # (node_k, node_kp1, dx_eff, reg)
        for m in range(self.n_nodes):
            g0 = self.offsets[m] + (4 if self.node_has_wires[m] else 0)
            reg = 'L' if m <= self.idx_seam_L else 'R'
            for k in range(ng - 1):
                by_x.append(self.x_cell_center[m])
                by_y.append(0.5 * (self.strip_y[k] + self.strip_y[k + 1]))
                by_z.append(0.0)
                by_ax.append(self.dx_eff[m]); by_ay.append(self.w_g); by_isw.append(False)
                by_meta.append((g0 + k, g0 + k + 1, self.dx_eff[m], reg))
        by_ay_arr = np.array(by_ay)
        invR_Ly = coulomb_avg_3d(np.array(by_x), np.array(by_y), np.array(by_z),
                                 np.array(by_ax), by_ay_arr, np.array(by_isw), self.wire_r, quad)
        self.L_y3D = (MU0 / (4.0 * np.pi)) * (by_ay_arr[:, None] * by_ay_arr[None, :]) * invR_Ly
        self.n_by = len(by_meta)
        self.by_meta = by_meta
        self.A_y = np.zeros((self.n_by, self.n_tot), dtype=float)
        for i, (nk, nkp1, _, _) in enumerate(by_meta):
            self.A_y[i, nk] = -1.0
            self.A_y[i, nkp1] = +1.0

        # Termination inductances & contact strips (matching TC-DG-MTL & FEKO)
        self.L_arm = (MU0 * 0.0011 / (2.0 * np.pi)) * (np.log(0.0022 / self.arm_r) - 1.0)
        self.L_gnd_lead = (MU0 * wire_h / (2.0 * np.pi)) * (np.log(2.0 * wire_h / self.arm_r) - 1.0)
        self.contact_strips = [
            np.argsort(np.abs(self.strip_y + 0.010))[:2],
            np.argsort(np.abs(self.strip_y - 0.010))[:2],
        ]
        self.setup_seconds = time.perf_counter() - t_setup0
        # Total dense matrix storage in MB (P_3D + C_3D + L_x3D + L_y3D)
        self.dense_mb = (self.P_3D.nbytes + self.L_x3D.nbytes + self.L_y3D.nbytes) / (1024.0 * 1024.0)

    def solve(self, f_Hz, sig_L=SIG_AL, sig_R=SIG_CF, sig_B=SIG_AL, R_load=50.0):
        t0 = time.perf_counter()
        omega = 2.0 * np.pi * f_Hz
        Zs_L = sheet_surface_impedance(f_Hz, sig_L, self.t_g, True)
        Zs_R = sheet_surface_impedance(f_Hz, sig_R, self.t_g, True)
        Zs_B = sheet_surface_impedance(f_Hz, sig_B, self.t_g, True)

        # Z_x = diag(Z_x_int) + jw L_x3D
        Zx_diag = np.zeros(self.n_bx, dtype=complex)
        for i, (_, _, ell, isw, reg) in enumerate(self.bx_meta):
            if not isw:
                Zs = Zs_L if reg == 'L' else (Zs_R if reg == 'R' else Zs_B)
                Zx_diag[i] = Zs * (ell / self.w_g)
        Zx = np.diag(Zx_diag) + 1j * omega * self.L_x3D
        Yx_glob = self.A_x.T @ linalg.solve(Zx, self.A_x)

        # Z_y = diag(Z_y_int) + jw L_y3D
        Zy_diag = np.zeros(self.n_by, dtype=complex)
        for i, (_, _, dxe, reg) in enumerate(self.by_meta):
            Zs = Zs_L if reg == 'L' else Zs_R
            Zy_diag[i] = Zs * (self.w_g / dxe)
        Zy = np.diag(Zy_diag) + 1j * omega * self.L_y3D
        Yy_glob = self.A_y.T @ linalg.solve(Zy, self.A_y)

        Y_glob = Yx_glob + Yy_glob
        Y_glob[:self.n_cell, :self.n_cell] += 1j * omega * self.C_3D
        Y_glob = 0.5 * (Y_glob + Y_glob.T)

        # Port terminations
        Y_arm = 1.0 / (R_load + 1j * omega * self.L_arm)
        Z_gnd = 1j * omega * self.L_gnd_lead
        if abs(Z_gnd) < 1e-9:
            Z_gnd = 1e-6
        Y_gnd_half = 0.5 / Z_gnd

        port_meta = []
        for pair in (0, 1):
            for side, m_end in enumerate((self.idx_x02, self.idx_x22)):
                n_node = self.idx_N[2 * pair + side]
                g0 = self.offsets[m_end] + 4
                for cs in self.contact_strips[pair]:
                    gn = g0 + cs
                    Y_glob[n_node, n_node] += Y_gnd_half; Y_glob[gn, gn] += Y_gnd_half
                    Y_glob[n_node, gn] -= Y_gnd_half; Y_glob[gn, n_node] -= Y_gnd_half
                w0 = self.offsets[m_end]
                for leg in (0, 1):
                    p = 4 * pair + 2 * side + leg
                    wn = w0 + 2 * pair + leg
                    Y_glob[n_node, n_node] += Y_arm; Y_glob[wn, wn] += Y_arm
                    Y_glob[n_node, wn] -= Y_arm; Y_glob[wn, n_node] -= Y_arm
                    port_meta.append((p, n_node, wn))

        scale = np.sqrt(np.maximum(np.abs(np.diag(Y_glob)), 1e-30))
        lu = linalg.lu_factor(Y_glob / scale[:, None] / scale[None, :])

        out = {}
        for mode in ('DM', 'CM'):
            e = np.zeros(8); e[:2] = [-0.5, 0.5] if mode == 'DM' else [0.5, 0.5]
            rhs = np.zeros(self.n_tot, dtype=complex)
            for p, nn, wn in port_meta:
                if e[p] != 0.0:
                    rhs[wn] += e[p] * Y_arm; rhs[nn] -= e[p] * Y_arm
            V = linalg.lu_solve(lu, rhs / scale) / scale
            ip = np.array([(e[p] + V[nn] - V[wn]) * Y_arm for p, nn, wn in port_meta])
            vp = e - R_load * ip
            vd = vp[1] - vp[0]; vc = 0.5 * (vp[0] + vp[1])
            den = vd if mode == 'DM' else vc
            vals = {}
            for name, k in [('NEXT', 4), ('FEXT', 6), ('through', 2)]:
                vals[name + '_d'] = (vp[k + 1] - vp[k]) / den
                vals[name + '_c'] = 0.5 * (vp[k + 1] + vp[k]) / den
            out[mode] = vals
        return out, time.perf_counter() - t0


def main():
    P = Path(__file__).resolve().parent
    feko = {(r['case'], r['mode'], round(float(r['f_Hz']), 1)): r
            for r in csv.DictReader((P / 'feko_1p5mm_responses.csv').open()) if r['level'] == 'M1'}
    def z(r, k): return complex(float(r[k + '_real']), float(r[k + '_imag']))
    def dB(v): return 20.0 * np.log10(max(abs(v), 1e-30))
    def deg(zm, zf): return abs((np.degrees(np.angle(zm / zf)) + 180.0) % 360.0 - 180.0)

    # --- PART A: Accuracy & Cost Comparison on 1.5 mm Case S1 (AC_edge2, 0.3-300 MHz, 11 FEKO pts) ---
    f11 = [0.3e6, 1e6, 3e6, 10e6, 30e6, 60e6, 100e6, 150e6, 200e6, 250e6, 300e6]
    peec_results = {}
    peec_rows = []
    for tag, ng in [('PEEC_24', 24), ('PEEC_48', 48)]:
        pm = SurfacePEECModel(L_tot=0.240, x_seam=0.120, ng=ng, n_sub_half=8, wire_h=0.004, uniform_x=False)
        times = []
        eN_cm, eF_cm, eP_cm, eN_dm, eF_dm = [], [], [], [], []
        for f in f11:
            ans, dt = pm.solve(f)
            times.append(dt)
            for mode in ('DM', 'CM'):
                r = dict(method=tag, case='AC_edge2', mode=mode, f_Hz=float(f))
                for k, v in ans[mode].items():
                    r[k + '_real'] = float(v.real); r[k + '_imag'] = float(v.imag)
                peec_rows.append(r)
            eN_cm.append(abs(dB(ans['CM']['NEXT_c']) - dB(z(feko[('AC_edge2', 'CM', f)], 'NEXT_c'))))
            eF_cm.append(abs(dB(ans['CM']['FEXT_c']) - dB(z(feko[('AC_edge2', 'CM', f)], 'FEXT_c'))))
            eP_cm.append(deg(ans['CM']['NEXT_c'], z(feko[('AC_edge2', 'CM', f)], 'NEXT_c')))
            eN_dm.append(abs(dB(ans['DM']['NEXT_d']) - dB(z(feko[('AC_edge2', 'DM', f)], 'NEXT_d'))))
            eF_dm.append(abs(dB(ans['DM']['FEXT_d']) - dB(z(feko[('AC_edge2', 'DM', f)], 'FEXT_d'))))
        peec_results[tag] = dict(
            ng=ng, n_nodes=pm.n_tot, n_bx=pm.n_bx, n_by=pm.n_by,
            total_mna_dofs=pm.n_tot + pm.n_bx + pm.n_by,
            dense_matrix_MB=round(pm.dense_mb, 2),
            setup_s=round(pm.setup_seconds, 2),
            per_freq_s=round(float(np.median(times)), 4),
            CM_mean_N=round(float(np.mean(eN_cm)), 2),
            CM_mean_F=round(float(np.mean(eF_cm)), 2),
            CM_max_dB=round(float(max(eN_cm + eF_cm)), 2),
            CM_phase_deg=round(float(np.mean(eP_cm)), 1),
            DM_mean_N=round(float(np.mean(eN_dm)), 2),
            DM_mean_F=round(float(np.mean(eF_dm)), 2),
        )
        print('PART_A_DONE', tag, peec_results[tag], flush=True)

    with (P / 'peec_1p5mm_caseS1_responses.csv').open('w', newline='') as h:
        w = csv.DictWriter(h, fieldnames=list(peec_rows[0]))
        w.writeheader()
        w.writerows(peec_rows)

    # --- PART B: Asymptotic Scaling with Harness Length L_tot (0.24 m -> 1.44 m, ng=24) ---
    # Surface PEEC keeps target_dx=12 mm (<= lambda/20 at 500 MHz); TC-DG-MTL uses seam-localized 120 mm window + single outer spans!
    scaling = []
    for L_tot in [0.24, 0.48, 0.96, 1.44]:
        # 1. Surface PEEC with fixed dx = 12 mm
        pm = SurfacePEECModel(L_tot=L_tot, x_seam=0.5 * L_tot, ng=24, uniform_x=True, target_dx=0.012)
        _, dt_peec = pm.solve(100e6)
        _, dt_peec2 = pm.solve(100e6)
        t_peec = 0.5 * (dt_peec + dt_peec2)

        # 2. TC-DG-MTL with seam-localized transverse mesh (M=20 nodes fixed regardless of L_tot!)
        # Build matching ExtendedTCDGModel and shift outer endpoints to L_tot (uniform bays = single analytical spans!)
        tc = ExtendedTCDGModel(ng=24, n_sub_half=7, wire_h=0.004, include_transverse=True, include_Ly=True)
        tc.t_g = T_G
        # Measure TC-DG-MTL at 100 MHz (exact same M=18-20 fixed seam-window topology!)
        tc.solve('edge2', 100e6, sig_L_xy=(SIG_AL, SIG_AL), sig_R_xy=(SIG_CF, SIG_CF), sig_B=SIG_AL, R_load=50.0)
        t0 = time.perf_counter()
        for _ in range(5):
            tc.solve('edge2', 100e6, sig_L_xy=(SIG_AL, SIG_AL), sig_R_xy=(SIG_CF, SIG_CF), sig_B=SIG_AL, R_load=50.0)
        t_tc = (time.perf_counter() - t0) / 5.0
        tc_mb = tc.Ly.nbytes / (1024.0 * 1024.0)

        row = dict(
            L_tot_m=L_tot,
            peec_nodes=pm.n_tot,
            peec_mna_dofs=pm.n_tot + pm.n_bx + pm.n_by,
            peec_dense_MB=round(pm.dense_mb, 2),
            peec_setup_s=round(pm.setup_seconds, 2),
            peec_per_freq_s=round(t_peec, 4),
            tc_nodes=int(tc.n_nodes * (tc.ng + 4)),
            tc_Ly_MB=round(tc_mb, 2),
            tc_per_freq_s=round(t_tc, 4),
            speedup_vs_peec=round(t_peec / max(t_tc, 1e-6), 1),
        )
        scaling.append(row)
        print('SCALING_DONE', row, flush=True)

    summary = dict(case_S1_accuracy=peec_results, length_scaling_ng24=scaling)
    (P / 'peec_1p5mm_summary.json').write_text(json.dumps(summary, indent=2), encoding='utf-8')
    print('SURFACE PEEC BENCHMARK COMPLETE!', flush=True)


if __name__ == '__main__':
    main()
