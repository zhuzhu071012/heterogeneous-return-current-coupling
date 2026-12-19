"""Major Comments 1 & 7 Verification Suite:
  Part A (MC 1): Top-down operator reduction from Full 3D Surface PEEC -> TC-DG-MTL
    on Case S1 (1.5-mm 6061-T6 Al - CFRP edge seam, Ng=48, unified SK3 SIBC) across
    f = [1, 10, 30, 100, 200, 300] MHz:
      R0  : Full 3D Surface PEEC (L_x,3D + P_3D + L_y,3D)
      R1  : Localize P_3D -> span-local 2D C_x^lon (keep full L_x,3D & L_y,3D)
      R2  : Also localize L_x,3D -> span-local 2D L_x^lon (lumped Pi-MTL + full L_y,3D)
      R3  : Full TC-DG-MTL (analytical hyperbolic MTL spans + full L_y,3D)
      R4a : Counter-test: Full 3D PEEC with cross-seam L_y coupling zeroed
      R4b : Counter-test: Full 3D PEEC with per-station localized L_y (zero inter-station L_y)
      R4c : Counter-test: Full 3D PEEC with diagonal-only L_y

  Part B (MC 7): Harmonic truncation convergence for HV Power-to-CAN switching transient
    (f0 = 2.5 MHz, tr = 15 ns, V_CM = 400 V step) for N_harm in {10, 15, 20, 25, 35, 45, 60}
    (f_max = 47.5 .. 297.5 MHz) on Healthy 4-bolt and Faulted Open-bolt states.
"""
from pathlib import Path
import csv, json, sys, time
import numpy as np
from scipy import linalg

CAMP = Path(__file__).resolve().parent
ROOT = CAMP.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(CAMP))

from tc_dg_mtl import (
    MU0, EPS0, SQRTPI,
    _interval_gaussian, _self_tail_2d,
    build_section_lc,
    sheet_surface_impedance,
    terminal_admittance_mtl,
)
from numpy.polynomial.legendre import leggauss
from run_tc_power_app import PowerSignalTCDG
from analyze_and_plot_power_app import synthesize_pwm_waveform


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
    if quad is None:
        quad = _build_gauss_quad()
    nodes, weights, smin, smax = quad
    n = len(xc)
    dx = np.abs(xc[:, None] - xc[None, :])
    dy = np.abs(yc[:, None] - yc[None, :])
    dz = np.abs(zc[:, None] - zc[None, :])
    both_wire = is_wire[:, None] & is_wire[None, :]
    same_wire = both_wire & (dy < 1e-12)
    dz_eff = np.where(same_wire, r_w, dz)
    d2_z = dz_eff * dz_eff
    ax_i = np.broadcast_to(ax[:, None], (n, n))
    ax_j = np.broadcast_to(ax[None, :], (n, n))
    ay_i = np.broadcast_to(ay[:, None], (n, n))
    ay_j = np.broadcast_to(ay[None, :], (n, n))
    ux, ix = np.unique(np.column_stack((dx.ravel(), np.minimum(ax_i.ravel(), ax_j.ravel()),
                                        np.maximum(ax_i.ravel(), ax_j.ravel()))), axis=0, return_inverse=True)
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
    return 0.5 * (invR + invR.T)

T_G = 0.0015
SIG_AL = 2.4e7
SIG_CF = 16500.0


def dB(z):
    return float(20.0 * np.log10(max(abs(z), 1e-30)))


def deg(z):
    return float(np.degrees(np.angle(z)))


def wrap_deg(d):
    return float((d + 180.0) % 360.0 - 180.0)


class TopDownReductionBench:
    """Unified Ng=48 Case S1 (edge2) or Case S2 (center1) geometry supporting
    R0, R1_gap, R1, R2, R3, R4a, R4b, R4c under the EXACT same unified SK3 thin-sheet SIBC
    (two_sided=False), same 5-mm bridges, same axial stations, same non-overlapping patch centroids,
    same leggauss(10) quadrature, and same port gap-voltage plane (v_p = e_p - R_L * i_p)
    as UnifiedSingleSeamModel.
    """

    def __init__(self, ng=48, n_sub_half=8, seam_type='edge2'):
        self.seam_type = seam_type
        self.L_tot = 0.240
        self.W = 0.120
        self.t_g = T_G
        self.ng = ng
        self.w_g = self.W / ng
        self.strip_y = -0.5 * self.W + (np.arange(ng) + 0.5) * self.w_g
        self.wire_y = np.array([-0.0111, -0.0089, 0.0089, 0.0111])
        self.wire_h = 0.004
        self.wire_r = 0.00055
        self.arm_r = 0.000055
        self.x_wL, self.x_wR = 0.020, 0.220
        self.x_sL, self.x_sR = 0.119, 0.121

        t_c = 0.5 * (1.0 - np.cos(np.pi * np.linspace(0.0, 1.0, n_sub_half + 1)))
        xL = self.x_wL + (self.x_sL - self.x_wL) * t_c
        xR = self.x_sR + (self.x_wR - self.x_sR) * t_c
        self.x_nodes = np.r_[0.0, xL, xR, self.L_tot]
        self.n_nodes = len(self.x_nodes)
        self.idx_x02 = 1
        self.idx_seam_L = int(np.argmin(np.abs(self.x_nodes - self.x_sL)))
        self.idx_seam_R = self.idx_seam_L + 1
        self.idx_x22 = self.n_nodes - 2

        self.dx_eff = np.zeros(self.n_nodes)
        self.x_cell_center = np.zeros(self.n_nodes)
        for m in range(self.n_nodes):
            xl = self.x_nodes[m] if m in (0, self.idx_seam_R) else 0.5 * (self.x_nodes[m - 1] + self.x_nodes[m])
            xr = self.x_nodes[m] if m in (self.n_nodes - 1, self.idx_seam_L) else 0.5 * (self.x_nodes[m] + self.x_nodes[m + 1])
            self.dx_eff[m] = xr - xl
            self.x_cell_center[m] = 0.5 * (xl + xr)

        self.node_has_wires = [self.idx_x02 <= m <= self.idx_x22 for m in range(self.n_nodes)]
        self.dx_w_eff = {}
        self.x_w_center = {}
        for m in range(self.idx_x02, self.idx_x22 + 1):
            xl = self.x_nodes[m] if m == self.idx_x02 else 0.5 * (self.x_nodes[m - 1] + self.x_nodes[m])
            xr = self.x_nodes[m] if m == self.idx_x22 else 0.5 * (self.x_nodes[m] + self.x_nodes[m + 1])
            self.dx_w_eff[m] = xr - xl
            self.x_w_center[m] = 0.5 * (xl + xr)

        if seam_type == 'edge2':
            self.bidx = np.where((np.abs(self.strip_y + 0.040) <= 0.0025 + 1e-9) |
                                 (np.abs(self.strip_y - 0.040) <= 0.0025 + 1e-9))[0]
        elif seam_type == 'center1':
            self.bidx = np.where(np.abs(self.strip_y) <= 0.0025 + 1e-9)[0]
        else:
            raise ValueError(seam_type)

        node_sizes = [(4 + ng) if hw else ng for hw in self.node_has_wires]
        self.offsets = np.r_[0, np.cumsum(node_sizes)]
        self.n_cell = int(self.offsets[-1])
        self.idx_N = [self.n_cell + k for k in range(4)]
        self.n_tot = self.n_cell + 4

        quad = _build_gauss_quad(n_per_dec=10)

        # --- Full 3D P_3D and C_3D (plus R1_gap: zeroing ONLY cross-seam plate-plate C_3D couplings with diagonal compensation) ---
        px, py, pz, pax, pay, pisw, p_plate_side = [], [], [], [], [], [], []
        for m in range(self.n_nodes):
            side_m = 0 if m <= self.idx_seam_L else 1
            if self.node_has_wires[m]:
                for w in range(4):
                    px.append(self.x_w_center[m]); py.append(self.wire_y[w]); pz.append(self.wire_h)
                    pax.append(self.dx_w_eff[m]); pay.append(1e-7); pisw.append(True); p_plate_side.append(-1)
            for k in range(ng):
                px.append(self.x_cell_center[m]); py.append(self.strip_y[k]); pz.append(0.0)
                pax.append(self.dx_eff[m]); pay.append(self.w_g); pisw.append(False); p_plate_side.append(side_m)
        invR_P = coulomb_avg_3d(np.array(px), np.array(py), np.array(pz),
                                np.array(pax), np.array(pay), np.array(pisw), self.wire_r, quad)
        P_3D = invR_P / (4.0 * np.pi * EPS0)
        self.C_3D = linalg.inv(P_3D)
        self.C_3D = 0.5 * (self.C_3D + self.C_3D.T)
        # R1_gap: zero ONLY cross-seam plate-to-plate capacitive entries in C_3D (all opposite-bank pairs, including remote cells)
        p_side = np.array(p_plate_side)
        is_cross_plate = (p_side[:, None] >= 0) & (p_side[None, :] >= 0) & (p_side[:, None] != p_side[None, :])
        # In Maxwell capacitance matrix C_3D, off-diagonal C_ij = -c_ij; deleting mutual capacitors between
        # left and right plate halves zeros C_ij for cross-seam pairs and adds C_ij back to diagonal C_ii
        # to preserve capacitance-to-infinity / total self charge conservation!
        self.cross_plate_mask = is_cross_plate
        C_gap_cut = self.C_3D.copy()
        removed = np.where(is_cross_plate, C_gap_cut, 0.0)
        C_gap_cut[is_cross_plate] = 0.0
        C_gap_cut[np.arange(self.n_cell), np.arange(self.n_cell)] += np.sum(removed, axis=1)
        self.C_3D_nocross = 0.5 * (C_gap_cut + C_gap_cut.T)

        # --- Full 3D L_x,3D ---
        bx_x, bx_y, bx_z, bx_ax, bx_ay, bx_isw = [], [], [], [], [], []
        bx_meta = []
        for m in range(self.n_nodes - 1):
            ell = self.x_nodes[m + 1] - self.x_nodes[m]
            xm = 0.5 * (self.x_nodes[m] + self.x_nodes[m + 1])
            if self.node_has_wires[m] and self.node_has_wires[m + 1]:
                wL, wR = self.offsets[m], self.offsets[m + 1]
                for w in range(4):
                    bx_x.append(xm); bx_y.append(self.wire_y[w]); bx_z.append(self.wire_h)
                    bx_ax.append(ell); bx_ay.append(1e-7); bx_isw.append(True)
                    bx_meta.append((wL + w, wR + w, ell, True, 'W', m))
            gL = self.offsets[m] + (4 if self.node_has_wires[m] else 0)
            gR = self.offsets[m + 1] + (4 if self.node_has_wires[m + 1] else 0)
            if m == self.idx_seam_L:
                strips_m = self.bidx; reg = 'B'
            else:
                strips_m = range(ng); reg = 'L' if m < self.idx_seam_L else 'R'
            for k in strips_m:
                bx_x.append(xm); bx_y.append(self.strip_y[k]); bx_z.append(0.0)
                bx_ax.append(ell); bx_ay.append(self.w_g); bx_isw.append(False)
                bx_meta.append((gL + k, gR + k, ell, False, reg, m))

        bx_ax_arr = np.array(bx_ax)
        invR_Lx = coulomb_avg_3d(np.array(bx_x), np.array(bx_y), np.array(bx_z),
                                 bx_ax_arr, np.array(bx_ay), np.array(bx_isw), self.wire_r, quad)
        self.L_x3D = (MU0 / (4.0 * np.pi)) * (bx_ax_arr[:, None] * bx_ax_arr[None, :]) * invR_Lx
        self.bx_meta = bx_meta
        self.n_bx = len(bx_meta)
        self.A_x = np.zeros((self.n_bx, self.n_tot), dtype=float)
        for i, (nL, nR, _, _, _, _) in enumerate(bx_meta):
            self.A_x[i, nL] = -1.0; self.A_x[i, nR] = +1.0

        # --- Full 2D L_y,3D ---
        by_x, by_y, by_z, by_ax, by_ay, by_isw = [], [], [], [], [], []
        by_meta = []
        for m in range(self.n_nodes):
            g0 = self.offsets[m] + (4 if self.node_has_wires[m] else 0)
            reg = 'L' if m <= self.idx_seam_L else 'R'
            for k in range(ng - 1):
                by_x.append(self.x_cell_center[m])
                by_y.append(0.5 * (self.strip_y[k] + self.strip_y[k + 1]))
                by_z.append(0.0)
                by_ax.append(self.dx_eff[m]); by_ay.append(self.w_g); by_isw.append(False)
                by_meta.append((g0 + k, g0 + k + 1, self.dx_eff[m], reg, m))
        by_ay_arr = np.array(by_ay)
        invR_Ly = coulomb_avg_3d(np.array(by_x), np.array(by_y), np.array(by_z),
                                 np.array(by_ax), by_ay_arr, np.array(by_isw), self.wire_r, quad)
        self.L_y3D = (MU0 / (4.0 * np.pi)) * (by_ay_arr[:, None] * by_ay_arr[None, :]) * invR_Ly
        self.by_meta = by_meta
        self.n_by = len(by_meta)
        self.A_y = np.zeros((self.n_by, self.n_tot), dtype=float)
        for i, (nk, nkp1, _, _, _) in enumerate(by_meta):
            self.A_y[i, nk] = -1.0; self.A_y[i, nkp1] = +1.0

        # Precompute masks for R4a (no cross-seam L_y) and R4b (per-station only L_y)
        by_side = np.array([0 if reg == 'L' else 1 for (_, _, _, reg, _) in by_meta])
        by_stat = np.array([m for (_, _, _, _, m) in by_meta])
        self.L_y_nocross = self.L_y3D * (by_side[:, None] == by_side[None, :])
        self.L_y_perstat = self.L_y3D * (by_stat[:, None] == by_stat[None, :])
        self.L_y_diag = np.diag(np.diag(self.L_y3D))

        # --- Local 2D cross-sectional MTL matrices ---
        self.L_all, self.C_all = build_section_lc(self.wire_y, self.wire_h, self.wire_r, self.strip_y, self.w_g, True)
        self.L_gnd, self.C_gnd = build_section_lc(self.wire_y, self.wire_h, self.wire_r, self.strip_y, self.w_g, False)
        self.L_brg, self.C_brg = build_section_lc(self.wire_y, self.wire_h, self.wire_r, self.strip_y[self.bidx], self.w_g, True)

        # Build span-local lumped capacitance C_loc (Pi-lumped from C_x^lon on every span)
        self.C_loc = np.zeros((self.n_cell, self.n_cell), dtype=float)
        for m in range(self.n_nodes - 1):
            ell = self.x_nodes[m + 1] - self.x_nodes[m]
            idxL, idxR, C_pul = self._span_dof_and_mat(m, want='C')
            half_C = 0.5 * ell * C_pul
            self.C_loc[np.ix_(idxL, idxL)] += half_C
            self.C_loc[np.ix_(idxR, idxR)] += half_C
        self.C_loc = 0.5 * (self.C_loc + self.C_loc.T)

        # Terminations
        self.L_arm = (MU0 * 0.0011 / (2.0 * np.pi)) * (np.log(0.0022 / self.arm_r) - 1.0)
        self.L_gnd_lead = (MU0 * self.wire_h / (2.0 * np.pi)) * (np.log(2.0 * self.wire_h / self.arm_r) - 1.0)
        self.contact_strips = [
            np.argsort(np.abs(self.strip_y + 0.010))[:2],
            np.argsort(np.abs(self.strip_y - 0.010))[:2],
        ]

    def _span_dof_and_mat(self, m, want='L'):
        hw = self.node_has_wires[m] and self.node_has_wires[m + 1]
        gL = self.offsets[m] + (4 if self.node_has_wires[m] else 0)
        gR = self.offsets[m + 1] + (4 if self.node_has_wires[m + 1] else 0)
        if m == self.idx_seam_L:
            idxL = np.r_[self.offsets[m] + np.arange(4), gL + self.bidx]
            idxR = np.r_[self.offsets[m + 1] + np.arange(4), gR + self.bidx]
            M = self.L_brg if want == 'L' else self.C_brg
        elif hw:
            idxL = self.offsets[m] + np.arange(4 + self.ng)
            idxR = self.offsets[m + 1] + np.arange(4 + self.ng)
            M = self.L_all if want == 'L' else self.C_all
        else:
            idxL = gL + np.arange(self.ng)
            idxR = gR + np.arange(self.ng)
            M = self.L_gnd if want == 'L' else self.C_gnd
        return idxL, idxR, M

    def solve_variant(self, f_Hz, variant='R0'):
        omega = 2.0 * np.pi * f_Hz
        # Unified SK3 thin-sheet SIBC (two_sided=False)!
        Zs_L = sheet_surface_impedance(f_Hz, SIG_AL, self.t_g, False)
        Zs_R = sheet_surface_impedance(f_Hz, SIG_CF, self.t_g, False)
        Zs_B = sheet_surface_impedance(f_Hz, SIG_AL, self.t_g, False)

        # 1. Longitudinal + capacitance part
        Y_glob = np.zeros((self.n_tot, self.n_tot), dtype=complex)
        if variant in ('R0', 'R1_gap', 'R1', 'R4a', 'R4b', 'R4c'):
            Zx_diag = np.zeros(self.n_bx, dtype=complex)
            for i, (_, _, ell, isw, reg, _) in enumerate(self.bx_meta):
                if not isw:
                    Zs = Zs_L if reg == 'L' else (Zs_R if reg == 'R' else Zs_B)
                    Zx_diag[i] = Zs * (ell / self.w_g)
            Zx = np.diag(Zx_diag) + 1j * omega * self.L_x3D
            Y_glob += self.A_x.T @ linalg.solve(Zx, self.A_x)
            if variant == 'R1':
                C_use = self.C_loc
            elif variant == 'R1_gap':
                C_use = self.C_3D_nocross
            else:
                C_use = self.C_3D
            Y_glob[:self.n_cell, :self.n_cell] += 1j * omega * C_use
        elif variant == 'R2':
            # Span-local lumped L_x^lon + span-local lumped C_x^lon (Pi-section per span)
            for m in range(self.n_nodes - 1):
                ell = self.x_nodes[m + 1] - self.x_nodes[m]
                idxL, idxR, L_pul = self._span_dof_and_mat(m, want='L')
                hw = self.node_has_wires[m] and self.node_has_wires[m + 1]
                nw = 4 if hw else 0
                Zs = Zs_B if m == self.idx_seam_L else (Zs_L if m < self.idx_seam_L else Zs_R)
                Z_sheet = np.zeros(len(idxL), dtype=complex)
                Z_sheet[nw:] = Zs / self.w_g
                Z_span = ell * (np.diag(Z_sheet) + 1j * omega * L_pul)
                Y_ser = linalg.inv(Z_span)
                Y_glob[np.ix_(idxL, idxL)] += Y_ser
                Y_glob[np.ix_(idxR, idxR)] += Y_ser
                Y_glob[np.ix_(idxL, idxR)] -= Y_ser
                Y_glob[np.ix_(idxR, idxL)] -= Y_ser
            Y_glob[:self.n_cell, :self.n_cell] += 1j * omega * self.C_loc
        elif variant == 'R3':
            # Full TC-DG-MTL: exact analytical hyperbolic MTL spans
            for m in range(self.n_nodes - 1):
                ell = self.x_nodes[m + 1] - self.x_nodes[m]
                idxL, idxR, L_pul = self._span_dof_and_mat(m, want='L')
                _, _, C_pul = self._span_dof_and_mat(m, want='C')
                hw = self.node_has_wires[m] and self.node_has_wires[m + 1]
                nw = 4 if hw else 0
                Zs = Zs_B if m == self.idx_seam_L else (Zs_L if m < self.idx_seam_L else Zs_R)
                Z_sheet = np.zeros(len(idxL), dtype=complex)
                Z_sheet[nw:] = Zs / self.w_g
                Z_pul = np.diag(Z_sheet) + 1j * omega * L_pul
                Y_pul = 1j * omega * C_pul
                Y_span = terminal_admittance_mtl(Z_pul, Y_pul, ell)
                n_s = len(idxL)
                A_m, B_m = Y_span[:n_s, :n_s], Y_span[:n_s, n_s:]
                Y_glob[np.ix_(idxL, idxL)] += A_m
                Y_glob[np.ix_(idxR, idxR)] += A_m
                Y_glob[np.ix_(idxL, idxR)] += B_m
                Y_glob[np.ix_(idxR, idxL)] += B_m
        else:
            raise ValueError(variant)

        # 2. Transverse network part
        Zy_diag = np.zeros(self.n_by, dtype=complex)
        for i, (_, _, dxe, reg, _) in enumerate(self.by_meta):
            Zs = Zs_L if reg == 'L' else Zs_R
            Zy_diag[i] = Zs * (self.w_g / dxe)
        if variant == 'R4a':
            Ly_use = self.L_y_nocross
        elif variant == 'R4b':
            Ly_use = self.L_y_perstat
        elif variant == 'R4c':
            Ly_use = self.L_y_diag
        else:
            Ly_use = self.L_y3D
        Zy = np.diag(Zy_diag) + 1j * omega * Ly_use
        Y_glob += self.A_y.T @ linalg.solve(Zy, self.A_y)
        Y_glob = 0.5 * (Y_glob + Y_glob.T)

        # 3. Port terminations (50 Ohm all ports)
        R_load = 50.0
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

        e = np.zeros(8); e[:2] = [0.5, 0.5]
        rhs = np.zeros(self.n_tot, dtype=complex)
        for p, nn, wn in port_meta:
            if e[p] != 0.0:
                rhs[wn] += e[p] * Y_arm; rhs[nn] -= e[p] * Y_arm
        V = linalg.lu_solve(lu, rhs / scale) / scale
        # UNIFIED port gap voltage definition matching UnifiedSingleSeamModel identically:
        # i_p = (e_p + V_N - V_w) * Y_arm,  v_p = e_p - R_load * i_p
        ip = np.array([(e[p] + V[nn] - V[wn]) * Y_arm for p, nn, wn in port_meta])
        vp = e - R_load * ip
        v_drv = 0.5 * (vp[0] + vp[1])
        v_ne = 0.5 * (vp[4] + vp[5])
        v_fe = 0.5 * (vp[6] + vp[7])
        return v_ne / v_drv, v_fe / v_drv


def run_part_a_topdown():
    import recompute_all_unified_sk3 as rec
    freqs = [1e6, 10e6, 30e6, 100e6, 200e6, 300e6]
    variants = ['R0', 'R1_gap', 'R1', 'R2', 'R3', 'R4a', 'R4b', 'R4c']

    # Build primary TC-DG-MTL solver for strict R3 == primary cross-check
    m_primary = rec.UnifiedSingleSeamModel(ng=48, n_sub_half=8, wire_h=0.004, mode_trans='full')

    all_summaries = {}
    for seam_type, case_name in [('edge2', 'AC_edge2'), ('center1', 'AC_center1')]:
        print(f'\n=== PART A: PEEC -> TC-DG-MTL TOP-DOWN OPERATOR REDUCTION (Ng=48, {case_name}) ===')
        t0 = time.perf_counter()
        bench = TopDownReductionBench(ng=48, n_sub_half=8, seam_type=seam_type)
        print(f'Setup complete in {time.perf_counter() - t0:.2f} s')

        feko = {}
        for r in csv.DictReader((CAMP / 'feko_1p5mm_responses_dense.csv').open()):
            if r['case'] == case_name and r['level'] == 'M1' and r['mode'] == 'CM':
                feko[round(float(r['f_Hz']), 1)] = (
                    complex(float(r['NEXT_c_real']), float(r['NEXT_c_imag'])),
                    complex(float(r['FEXT_c_real']), float(r['FEXT_c_imag'])),
                )

        raw = {v: {} for v in variants}
        r3_vs_primary_max_dB = 0.0
        r3_vs_primary_max_deg = 0.0
        for f in freqs:
            for v in variants:
                raw[v][f] = bench.solve_variant(f, variant=v)
            # Exact R3 vs primary solver identity check!
            prim = m_primary.solve(seam_type, f)['CM']['vals']
            r3n, r3f = raw['R3'][f]
            dn_chk = abs(dB(r3n) - dB(prim['NEXT_c']))
            df_chk = abs(dB(r3f) - dB(prim['FEXT_c']))
            dp_chk = abs(wrap_deg(deg(r3n) - deg(prim['NEXT_c'])))
            r3_vs_primary_max_dB = max(r3_vs_primary_max_dB, dn_chk, df_chk)
            r3_vs_primary_max_deg = max(r3_vs_primary_max_deg, dp_chk)
            print(f'  f = {f/1e6:5.1f} MHz | FEKO={dB(feko[f][0]):6.2f} | ' +
                  ' '.join(f'{v}={dB(raw[v][f][0]):6.2f}' for v in variants))

        print(f'  [IDENTITY CHECK] max |R3 - Primary TC-DG-MTL| = {r3_vs_primary_max_dB:.3e} dB, {r3_vs_primary_max_deg:.3e} deg')
        assert r3_vs_primary_max_dB < 1e-8, f'R3 != Primary TC-DG-MTL: {r3_vs_primary_max_dB}'

        summary = {
            'case': case_name,
            'freqs_MHz': [f / 1e6 for f in freqs],
            'r3_vs_primary_max_dB': float(r3_vs_primary_max_dB),
            'r3_vs_primary_max_deg': float(r3_vs_primary_max_deg),
            'variants': {},
        }
        for v in variants:
            d_peec_n, d_peec_f, p_peec_n = [], [], []
            d_feko_n, d_feko_f, p_feko_n = [], [], []
            per_f = {}
            for f in freqs:
                zn, zf = raw[v][f]
                r0n, r0f = raw['R0'][f]
                fkn, fkf = feko[f]
                dn_p = abs(dB(zn) - dB(r0n)); df_p = abs(dB(zf) - dB(r0f)); pn_p = abs(wrap_deg(deg(zn) - deg(r0n)))
                dn_f = abs(dB(zn) - dB(fkn)); df_f = abs(dB(zf) - dB(fkf)); pn_f = abs(wrap_deg(deg(zn) - deg(fkn)))
                d_peec_n.append(dn_p); d_peec_f.append(df_p); p_peec_n.append(pn_p)
                d_feko_n.append(dn_f); d_feko_f.append(df_f); p_feko_n.append(pn_f)
                per_f[f'{f/1e6:.0f}MHz'] = dict(
                    NEXT_dB=round(dB(zn), 3),
                    diff_vs_R0_dB=round(dn_p, 3), diff_vs_R0_deg=round(pn_p, 2),
                    diff_vs_FEKO_dB=round(dn_f, 3), diff_vs_FEKO_deg=round(pn_f, 2),
                )
            summary['variants'][v] = dict(
                mean_vs_R0_NEXT_dB=round(float(np.mean(d_peec_n)), 3),
                mean_vs_R0_FEXT_dB=round(float(np.mean(d_peec_f)), 3),
                max_vs_R0_dB=round(float(max(max(d_peec_n), max(d_peec_f))), 3),
                mean_vs_R0_deg=round(float(np.mean(p_peec_n)), 2),
                mean_vs_FEKO_NEXT_dB=round(float(np.mean(d_feko_n)), 3),
                mean_vs_FEKO_FEXT_dB=round(float(np.mean(d_feko_f)), 3),
                max_vs_FEKO_dB=round(float(max(max(d_feko_n), max(d_feko_f))), 3),
                mean_vs_FEKO_deg=round(float(np.mean(p_feko_n)), 2),
                per_freq=per_f,
            )
        # Also compute direct R1 -> R2 step difference (not just R2 vs R0)
        d_r12_n = [abs(dB(raw['R2'][f][0]) - dB(raw['R1'][f][0])) for f in freqs]
        d_r23_n = [abs(dB(raw['R3'][f][0]) - dB(raw['R2'][f][0])) for f in freqs]
        summary['direct_step_R1_to_R2_mean_dB'] = round(float(np.mean(d_r12_n)), 3)
        summary['direct_step_R2_to_R3_max_dB'] = round(float(max(d_r23_n)), 3)
        print(f'\nSUMMARY TABLE ({case_name}, 6 freqs: 1..300 MHz):')
        for v in variants:
            s = summary['variants'][v]
            print(f"  {v:6s} | vs R0(PEEC): NEXT={s['mean_vs_R0_NEXT_dB']:.3f} dB, FEXT={s['mean_vs_R0_FEXT_dB']:.3f} dB, max={s['max_vs_R0_dB']:.3f} dB, phi={s['mean_vs_R0_deg']:.2f} deg"
                  f" | vs FEKO M1: NEXT={s['mean_vs_FEKO_NEXT_dB']:.3f} dB, max={s['max_vs_FEKO_dB']:.3f} dB, phi={s['mean_vs_FEKO_deg']:.2f} deg")
        all_summaries[case_name] = summary
    return all_summaries


def run_part_b_harmonics():
    print('\n=== PART B: HV POWER-TO-CAN HARMONIC TRUNCATION CONVERGENCE ===')
    tc = PowerSignalTCDG(ng=48, n_sub_half=8, include_transverse=True)
    n_list = [10, 15, 20, 25, 35, 45, 60]  # 60 odd harmonics -> f_max = 297.5 MHz (< 300 MHz validated band!)
    f_all = np.array([(2 * k + 1) * 2.5e6 for k in range(max(n_list))], dtype=float)
    t_s = np.linspace(0.0, 120.0, 1201) * 1e-9

    res = {}
    for case in ('PWR_healthy4', 'PWR_fault_open'):
        H_all = np.array([tc.solve_cm(case, float(f))['H_next_oc'] for f in f_all])
        _, v_ref = synthesize_pwm_waveform(t_s, f_all, H_all)
        pk_ref = float(np.max(np.abs(v_ref)))
        rows = {}
        for nh in n_list:
            _, v_n = synthesize_pwm_waveform(t_s, f_all[:nh], H_all[:nh])
            pk = float(np.max(np.abs(v_n)))
            diff_pct = 100.0 * (pk - pk_ref) / pk_ref
            rel_l2 = 100.0 * float(np.linalg.norm(v_n - v_ref) / np.linalg.norm(v_ref))
            rows[str(nh)] = dict(
                f_max_MHz=round(float(f_all[nh - 1] / 1e6), 1),
                peak_V=round(pk, 4),
                peak_diff_vs_60_pct=round(diff_pct, 2),
                rel_L2_vs_60_pct=round(rel_l2, 2),
            )
            print(f'  {case:14s} N={nh:2d} (f_max={f_all[nh-1]/1e6:5.1f} MHz): peak={pk:.4f} V (vs N=60: {diff_pct:+.2f}%, L2={rel_l2:.2f}%)')
        res[case] = rows
    return res


if __name__ == '__main__':
    out = {
        'part_a_topdown_reduction': run_part_a_topdown(),
        'part_b_harmonic_convergence': run_part_b_harmonics(),
    }
    (CAMP / 'mc1_mc7_audit.json').write_text(json.dumps(out, indent=2), encoding='utf-8')
    print('\nSaved mc1_mc7_audit.json successfully!')
