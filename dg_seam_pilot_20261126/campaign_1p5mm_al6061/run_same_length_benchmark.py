"""Genuine SAME-LENGTH Scaling Benchmark on AMD EPYC 9654 (DESKTOP-730NDTB):
Surface PEEC vs. True Same-Length TC-DG-MTL at L_tot = 0.24, 0.48, 0.96, 1.44 m
under UNIFIED FEKO SK3 thin-sheet surface impedance (two_sided=False).

Fixes the previous bug where TC-DG-MTL instantiated a fixed 0.24-m model inside the
length-scaling loop. Here BOTH solvers model the EXACT SAME L_tot geometry:
  - Plate length L_tot in [0, L_tot], wires in [0.02, L_tot - 0.02], seam at x_s = L_tot / 2.
  - Surface PEEC discretizes the entire active wire span with target_dx = 12 mm.
  - TC-DG-MTL places a fixed seam-localized transverse window [x_s - 0.10, x_s + 0.10] m
    around x_s = L_tot / 2 and represents the uniform remote bays [0.02, x_s - 0.10] and
    [x_s + 0.10, L_tot - 0.02] analytically as single exact uniform MTL spans!
  - Also cross-checks CM NEXT/FEXT between same-length TC-DG-MTL and same-length Surface PEEC
    at 10 MHz (strictly quasi-TEM even at 1.44 m, L_tot / lambda = 0.048) AND measures genuine
    per-frequency wall-clock time on the exact same machine for both Ng=48 (0.24 m) and Ng=24 (0.24..1.44 m).
"""
import os
for k in ('OMP_NUM_THREADS', 'MKL_NUM_THREADS', 'OPENBLAS_NUM_THREADS'):
    os.environ[k] = '1'
from pathlib import Path
import json, platform, sys, time
import numpy as np
from scipy import linalg, sparse

CAMP = Path(__file__).resolve().parent
ROOT = CAMP.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(CAMP))

from tc_dg_mtl import (
    MU0, EPS0,
    partial_inductance_y_patches,
    build_section_lc,
    sheet_surface_impedance,
    terminal_admittance_mtl,
)
import run_surface_peec_1p5mm as peec_mod

T_G = 0.0015
SIG_AL = 2.4e7
SIG_CF = 16500.0


def dB(z):
    return float(20.0 * np.log10(max(abs(z), 1e-30)))


class SameLengthTCDG:
    """True L_tot-length TC-DG-MTL with fixed seam-localized transverse window + exact analytical outer bays."""

    def __init__(self, L_tot=0.240, ng=24, n_sub_half=7, wire_h=0.004, win_half=0.099, block_diag_Ly=False, outer_subdivisions=1):
        t_setup0 = time.perf_counter()
        self.L_tot = L_tot
        self.W = 0.120; self.t_g = T_G; self.ng = ng; self.w_g = self.W / ng
        self.block_diag_Ly = block_diag_Ly
        self.strip_y = -0.5 * self.W + (np.arange(ng) + 0.5) * self.w_g
        self.wire_y = np.array([-0.0111, -0.0089, 0.0089, 0.0111])
        self.wire_h = wire_h; self.wire_r = 0.00055; self.arm_r = 0.000055

        x_wL = 0.020
        x_wR = L_tot - 0.020
        x_s = 0.5 * L_tot
        x_sL = x_s - 0.001
        x_sR = x_s + 0.001

        # Seam-localized transverse window of half-width win_half around seam (0.099 m matches 0.24 m exactly)
        win_L = max(x_wL, x_sL - win_half)
        win_R = min(x_wR, x_sR + win_half)

        u = np.linspace(0.0, 1.0, n_sub_half + 1)
        s = 0.5 * (1.0 - np.cos(np.pi * u))
        x_left_win = win_L + (x_sL - win_L) * s
        x_right_win = x_sR + (win_R - x_sR) * s

        if int(outer_subdivisions) != outer_subdivisions or outer_subdivisions < 1:
            raise ValueError("outer_subdivisions must be a positive integer")
        pts = [0.0]
        if win_L > x_wL + 1e-9:
            pts.extend(np.linspace(x_wL, win_L, int(outer_subdivisions)+1)[:-1])
        pts.extend(x_left_win.tolist())
        pts.extend(x_right_win.tolist())
        if win_R < x_wR - 1e-9:
            pts.extend(np.linspace(win_R, x_wR, int(outer_subdivisions)+1)[1:])
        pts.append(L_tot)

        self.x_nodes = np.array(pts, dtype=float)
        assert np.all(np.diff(self.x_nodes) > 1e-9)
        self.n_nodes = len(self.x_nodes)
        self.idx_x02 = int(np.argmin(np.abs(self.x_nodes - x_wL)))
        self.idx_seam_L = int(np.argmin(np.abs(self.x_nodes - x_sL)))
        self.idx_seam_R = self.idx_seam_L + 1
        self.idx_x22 = int(np.argmin(np.abs(self.x_nodes - x_wR)))

        self.L_all, self.C_all = build_section_lc(self.wire_y, self.wire_h, self.wire_r, self.strip_y, self.w_g, True)
        self.L_gnd, self.C_gnd = build_section_lc(self.wire_y, self.wire_h, self.wire_r, self.strip_y, self.w_g, False)
        # Match SurfacePEECModel bridge selection rule IDENTICALLY (<= 0.0025 + 1e-9 -> identical strips!)
        self.bidx = np.where((np.abs(self.strip_y + 0.040) <= 0.0025 + 1e-9) |
                             (np.abs(self.strip_y - 0.040) <= 0.0025 + 1e-9))[0]
        self.L_b, self.C_b = build_section_lc(self.wire_y, self.wire_h, self.wire_r, self.strip_y[self.bidx], self.w_g, True)

        # Transverse stations: non-overlapping control-volume intervals clipped to 60 mm on uniform outer bays
        self.dx_eff = np.zeros(self.n_nodes)
        self.x_cell_center = np.zeros(self.n_nodes)
        for m in range(self.n_nodes):
            dl = (self.x_nodes[m] - self.x_nodes[m - 1]) if (m > 0 and m != self.idx_seam_R) else 0.0
            dr = (self.x_nodes[m + 1] - self.x_nodes[m]) if (m < self.n_nodes - 1 and m != self.idx_seam_L) else 0.0
            # Clip tributary half-span on long uniform outer bays to <= 30 mm (span cap 60 mm)
            xl = self.x_nodes[m] - 0.5 * min(dl, 0.06)
            xr = self.x_nodes[m] + 0.5 * min(dr, 0.06)
            self.dx_eff[m] = xr - xl
            self.x_cell_center[m] = 0.5 * (xl + xr)

        centers, widths = [], []
        for m in range(self.n_nodes):
            xc, dxm = self.x_cell_center[m], self.dx_eff[m]
            for k in range(self.ng - 1):
                centers.append((xc, 0.5 * (self.strip_y[k] + self.strip_y[k + 1])))
                widths.append((dxm, self.w_g))
        self.Ly = partial_inductance_y_patches(np.array(centers), np.array(widths))
        self.n_by = self.n_nodes * (self.ng - 1)

        self.L_arm = (MU0 * 0.0011 / (2.0 * np.pi)) * (np.log(0.0022 / self.arm_r) - 1.0)
        self.L_gnd_lead = (MU0 * self.wire_h / (2.0 * np.pi)) * (np.log(2.0 * self.wire_h / self.arm_r) - 1.0)
        self.contact_strips = {
            0: np.argsort(np.abs(self.strip_y + 0.010))[:2],
            1: np.argsort(np.abs(self.strip_y - 0.010))[:2],
        }
        node_has_wires = [self.idx_x02 <= m <= self.idx_x22 for m in range(self.n_nodes)]
        self.n_tot = int(sum((4 + ng) if hw else ng for hw in node_has_wires)) + 4
        self.setup_seconds = time.perf_counter() - t_setup0
        self.Ly_mb = self.Ly.nbytes / (1024.0 * 1024.0)

    def solve(self, f_Hz, R_load=50.0):
        t0 = time.perf_counter()
        omega = 2.0 * np.pi * f_Hz
        Zs_L = sheet_surface_impedance(f_Hz, SIG_AL, self.t_g, False)
        Zs_R = sheet_surface_impedance(f_Hz, SIG_CF, self.t_g, False)
        Zs_B = sheet_surface_impedance(f_Hz, SIG_AL, self.t_g, False)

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
                Z = 1j * omega * self.L_b.copy()
                Z[4:, 4:] += (Zs_B / self.w_g) * np.eye(len(self.bidx))
                Y_sec = terminal_admittance_mtl(Z, 1j * omega * self.C_b, dx)
                ids = np.r_[w_ids(m), g_ids(m)[self.bidx], w_ids(m + 1), g_ids(m + 1)[self.bidx]]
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
        A_y_sp = sparse.csc_matrix((vv, (ri, cj)), shape=(n_y, n_tot))
        if self.block_diag_Ly:
            nb = self.ng - 1
            Z_inv = np.zeros((n_y, n_y), dtype=complex)
            for m_b in range(self.n_nodes):
                s0, s1 = m_b * nb, (m_b + 1) * nb
                Z_blk = np.diag(Z_int_diag[s0:s1]) + 1j * omega * self.Ly[s0:s1, s0:s1]
                Z_inv[s0:s1, s0:s1] = linalg.inv(Z_blk, overwrite_a=True)
        else:
            Z_inv = linalg.inv(np.diag(Z_int_diag) + 1j * omega * self.Ly, overwrite_a=True)
        Y_trans = (A_y_sp.T @ (A_y_sp.T @ Z_inv.T).T)
        Y_glob += 0.5 * (Y_trans + Y_trans.T)

        Y_arm = 1.0 / (R_load + 1j * omega * self.L_arm)
        Y_gnd_half = 0.5 / (1j * omega * self.L_gnd_lead)
        pmeta = []
        for pair in (0, 1):
            for side, me in enumerate((self.idx_x02, self.idx_x22)):
                nn = idx_N[2 * pair + side]; gid = g_ids(me); wid = w_ids(me)
                for cs in self.contact_strips[pair]:
                    gn = gid[cs]
                    Y_glob[nn, nn] += Y_gnd_half; Y_glob[gn, gn] += Y_gnd_half
                    Y_glob[nn, gn] -= Y_gnd_half; Y_glob[gn, nn] -= Y_gnd_half
                for leg in (0, 1):
                    p = 4 * pair + 2 * side + leg; wn = wid[2 * pair + leg]
                    Y_glob[nn, nn] += Y_arm; Y_glob[wn, wn] += Y_arm
                    Y_glob[nn, wn] -= Y_arm; Y_glob[wn, nn] -= Y_arm
                    pmeta.append((p, nn, wn))

        sc = np.sqrt(np.maximum(np.abs(np.diag(Y_glob)), 1e-30))
        lu = linalg.lu_factor((Y_glob / sc[:, None]) / sc[None, :])
        out = {}
        for mode in ('DM', 'CM'):
            e = np.zeros(8); e[:2] = [-0.5, 0.5] if mode == 'DM' else [0.5, 0.5]
            rhs = np.zeros(n_tot, dtype=complex)
            for p, nn, wn in pmeta:
                if e[p] != 0.0:
                    rhs[wn] += e[p] * Y_arm; rhs[nn] -= e[p] * Y_arm
            V = linalg.lu_solve(lu, rhs / sc) / sc
            ip = np.array([(e[p] + V[nn] - V[wn]) * Y_arm for p, nn, wn in pmeta])
            vp = e - R_load * ip
            den = (vp[1] - vp[0]) if mode == 'DM' else 0.5 * (vp[0] + vp[1])
            out[mode] = dict(
                NEXT_c=0.5 * (vp[4] + vp[5]) / den,
                FEXT_c=0.5 * (vp[6] + vp[7]) / den,
            )
        return out, time.perf_counter() - t0


def patch_peec_sk3():
    """Patch run_surface_peec_1p5mm to use UNIFIED SK3 two_sided=False."""
    orig = peec_mod.sheet_surface_impedance
    peec_mod.sheet_surface_impedance = lambda f, s, t, two_sided=False: orig(f, s, t, False)


def main():
    patch_peec_sk3()
    print('Host:', platform.node(), flush=True)

    # 1. Baseline 0.24 m at Ng=48 (single-thread, idle, unified SK3, exact centroids)
    import tracemalloc
    tracemalloc.start()
    pm48 = peec_mod.SurfacePEECModel(L_tot=0.240, x_seam=0.120, ng=48, n_sub_half=8, wire_h=0.004, uniform_x=False)
    pm48.solve(100e6)
    _, peec48_peak_bytes = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    tp48 = [pm48.solve(100e6)[1] for _ in range(5)]

    tracemalloc.start()
    tc48 = SameLengthTCDG(L_tot=0.240, ng=48, n_sub_half=8, wire_h=0.004)
    tc48.solve(100e6)
    _, tc48_peak_bytes = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    tt48 = [tc48.solve(100e6)[1] for _ in range(5)]

    tc48_blk = SameLengthTCDG(L_tot=0.240, ng=48, n_sub_half=8, wire_h=0.004, block_diag_Ly=True)
    tc48_blk.solve(100e6)
    tt48_blk = [tc48_blk.solve(100e6)[1] for _ in range(5)]

    base_024 = dict(
        peec48=dict(mna_dofs=pm48.n_tot + pm48.n_bx + pm48.n_by, nodes=pm48.n_tot,
                    n_bx=pm48.n_bx, n_by=pm48.n_by,
                    static_MB=round(pm48.dense_mb, 2),
                    nodal_mat_MB=round(16.0 * pm48.n_tot * pm48.n_tot / (1024.0**2), 2),
                    peak_alloc_MB=round(peec48_peak_bytes / (1024.0**2), 2),
                    setup_s=round(pm48.setup_seconds, 2),
                    per_freq_s=round(float(np.median(tp48)), 4)),
        tc48=dict(nodes=tc48.n_tot, n_by=tc48.n_by,
                  static_Ly_MB=round(tc48.Ly_mb, 2),
                  nodal_mat_MB=round(16.0 * tc48.n_tot * tc48.n_tot / (1024.0**2), 2),
                  peak_alloc_MB=round(tc48_peak_bytes / (1024.0**2), 2),
                  setup_s=round(tc48.setup_seconds, 2),
                  per_freq_s=round(float(np.median(tt48)), 4)),
        tc48_block_diag=dict(nodes=tc48_blk.n_tot, n_by=tc48_blk.n_by,
                             static_Ly_blk_MB=round(tc48_blk.Ly_mb, 2),
                             packed_estimate_MiB=round(tc48_blk.Ly_mb / tc48_blk.n_nodes, 2),
                             per_freq_s=round(float(np.median(tt48_blk)), 4)),
    )
    print('BASE_024_NG48:', base_024, flush=True)

    # 2. Genuine SAME-LENGTH, IDENTICAL-BRIDGE scaling at f = 10 MHz (L_tot <= 0.048 lambda, strictly quasi-TEM!)
    def wrap_deg(d):
        return float((d + 180.0) % 360.0 - 180.0)

    scaling = []
    for L_tot in [0.24, 0.48, 0.96, 1.44]:
        pm = peec_mod.SurfacePEECModel(L_tot=L_tot, x_seam=0.5 * L_tot, ng=24, uniform_x=True, target_dx=0.012)
        ans_p10, _ = pm.solve(10e6)
        tp = [pm.solve(10e6)[1] for _ in range(3)]

        tc = SameLengthTCDG(L_tot=L_tot, ng=24, n_sub_half=7, wire_h=0.004, win_half=0.099)
        assert np.array_equal(pm.bidx_edge2, tc.bidx), f'Bridge mismatch: {pm.bidx_edge2} vs {tc.bidx}'
        ans_t10, _ = tc.solve(10e6)
        tt = [tc.solve(10e6)[1] for _ in range(5)]

        zn_t, zn_p = ans_t10['CM']['NEXT_c'], ans_p10['CM']['NEXT_c']
        zf_t, zf_p = ans_t10['CM']['FEXT_c'], ans_p10['CM']['FEXT_c']
        diff_10M_N = abs(dB(zn_t) - dB(zn_p))
        diff_10M_F = abs(dB(zf_t) - dB(zf_p))
        ph_10M_N = abs(wrap_deg(np.degrees(np.angle(zn_t)) - np.degrees(np.angle(zn_p))))
        ph_10M_F = abs(wrap_deg(np.degrees(np.angle(zf_t)) - np.degrees(np.angle(zf_p))))
        row = dict(
            L_tot_m=L_tot,
            f_eval_MHz=10.0,
            bridge_strips=tc.bidx.tolist(),
            peec_mna_dofs=pm.n_tot + pm.n_bx + pm.n_by,
            peec_nodes=pm.n_tot,
            peec_static_MB=round(pm.dense_mb, 2),
            peec_nodal_MB=round(16.0 * pm.n_tot * pm.n_tot / (1024.0**2), 2),
            peec_setup_s=round(pm.setup_seconds, 2),
            peec_per_freq_s=round(float(np.median(tp)), 4),
            tc_nodes=tc.n_tot,
            tc_n_by=tc.n_by,
            tc_n_xnodes=tc.n_nodes,
            tc_static_Ly_MB=round(tc.Ly_mb, 2),
            tc_nodal_MB=round(16.0 * tc.n_tot * tc.n_tot / (1024.0**2), 2),
            tc_setup_s=round(tc.setup_seconds, 2),
            tc_per_freq_s=round(float(np.median(tt)), 4),
            speedup_vs_peec=round(float(np.median(tp)) / max(float(np.median(tt)), 1e-6), 1),
            agree_10MHz_NEXT_dB=round(diff_10M_N, 2),
            agree_10MHz_FEXT_dB=round(diff_10M_F, 2),
            agree_10MHz_NEXT_deg=round(ph_10M_N, 2),
            agree_10MHz_FEXT_deg=round(ph_10M_F, 2),
        )
        scaling.append(row)
        print('SAME_LENGTH:', row, flush=True)

    # 3. Window-width sensitivity check at L_tot = 1.44 m (win_half = 0.060, 0.099, 0.150, 0.240 m)
    win_sens = []
    ref_w = None
    for wh, nsub in [(0.060, 7), (0.099, 7), (0.150, 10), (0.240, 14)]:
        tc_w = SameLengthTCDG(L_tot=1.44, ng=24, n_sub_half=nsub, wire_h=0.004, win_half=wh)
        ans_w, _ = tc_w.solve(10e6)
        zn_w = ans_w['CM']['NEXT_c']
        if wh == 0.240:
            ref_w = zn_w
        win_sens.append(dict(win_half_mm=round(wh * 1e3, 1), n_xnodes=tc_w.n_nodes,
                             sum_dx_mm=round(float(np.sum(tc_w.dx_eff)) * 1e3, 1),
                             NEXT_dB=round(dB(zn_w), 4), NEXT_deg=round(float(np.degrees(np.angle(zn_w))), 3)))
    for item in win_sens:
        item['diff_vs_240mm_dB'] = round(item['NEXT_dB'] - win_sens[-1]['NEXT_dB'], 4)
    print('WINDOW_SENSITIVITY_1440mm:', win_sens, flush=True)

    out = dict(matrix_storage_unit="MiB", host=platform.node(), base_024_ng48=base_024, same_length_ng24=scaling,
               window_sensitivity_1440mm=win_sens)
    (CAMP / 'peec_same_length_benchmark.json').write_text(json.dumps(out, indent=2), encoding='utf-8')
    print('SAME-LENGTH BENCHMARK COMPLETE!', flush=True)


if __name__ == '__main__':
    main()
