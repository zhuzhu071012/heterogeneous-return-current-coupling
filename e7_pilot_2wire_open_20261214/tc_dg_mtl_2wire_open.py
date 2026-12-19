# -*- coding: utf-8 -*-
"""Task 3: Standalone 2-wire TC-DG-MTL model with exact open-port boundary elimination.

Preserves the exact core TC-DG-MTL physics from dg_seam_pilot_20261126/tc_dg_mtl.py:
  - Longitudinal (x): exact flat-strip + round-wire GMD L_x, C_x & 1D thin-sheet Z_s
  - Transverse (y): exact transverse sheet internal impedance Z_s + analytical 2D partial inductance L_y
  - Seam (x in [0.119, 0.121]): discrete fastener bridge strips (continuous vs edge2 at y=+/-40mm)

Updated strictly for the physical 2-wire pilot experiment:
  - 2 single wires at y = -10 mm (Wire 1, SMA1-SMA2) and y = +10 mm (Wire 2, SMA3-SMA4)
  - Nominal wire radius r_w = 0.5 mm (1.0 mm dia), plate thickness t_g = 1.5 mm
  - 5052 Al nominal sigma = 2.0e7 S/m; baseline CFRP sigma = 16500 S/m (zero fitting!)
  - Exact 4x4 port impedance matrix Z_4x4 -> exact 2x2 submatrix / Schur elimination for
    Thru1 (1,2), Thru2 (3,4), NEXT (1,3), FEXT (1,4) under Open-circuit (or arbitrary Z_term)
    boundary conditions on the two unmeasured ports, plus standard 4-port 50-ohm reference.
"""
from pathlib import Path
import sys, time
import numpy as np
from scipy import linalg

ROOT = Path(r"e:\Document_E\我的论文\Heterogeneous Material Interface Return-Current Coupling")
sys.path.insert(0, str(ROOT / "dg_seam_pilot_20261126"))

from tc_dg_mtl import (
    MU0, EPS0,
    partial_inductance_y_patches,
    build_section_lc,
    sheet_surface_impedance,
    terminal_admittance_mtl,
)


class TwoWireSeamTCDGModel:
    """2-wire TC-DG-MTL model with exact 4-port Z-matrix extraction & arbitrary port termination."""

    def __init__(
        self,
        ng=48,
        n_sub_half=8,
        wire_h=0.0045,
        wire_r=0.0005,
        wire_spacing=0.020,
        t_g=0.0015,
        seam_gap=0.002,
        include_transverse=True,
        include_Ly=True,
        include_pin_L=True,
        two_sided_sheet=False,
    ):
        self.W = 0.120
        self.L_plate = 0.240
        self.t_g = t_g
        self.ng = ng
        self.w_g = self.W / ng
        self.strip_y = -0.5 * self.W + (np.arange(ng) + 0.5) * self.w_g
        self.wire_y = np.array([-0.5 * wire_spacing, +0.5 * wire_spacing], dtype=float)
        self.nw = 2
        self.wire_h = wire_h
        self.wire_r = wire_r
        self.pin_r = 0.000635  # standard SMA center pin radius (1.27 mm dia)
        self.include_transverse = include_transverse
        self.include_Ly = include_Ly
        self.include_pin_L = include_pin_L
        self.two_sided_sheet = two_sided_sheet

        x_seam_L = 0.120 - 0.5 * seam_gap
        x_seam_R = 0.120 + 0.5 * seam_gap
        self.x_seam_L = x_seam_L
        self.x_seam_R = x_seam_R

        u = np.linspace(0.0, 1.0, n_sub_half + 1)
        s_grid = 0.5 * (1.0 - np.cos(np.pi * u))
        x_left_active = 0.020 + (x_seam_L - 0.020) * s_grid
        x_right_active = x_seam_R + (0.220 - x_seam_R) * s_grid
        self.x_nodes = np.r_[0.0, x_left_active, x_right_active, self.L_plate]
        self.idx_x02 = 1
        self.idx_seam_L = 1 + n_sub_half
        self.idx_seam_R = 2 + n_sub_half
        self.idx_x22 = 2 + 2 * n_sub_half
        self.n_nodes = len(self.x_nodes)

        self.L_all, self.C_all = build_section_lc(self.wire_y, self.wire_h, self.wire_r, self.strip_y, self.w_g, True)
        self.L_gnd, self.C_gnd = build_section_lc(self.wire_y, self.wire_h, self.wire_r, self.strip_y, self.w_g, False)

        # Effective longitudinal cell width dx_eff at each x-node (not crossing open seam)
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
                    xc = x_seam_L - 0.5 * dxm
                elif m == self.idx_seam_R:
                    xc = x_seam_R + 0.5 * dxm
                elif m == self.n_nodes - 1:
                    xc = self.L_plate - 0.5 * dxm
                else:
                    xc = xm
                for k in range(self.ng - 1):
                    yc = 0.5 * (self.strip_y[k] + self.strip_y[k + 1])
                    centers.append((xc, yc))
                    widths.append((dxm, self.w_g))
            self.Ly = partial_inductance_y_patches(np.array(centers), np.array(widths))

        # Vertical SMA center-pin partial self-inductance (height wire_h)
        self.L_pin = (MU0 * self.wire_h / (2.0 * np.pi)) * max(np.log(2.0 * self.wire_h / self.pin_r) - 1.0, 0.1)

        # Plate strips directly underneath each SMA flange (y = +/- wire_spacing/2)
        self.contact_strips = {
            0: np.argsort(np.abs(self.strip_y - self.wire_y[0]))[:2],
            1: np.argsort(np.abs(self.strip_y - self.wire_y[1]))[:2],
        }
        self._bridge_lc_cache = {}

    def bridge_indices(self, seam_type):
        if seam_type == "continuous":
            return np.arange(self.ng)
        elif seam_type == "edge2":
            # 5.0 mm straps centered at y = -40 mm and +40 mm
            return np.flatnonzero(
                ((self.strip_y > -0.0425) & (self.strip_y < -0.0375))
                | ((self.strip_y > 0.0375) & (self.strip_y < 0.0425))
            )
        elif seam_type == "center1":
            return np.flatnonzero((self.strip_y > -0.0025) & (self.strip_y < 0.0025))
        else:
            raise ValueError(seam_type)

    def _get_bridge_lc(self, seam_type):
        if seam_type not in self._bridge_lc_cache:
            bidx = self.bridge_indices(seam_type)
            L_b, C_b = build_section_lc(self.wire_y, self.wire_h, self.wire_r, self.strip_y[bidx], self.w_g, True)
            self._bridge_lc_cache[seam_type] = (bidx, L_b, C_b)
        return self._bridge_lc_cache[seam_type]

    def solve_z4(
        self,
        seam_type,
        f_Hz,
        sig_L=2.0e7,
        sig_R=2.0e7,
        sig_B=2.0e7,
        Rc_per_fastener=0.0,
        Lc_per_fastener=0.0,
        shield_bypass_Z=None,
        shield_bypass_ports=None,
    ):
        """Return exact 4x4 open-circuit impedance matrix Z4 for ports:
          0: SMA 1 (Wire 1, x=20mm)
          1: SMA 2 (Wire 1, x=220mm)
          2: SMA 3 (Wire 2, x=20mm)
          3: SMA 4 (Wire 2, x=220mm)
        Optional:
          shield_bypass_Z: complex impedance connecting plate reference nodes of
            shield_bypass_ports=(a, b), modeling an unchoked VNA coax-shield return path!
        """
        omega = 2.0 * np.pi * f_Hz
        Zs_L = sheet_surface_impedance(f_Hz, sig_L, self.t_g, self.two_sided_sheet)
        Zs_R = sheet_surface_impedance(f_Hz, sig_R, self.t_g, self.two_sided_sheet)
        Zs_B = sheet_surface_impedance(f_Hz, sig_B, self.t_g, self.two_sided_sheet)

        node_has_wires = [1 <= m <= self.idx_x22 for m in range(self.n_nodes)]
        node_sizes = [(self.nw + self.ng) if hw else self.ng for hw in node_has_wires]
        offsets = np.r_[0, np.cumsum(node_sizes)]
        n_plate_wire = int(offsets[-1])
        # 4 SMA flange ground reference nodes G0..G3 tied tightly to the 2 strips directly below each SMA
        idx_G = [n_plate_wire + k for k in range(4)]
        n_tot = n_plate_wire + 4

        Y_glob = np.zeros((n_tot, n_tot), dtype=complex)

        def g_ids(m):
            s = offsets[m] + (self.nw if node_has_wires[m] else 0)
            return np.arange(s, s + self.ng)

        def w_ids(m):
            assert node_has_wires[m]
            return np.arange(offsets[m], offsets[m] + self.nw)

        # 1. Longitudinal MTL spans
        for m in range(self.n_nodes - 1):
            dx = self.x_nodes[m + 1] - self.x_nodes[m]
            if m == self.idx_seam_L:
                if seam_type == "continuous":
                    Zs_use = 0.5 * (Zs_L + Zs_R)
                    Z = 1j * omega * self.L_all.copy()
                    Z[self.nw :, self.nw :] += (Zs_use / self.w_g) * np.eye(self.ng)
                    Y = 1j * omega * self.C_all
                    Y_sec = terminal_admittance_mtl(Z, Y, dx)
                    ids = np.r_[w_ids(m), g_ids(m), w_ids(m + 1), g_ids(m + 1)]
                    Y_glob[np.ix_(ids, ids)] += Y_sec
                else:
                    bidx, L_b, C_b = self._get_bridge_lc(seam_type)
                    nb = len(bidx)
                    Z = 1j * omega * L_b.copy()
                    # Add strap internal impedance + optional fastener contact impedance Z_c
                    # Each fastener strap spans n_per_fast strips in parallel across dx
                    n_fast = 2 if seam_type == "edge2" else 1
                    n_per_fast = nb / n_fast
                    z_contact_per_strip_per_m = (Rc_per_fastener + 1j * omega * Lc_per_fastener) * n_per_fast / dx
                    Z[self.nw :, self.nw :] += (Zs_B / self.w_g + z_contact_per_strip_per_m) * np.eye(nb)
                    Y = 1j * omega * C_b
                    Y_sec = terminal_admittance_mtl(Z, Y, dx)
                    ids = np.r_[w_ids(m), g_ids(m)[bidx], w_ids(m + 1), g_ids(m + 1)[bidx]]
                    Y_glob[np.ix_(ids, ids)] += Y_sec
            elif node_has_wires[m] and node_has_wires[m + 1]:
                Zs_use = Zs_L if m < self.idx_seam_L else Zs_R
                Z = 1j * omega * self.L_all.copy()
                Z[self.nw :, self.nw :] += (Zs_use / self.w_g) * np.eye(self.ng)
                Y = 1j * omega * self.C_all
                Y_sec = terminal_admittance_mtl(Z, Y, dx)
                ids = np.r_[w_ids(m), g_ids(m), w_ids(m + 1), g_ids(m + 1)]
                Y_glob[np.ix_(ids, ids)] += Y_sec
            else:
                Zs_use = Zs_L if m < self.idx_seam_L else Zs_R
                Z = 1j * omega * self.L_gnd.copy()
                Z += (Zs_use / self.w_g) * np.eye(self.ng)
                Y = 1j * omega * self.C_gnd
                Y_sec = terminal_admittance_mtl(Z, Y, dx)
                ids = np.r_[g_ids(m), g_ids(m + 1)]
                Y_glob[np.ix_(ids, ids)] += Y_sec

        # 2. Transverse sheet conduction & 2D partial inductance L_y
        if self.include_transverse:
            n_y = self.n_nodes * (self.ng - 1)
            Z_int_diag = np.empty(n_y, dtype=complex)
            idx_m = np.empty(n_y, dtype=int)
            idx_p = np.empty(n_y, dtype=int)
            row = 0
            for m in range(self.n_nodes):
                Zs_use = Zs_L if m <= self.idx_seam_L else Zs_R
                z_branch = Zs_use * (self.w_g / self.dx_eff[m])
                gid = g_ids(m)
                Z_int_diag[row : row + self.ng - 1] = z_branch
                idx_m[row : row + self.ng - 1] = gid[:-1]
                idx_p[row : row + self.ng - 1] = gid[1:]
                row += self.ng - 1
            Z_y = np.diag(Z_int_diag)
            if self.include_Ly:
                Z_y = Z_y + 1j * omega * self.Ly
            # Exact Y_trans = A_y^T Z_y^{-1} A_y (idx_m and idx_p are each strictly unique!)
            G_y = linalg.inv(Z_y)
            G_y = 0.5 * (G_y + G_y.T)
            W = np.zeros((n_tot, n_y), dtype=complex)
            W[idx_m] -= G_y
            W[idx_p] += G_y
            Y_trans = np.zeros((n_tot, n_tot), dtype=complex)
            Y_trans[:, idx_m] -= W
            Y_trans[:, idx_p] += W
            Y_glob += 0.5 * (Y_trans + Y_trans.T)
        else:
            Rg = 0.001
            Y_star = (np.eye(self.ng) - np.ones((self.ng, self.ng)) / self.ng) / Rg
            for m in (0, self.n_nodes - 1):
                gid = g_ids(m)
                Y_glob[np.ix_(gid, gid)] += Y_star

        # 3. Tie SMA flange ground nodes G0..G3 tightly to plate strips directly under each SMA
        Y_flange_half = 0.5 / 1e-6  # ideal flange bond (contact resistance modeled separately if needed)
        port_defs = [
            (0, self.idx_x02, 0),  # SMA 1: wire 0, left
            (1, self.idx_x22, 0),  # SMA 2: wire 0, right
            (2, self.idx_x02, 1),  # SMA 3: wire 1, left
            (3, self.idx_x22, 1),  # SMA 4: wire 1, right
        ]
        port_nodes = []  # (w_node, g_ref_node)
        for p, m_end, w_idx in port_defs:
            gn = idx_G[p]
            gid = g_ids(m_end)
            for cs in self.contact_strips[w_idx]:
                g_strip = gid[cs]
                Y_glob[gn, gn] += Y_flange_half
                Y_glob[g_strip, g_strip] += Y_flange_half
                Y_glob[gn, g_strip] -= Y_flange_half
                Y_glob[g_strip, gn] -= Y_flange_half
            wn = w_ids(m_end)[w_idx]
            port_nodes.append((wn, gn))

        # Optional coaxial shield bypass between the 2 VNA-connected SMA ground flanges
        if shield_bypass_Z is not None and shield_bypass_ports is not None:
            ga = idx_G[shield_bypass_ports[0]]
            gb = idx_G[shield_bypass_ports[1]]
            yb = 1.0 / shield_bypass_Z
            Y_glob[ga, ga] += yb
            Y_glob[gb, gb] += yb
            Y_glob[ga, gb] -= yb
            Y_glob[gb, ga] -= yb

        # 4. Equilibrated LU solve for 4 unit port current injections -> exact Z4x4
        scale = np.sqrt(np.maximum(np.abs(np.diag(Y_glob)), 1e-30))
        Y_norm = Y_glob / scale[:, None] / scale[None, :]
        lu = linalg.lu_factor(Y_norm)

        Z4 = np.zeros((4, 4), dtype=complex)
        for k in range(4):
            rhs = np.zeros(n_tot, dtype=complex)
            wk, gk = port_nodes[k]
            rhs[wk] = +1.0
            rhs[gk] = -1.0
            v = linalg.lu_solve(lu, rhs / scale) / scale
            for j in range(4):
                wj, gj = port_nodes[j]
                Z4[j, k] = v[wj] - v[gj]

        # Add vertical SMA center-pin self-inductance on diagonal
        if self.include_pin_L:
            Z4 += (1j * omega * self.L_pin) * np.eye(4)

        return Z4


def z4_to_s2_terminated(Z4, active_ports, Z0=50.0, Y_unused=0.0, Z_series_port=0.0):
    """Reduce 4x4 Z-matrix to exact 2x2 S-matrix for active_ports=(a, b),
    with admittance Y_unused (0 => strict open circuit; j*w*C_open => fringing cap; 1/50 => 50-ohm match)
    connected at the two unused ports, and optional series contact impedance Z_series_port at each active port.
    """
    a, b = active_ports
    unused = [p for p in range(4) if p not in active_ports]
    if abs(Y_unused) == 0.0:
        Z2 = Z4[np.ix_([a, b], [a, b])].copy()
    else:
        # Exact Schur complement: I_u = -Y_unused * V_u => (I + Z_uu Y_u) I_u = -Y_u Z_ua I_a
        Z_aa = Z4[np.ix_([a, b], [a, b])]
        Z_au = Z4[np.ix_([a, b], unused)]
        Z_ua = Z4[np.ix_(unused, [a, b])]
        Z_uu = Z4[np.ix_(unused, unused)]
        Z_term = (1.0 / Y_unused) * np.eye(2)
        Z2 = Z_aa - Z_au @ linalg.solve(Z_uu + Z_term, Z_ua)

    if Z_series_port != 0.0:
        Z2 = Z2 + Z_series_port * np.eye(2)

    I2 = np.eye(2, dtype=complex)
    S2 = (Z2 - Z0 * I2) @ linalg.inv(Z2 + Z0 * I2)
    return S2


def run_baseline_suite():
    from task1_audit import parse_s2p, DATA_DIR, OUT_DIR

    f_exp = parse_s2p(DATA_DIR / "C1_AlFull_Thru1_Open_Raw.s2p")["freq"]
    print(f"Running 2-wire TC-DG-MTL baseline on N={len(f_exp)} exact experimental frequencies...")

    t0 = time.perf_counter()
    model = TwoWireSeamTCDGModel(
        ng=48,
        n_sub_half=6,        # Matches validated tc_dg_mtl.py mesh (ng=48, n_sub_half=6)
        wire_h=0.0045,       # Midpoint of 4-5 mm target (unfitted!)
        wire_r=0.0005,       # 1.0 mm nominal diameter
        wire_spacing=0.020,  # 20.0 mm nominal spacing
        t_g=0.0015,          # 1.5 mm nominal plate thickness
        seam_gap=0.002,      # 2.0 mm nominal gap
        include_transverse=True,
        include_Ly=True,
        include_pin_L=True,
    )
    print(f"Model built in {time.perf_counter()-t0:.2f}s (ng={model.ng}, n_nodes={model.n_nodes}, L_pin={model.L_pin*1e9:.2f} nH)")

    configs = {
        "Thru1": (0, 1),
        "Thru2": (2, 3),
        "NEXT": (0, 2),
        "FEXT": (0, 3),
    }

    out = {"freq": f_exp}
    max_recip = 0.0
    max_sigma = 0.0

    t1 = time.perf_counter()
    for case_name, seam_type, sig_R in [
        ("C1", "continuous", 2.0e7),
        ("C3", "edge2", 16500.0),
        ("C3_AlOnlyEdge2", "edge2", 2.0e7),      # Ablation: seam geometry only (Al-Al edge2)
        ("C2_AC_Cont", "continuous", 16500.0),   # Ablation: material only (Al-CFRP continuous)
    ]:
        s21_open = {k: np.zeros(len(f_exp), dtype=complex) for k in configs}
        s21_50ohm = {k: np.zeros(len(f_exp), dtype=complex) for k in configs}
        for i, f in enumerate(f_exp):
            Z4 = model.solve_z4(seam_type, f, sig_L=2.0e7, sig_R=sig_R, sig_B=2.0e7)
            recip = linalg.norm(Z4 - Z4.T) / max(linalg.norm(Z4), 1e-30)
            if recip > max_recip:
                max_recip = recip
            for cname, ports in configs.items():
                S_op = z4_to_s2_terminated(Z4, ports, Z0=50.0, Y_unused=0.0)
                S_50 = z4_to_s2_terminated(Z4, ports, Z0=50.0, Y_unused=1.0 / 50.0)
                s21_open[cname][i] = S_op[1, 0]
                s21_50ohm[cname][i] = S_50[1, 0]
                sv = float(np.max(linalg.svdvals(S_op)))
                if sv > max_sigma:
                    max_sigma = sv
        for cname in configs:
            out[f"{case_name}_open_{cname}"] = s21_open[cname]
            out[f"{case_name}_50ohm_{cname}"] = s21_50ohm[cname]

    print(f"Solved 4 cases x {len(f_exp)} freqs in {time.perf_counter()-t1:.2f}s")
    print(f"Verification: max reciprocity err = {max_recip:.3e}, max singular value sigma_max(S) = {max_sigma:.12f}")

    np.savez(OUT_DIR / "tc_dg_2wire_baseline.npz", **out)

    # Quick quantitative preview: Open vs 50-ohm matched C3 - C1
    def dB(z):
        return 20.0 * np.log10(np.maximum(np.abs(z), 1e-15))

    print("\n=== SIMULATION PREVIEW (ZERO-FIT BASELINE: h=4.5mm, sigma_CFRP=16.5 kS/m, Rc=0) ===")
    for mode_tag in ("open", "50ohm"):
        print(f"\n--- Termination: {mode_tag.upper()} ---")
        for f_spot in [0.3e6, 10e6, 30e6, 50e6, 100e6, 150e6, 200e6, 250e6, 300e6]:
            idx = int(np.argmin(np.abs(f_exp - f_spot)))
            c1_t1 = dB(out[f"C1_{mode_tag}_Thru1"][idx])
            c3_t1 = dB(out[f"C3_{mode_tag}_Thru1"][idx])
            c1_nx = dB(out[f"C1_{mode_tag}_NEXT"][idx])
            c3_nx = dB(out[f"C3_{mode_tag}_NEXT"][idx])
            c1_fx = dB(out[f"C1_{mode_tag}_FEXT"][idx])
            c3_fx = dB(out[f"C3_{mode_tag}_FEXT"][idx])
            print(f"  f={f_exp[idx]/1e6:6.1f} MHz | Thru1: C1={c1_t1:6.2f}, C3={c3_t1:6.2f} (Δ={c3_t1-c1_t1:+5.2f}) | "
                  f"NEXT: C1={c1_nx:6.2f}, C3={c3_nx:6.2f} (Δ={c3_nx-c1_nx:+6.2f}) | "
                  f"FEXT: C1={c1_fx:6.2f}, C3={c3_fx:6.2f} (Δ={c3_fx-c1_fx:+6.2f})")

    # Check if C1 open NEXT has a deep null in simulation too!
    c1_nx_op = dB(out["C1_open_NEXT"])
    c3_nx_op = dB(out["C3_open_NEXT"])
    m_hi = f_exp > 100e6
    idx_n1 = np.argmin(c1_nx_op[m_hi]) + np.argmax(m_hi)
    idx_n3 = np.argmin(c3_nx_op[m_hi]) + np.argmax(m_hi)
    print(f"\nSim C1_open NEXT min (>100 MHz): {c1_nx_op[idx_n1]:.2f} dB @ {f_exp[idx_n1]/1e6:.2f} MHz")
    print(f"Sim C3_open NEXT min (>100 MHz): {c3_nx_op[idx_n3]:.2f} dB @ {f_exp[idx_n3]/1e6:.2f} MHz")


if __name__ == "__main__":
    run_baseline_suite()
