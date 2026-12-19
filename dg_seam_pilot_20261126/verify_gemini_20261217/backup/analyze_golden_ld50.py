"""Golden 100-MHz Control Audit: Unified 50-Ohm Terminations & FEKO SK3 Sheet Impedance.

Performs three strict checks with ZERO hidden normalization:
  1. FEKO LD50 (LZ=50 Ohm on all 8 ports) vs. FEKO 8-port SP benchmark (feko_1p5mm_responses.csv)
     self-consistency gate (< 0.001 dB on CM NEXT/FEXT & Zin).
  2. UN-NORMALIZED complex port voltages (V_drv, V_NEXT, V_FEXT, Zin) comparison:
     FEKO MoM vs. TC-DG-MTL (both SK3 one-sided two_sided=False and old two_sided=True).
  3. UN-NORMALIZED complex fastener bridge currents (mA & deg) and seam-bank transverse
     currents I_y(y) (mA & deg) across exact identical integration cross-sections on
     Case S1 (AC_edge2), Case M3 (ACA_double_stagger), AC_asym3, and AC_continuous.
"""
from pathlib import Path
import csv, re, sys
import numpy as np
from scipy import linalg

CAMP = Path(__file__).resolve().parent
ROOT = CAMP.parent
sys.path.insert(0, str(ROOT))

from tc_dg_mtl import (
    MU0, EPS0,
    partial_inductance_y_patches,
    build_section_lc,
    sheet_surface_impedance,
    terminal_admittance_mtl,
)

T_G = 0.0015
SIG_AL = 2.4e7
SIG_CF = 16500.0
F_HZ = 100e6
R_LOAD = 50.0


def dB(z):
    return float(20.0 * np.log10(max(abs(z), 1e-30)))


def deg(z):
    return float(np.degrees(np.angle(z)))


def wrap_deg(d):
    return float((d + 180.0) % 360.0 - 180.0)


def parse_feko_ld50_out(path):
    """Parse voltage sources, lumped load voltages/currents (all 8 ports), and triangle Jx/Jy."""
    txt = Path(path).read_text(errors='replace')
    lines = txt.splitlines()

    # 1. Voltage sources 1 and 2
    vs_curr = {}
    vs_z = {}
    i = 0
    while i < len(lines):
        m = re.search(r'DATA OF THE VOLTAGE SOURCE NO\.\s+(\d+)', lines[i])
        if m:
            idx = int(m.group(1))
            for j in range(i + 1, min(i + 12, len(lines))):
                if 'Current   in A' in lines[j]:
                    parts = lines[j].split()
                    vs_curr[idx] = complex(float(parts[3]), float(parts[4]))
                elif 'Impedance in Ohm' in lines[j]:
                    parts = lines[j].split()
                    vs_z[idx] = complex(float(parts[3]), float(parts[4]))
        i += 1

    # 2. Lumped segment loads (all 8 ports, in order lab = 1..8)
    load_V = []
    load_I = []
    load_Z = []
    load_P = []
    in_loads = False
    for line in lines:
        if 'RESULTS FOR LOADS' in line:
            in_loads = True
            continue
        if in_loads:
            if 'POWER LOSS METAL' in line:
                break
            if '|' in line and ('Resistor' in line or 'Impedance' in line or 'Complex' in line):
                cols = [c.strip() for c in line.split('|')]
                if len(cols) >= 3:
                    nums = re.findall(r'[-+]?\d+\.\d+E[-+]\d+', cols[2])
                    if len(nums) >= 7:
                        load_V.append(complex(float(nums[0]), float(nums[1])))
                        load_I.append(complex(float(nums[2]), float(nums[3])))
                        load_Z.append(complex(float(nums[4]), float(nums[5])))
                        load_P.append(float(nums[6]))

    # 3. Triangle surface currents
    xs, ys, jxs, jys = [], [], [], []
    in_tri = False
    for line in lines:
        if 'VALUES OF THE CURRENT DENSITY VECTOR ON TRIANGLES' in line:
            in_tri = True
            continue
        if in_tri:
            if 'CURRENTS ON SEGMENTS' in line or 'CURRENT ON SEGMENTS' in line or 'RESULTS FOR LOADS' in line or 'POWER LOSS' in line:
                break
            parts = line.split()
            if len(parts) >= 10:
                try:
                    int(parts[0])
                    x = float(parts[1]); y = float(parts[2]); z = float(parts[3])
                    jx_m = float(parts[4]); jx_p = float(parts[5])
                    jy_m = float(parts[6]); jy_p = float(parts[7])
                except ValueError:
                    continue
                if abs(z) > 1e-6:
                    continue
                xs.append(x); ys.append(y)
                jxs.append(jx_m * np.exp(1j * np.radians(jx_p)))
                jys.append(jy_m * np.exp(1j * np.radians(jy_p)))

    return dict(
        vs_curr=vs_curr,
        vs_z=vs_z,
        load_V=np.array(load_V, dtype=complex),
        load_I=np.array(load_I, dtype=complex),
        load_Z=np.array(load_Z, dtype=complex),
        load_P=np.array(load_P, dtype=float),
        tri_x=np.array(xs, dtype=float),
        tri_y=np.array(ys, dtype=float),
        tri_Jx=np.array(jxs, dtype=complex),
        tri_Jy=np.array(jys, dtype=complex),
    )


def feko_mesh_edges(topo):
    """EXACT quad-cell edges (m) from run_feko_1p5mm_all.build_plate_mesh_unified (level='M1')."""
    yy = np.round(np.linspace(-0.06, 0.06, 49), 12)
    if topo == 'center120':
        x_left = np.round(np.r_[np.linspace(0.0, 0.02, 5), np.linspace(0.02, 0.115, 20)[1:], 0.119], 12)
        x_right = np.round(np.r_[0.121, np.linspace(0.125, 0.22, 20), np.linspace(0.22, 0.24, 5)[1:]], 12)
        xx = np.r_[x_left, 0.120, x_right]
    elif topo == 'double_stagger':
        xx = np.round(np.r_[
            np.linspace(0.0, 0.02, 5),
            np.linspace(0.02, 0.075, 12)[1:],
            [0.079, 0.080, 0.081],
            np.linspace(0.085, 0.155, 15),
            [0.159, 0.160, 0.161],
            np.linspace(0.165, 0.22, 12),
            np.linspace(0.22, 0.24, 5)[1:],
        ], 12)
    else:
        raise ValueError(topo)
    return xx, yy


def bin_feko_quads(parsed, topo):
    """Average the 2 triangles inside each FEKO mesh quad cell -> exact (xx, yy, Jx_grid, Jy_grid)."""
    xx, yy = feko_mesh_edges(topo)
    nx, ny = len(xx) - 1, len(yy) - 1
    Jx_sum = np.zeros((nx, ny), dtype=complex)
    Jy_sum = np.zeros((nx, ny), dtype=complex)
    cnt = np.zeros((nx, ny), dtype=int)

    ix = np.searchsorted(xx, parsed['tri_x'], side='right') - 1
    iy = np.searchsorted(yy, parsed['tri_y'], side='right') - 1
    valid = (ix >= 0) & (ix < nx) & (iy >= 0) & (iy < ny)
    for k in np.flatnonzero(valid):
        Jx_sum[ix[k], iy[k]] += parsed['tri_Jx'][k]
        Jy_sum[ix[k], iy[k]] += parsed['tri_Jy'][k]
        cnt[ix[k], iy[k]] += 1

    Jx = np.where(cnt > 0, Jx_sum / np.maximum(cnt, 1), np.nan + 0j)
    Jy = np.where(cnt > 0, Jy_sum / np.maximum(cnt, 1), np.nan + 0j)
    return xx, yy, Jx, Jy, cnt


class UnifiedTCDG:
    """Clean unified single/multi-seam TC-DG-MTL solver with selectable two_sided sheet impedance."""

    def __init__(self, seams, panel_sigs, ng=48, target_dx=0.012, two_sided=False, n_sub_single=8):
        self.W = 0.120
        self.t_g = T_G
        self.ng = ng
        self.w_g = self.W / ng
        self.strip_y = -0.5 * self.W + (np.arange(ng) + 0.5) * self.w_g
        self.wire_y = np.array([-0.0111, -0.0089, 0.0089, 0.0111])
        self.wire_h = 0.004
        self.wire_r = 0.00055
        self.arm_r = 0.000055
        self.seams = seams
        self.panel_sigs = panel_sigs
        self.two_sided = two_sided

        if len(seams) == 1:
            xL, xR, _, _ = seams[0]
            u = np.linspace(0.0, 1.0, n_sub_single + 1)
            s = 0.5 * (1.0 - np.cos(np.pi * u))
            x_left = 0.02 + (xL - 0.02) * s
            x_right = xR + (0.22 - xR) * s
            self.x_nodes = np.r_[0.0, x_left, x_right, 0.24]
            self.idx_x02 = 1
            self.seam_left_indices = [1 + n_sub_single]
            self.seam_right_indices = [2 + n_sub_single]
            self.idx_x22 = 2 + 2 * n_sub_single
        else:
            x_list = [0.0, 0.01, 0.02]
            self.idx_x02 = 2
            self.seam_left_indices = []
            self.seam_right_indices = []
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
        seam_L_set = set(self.seam_left_indices)
        seam_R_set = set(self.seam_right_indices)
        self.node_panel = np.zeros(self.n_nodes, dtype=int)
        p_idx = 0
        for m in range(self.n_nodes):
            if m in seam_R_set:
                p_idx += 1
            self.node_panel[m] = p_idx

        self.L_all, self.C_all = build_section_lc(self.wire_y, self.wire_h, self.wire_r, self.strip_y, self.w_g, True)
        self.L_gnd, self.C_gnd = build_section_lc(self.wire_y, self.wire_h, self.wire_r, self.strip_y, self.w_g, False)

        # Tributary x-intervals [x_lo[m], x_hi[m]] for each cross-section node m (exact partition of plates!)
        self.x_lo = np.zeros(self.n_nodes)
        self.x_hi = np.zeros(self.n_nodes)
        for m in range(self.n_nodes):
            self.x_lo[m] = 0.5 * (self.x_nodes[m - 1] + self.x_nodes[m]) if (m > 0 and m not in seam_R_set) else self.x_nodes[m]
            self.x_hi[m] = 0.5 * (self.x_nodes[m] + self.x_nodes[m + 1]) if (m < self.n_nodes - 1 and m not in seam_L_set) else self.x_nodes[m]
        self.dx_eff = self.x_hi - self.x_lo

        centers, widths = [], []
        for m in range(self.n_nodes):
            xc = 0.5 * (self.x_lo[m] + self.x_hi[m])
            dxm = self.dx_eff[m]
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
        self._seam_map = {idx_L: s for idx_L, s in zip(self.seam_left_indices, seams)}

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
            L_b, C_b = build_section_lc(self.wire_y, self.wire_h, self.wire_r, self.strip_y[bidx], self.w_g, True)
            self._bridge_lc_cache[seam_type] = (bidx, L_b, C_b)
        return self._bridge_lc_cache[seam_type]

    def solve_cm(self, f_Hz=F_HZ, R_load=R_LOAD):
        omega = 2.0 * np.pi * f_Hz
        Zs = [sheet_surface_impedance(f_Hz, s, self.t_g, self.two_sided) for s in self.panel_sigs]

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
                if stype == 'continuous':
                    Zs_use = 0.5 * (Zs[self.node_panel[m]] + Zs[self.node_panel[m + 1]])
                    Z = 1j * omega * self.L_all.copy()
                    Z[4:, 4:] += (Zs_use / self.w_g) * np.eye(self.ng)
                    Y = 1j * omega * self.C_all
                    Y_sec = terminal_admittance_mtl(Z, Y, dx)
                    ids = np.r_[w_ids(m), g_ids(m), w_ids(m + 1), g_ids(m + 1)]
                    Y_glob[np.ix_(ids, ids)] += Y_sec
                    span_records.append((m, 'all', np.arange(self.ng), ids, Y_sec))
                else:
                    Zs_B = sheet_surface_impedance(f_Hz, sigB, self.t_g, self.two_sided)
                    bidx, L_b, C_b = self._get_bridge_lc(stype)
                    nb = len(bidx)
                    Z = 1j * omega * L_b.copy()
                    Z[4:, 4:] += (Zs_B / self.w_g) * np.eye(nb)
                    Y = 1j * omega * C_b
                    Y_sec = terminal_admittance_mtl(Z, Y, dx)
                    ids = np.r_[w_ids(m), g_ids(m)[bidx], w_ids(m + 1), g_ids(m + 1)[bidx]]
                    Y_glob[np.ix_(ids, ids)] += Y_sec
                    span_records.append((m, 'bridge', bidx, ids, Y_sec))
            elif node_has_wires[m] and node_has_wires[m + 1]:
                p = self.node_panel[m]
                Z = 1j * omega * self.L_all.copy()
                Z[4:, 4:] += (Zs[p] / self.w_g) * np.eye(self.ng)
                Y = 1j * omega * self.C_all
                Y_sec = terminal_admittance_mtl(Z, Y, dx)
                ids = np.r_[w_ids(m), g_ids(m), w_ids(m + 1), g_ids(m + 1)]
                Y_glob[np.ix_(ids, ids)] += Y_sec
                span_records.append((m, 'all', np.arange(self.ng), ids, Y_sec))
            else:
                p = self.node_panel[m]
                Z = 1j * omega * self.L_gnd.copy()
                Z += (Zs[p] / self.w_g) * np.eye(self.ng)
                Y = 1j * omega * self.C_gnd
                Y_sec = terminal_admittance_mtl(Z, Y, dx)
                ids = np.r_[g_ids(m), g_ids(m + 1)]
                Y_glob[np.ix_(ids, ids)] += Y_sec
                span_records.append((m, 'gnd', np.arange(self.ng), ids, Y_sec))

        n_y = self.n_nodes * (self.ng - 1)
        Z_int_diag = np.empty(n_y, dtype=complex)
        A_y = np.zeros((n_y, n_tot), dtype=float)
        row = 0
        for m in range(self.n_nodes):
            p = self.node_panel[m]
            z_branch = Zs[p] * (self.w_g / self.dx_eff[m])
            gid = g_ids(m)
            for k in range(self.ng - 1):
                Z_int_diag[row] = z_branch
                A_y[row, gid[k]] = -1.0
                A_y[row, gid[k + 1]] = +1.0
                row += 1
        Z_y_mat = np.diag(Z_int_diag) + 1j * omega * self.Ly
        Y_trans = A_y.T @ linalg.solve(Z_y_mat, A_y)
        Y_glob += 0.5 * (Y_trans + Y_trans.T)

        Z_arm = R_load + 1j * omega * self.L_arm
        Y_arm = 1.0 / Z_arm
        Y_gnd_half = 0.5 / (1j * omega * self.L_gnd_lead)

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

        e = np.array([0.5, 0.5, 0, 0, 0, 0, 0, 0], dtype=complex)
        rhs = np.zeros(n_tot, dtype=complex)
        for p, n_node, w_node in port_meta:
            if e[p] != 0.0:
                rhs[w_node] += e[p] * Y_arm
                rhs[n_node] -= e[p] * Y_arm
        V = linalg.lu_solve(lu, rhs / scale) / scale

        ip = np.zeros(8, dtype=complex)
        for p, n_node, w_node in port_meta:
            ip[p] = (e[p] + V[n_node] - V[w_node]) * Y_arm
        vp = e - R_LOAD * ip
        vc = 0.5 * (vp[0] + vp[1])
        Zin = vc / (ip[0] + ip[1])
        v_next = 0.5 * (vp[4] + vp[5])
        v_fext = 0.5 * (vp[6] + vp[7])
        v_thr = 0.5 * (vp[2] + vp[3])

        # Exact span currents (A) on ground strips: I_x[m, k] positive in +x direction
        Ix = np.zeros((self.n_nodes - 1, self.ng), dtype=complex)
        for m, stype, bidx, ids, Y_sec in span_records:
            I_port = Y_sec @ V[ids]
            n_half = len(ids) // 2
            I_avg = 0.5 * (I_port[:n_half] - I_port[n_half:])
            if stype == 'gnd':
                Ix[m, :] = I_avg
            else:
                Ix[m, bidx] = I_avg[4:]

        # Exact transverse branch currents (A) flowing in +y direction (from strip k to k+1)!
        # Note: A_y[row] = -V[k] + V[k+1], so I_y_branch = Z_y^-1 (V[k+1] - V[k]) flows from k+1 -> k (-y),
        # hence +y current is -I_y_branch!
        Iy_pos_y = (-linalg.solve(Z_y_mat, A_y @ V)).reshape(self.n_nodes, self.ng - 1)

        return dict(
            ip=ip, vp=vp, vc=vc, Zin=Zin,
            v_next=v_next, v_fext=v_fext, v_thr=v_thr,
            NEXT_c=v_next / vc, FEXT_c=v_fext / vc, through_c=v_thr / vc,
            Ix=Ix, Iy_pos_y=Iy_pos_y,
        )


def integrate_feko_bank_Iy(xx, yy, Jy, x0, x1):
    """Integrate Jy(x, y) dx over exact [x0, x1] (m), returning I_y on y-interfaces between strips."""
    # Exact overlap of each FEKO x-cell [xx[i], xx[i+1]] with [x0, x1]
    ov = np.maximum(0.0, np.minimum(xx[1:], x1) - np.maximum(xx[:-1], x0))
    # Jy has shape (nx, ny) on strip centers; map to 47 strip interfaces by averaging adjacent strips
    Jy_int = np.nansum(Jy * ov[:, None], axis=0)  # shape (48,)
    return 0.5 * (Jy_int[:-1] + Jy_int[1:])


def integrate_tc_bank_Iy(mod, Iy_pos_y, x0, x1):
    """Integrate TC-DG-MTL transverse current over exact [x0, x1] (m) using exact tributary overlap."""
    # Each node m owns tributary interval [x_lo[m], x_hi[m]] with total transverse current Iy_pos_y[m, :]
    ov = np.maximum(0.0, np.minimum(mod.x_hi, x1) - np.maximum(mod.x_lo, x0))
    frac = ov / mod.dx_eff
    return np.sum(Iy_pos_y * frac[:, None], axis=0)  # shape (47,)


def main():
    # Load independent 8-port SP FEKO reference at 100 MHz
    sp_ref = {}
    with (CAMP / 'feko_1p5mm_responses.csv').open() as h:
        for r in csv.DictReader(h):
            if r['level'] == 'M1' and r['mode'] == 'CM' and abs(float(r['f_Hz']) - F_HZ) < 1.0:
                sp_ref[r['case']] = r

    cases = [
        dict(
            case='AC_edge2',
            title='Case S1 (AC_edge2, Single Edge-Fastened Seam @ x=120 mm)',
            out_file=CAMP / 'AC_edge2_100M_LD50.out',
            topo='center120',
            seams=[(0.119, 0.121, 'edge2', SIG_AL)],
            panel_sigs=[SIG_AL, SIG_CF],
            bridges=[
                ('S1 Top (+40 mm)', 0.119, 0.121, +0.0375, +0.0425),
                ('S1 Bot (-40 mm)', 0.119, 0.121, -0.0425, -0.0375),
            ],
            banks=[
                ('Al bank [109, 119] mm',   0.109, 0.119),
                ('CFRP bank [121, 131] mm', 0.121, 0.131),
            ],
            x_ret_ref=0.060,
        ),
        dict(
            case='ACA_double_stagger',
            title='Case M3 (ACA_double_stagger, Staggered Double Seam @ x=80, 160 mm)',
            out_file=CAMP / 'ACA_double_stagger_100M_LD50.out',
            topo='double_stagger',
            seams=[(0.079, 0.081, 'edge2', SIG_AL), (0.159, 0.161, 'center1', SIG_AL)],
            panel_sigs=[SIG_AL, SIG_CF, SIG_AL],
            bridges=[
                ('Seam1 Top (+40 mm @ 80)',  0.079, 0.081, +0.0375, +0.0425),
                ('Seam1 Bot (-40 mm @ 80)',  0.079, 0.081, -0.0425, -0.0375),
                ('Seam2 Ctr (  0 mm @ 160)', 0.159, 0.161, -0.0025, +0.0025),
            ],
            banks=[
                ('Seam1 Al bank [69, 79] mm',     0.069, 0.079),
                ('Seam1 CFRP bank [81, 91] mm',   0.081, 0.091),
                ('Seam2 CFRP bank [149, 159] mm', 0.149, 0.159),
                ('Seam2 Al bank [161, 171] mm',   0.161, 0.171),
            ],
            x_ret_ref=0.050,
        ),
        dict(
            case='AC_asym3',
            title='Case H3 (AC_asym3, Asymmetric 3-Fastener Seam @ x=120 mm)',
            out_file=CAMP / 'AC_asym3_100M_LD50.out',
            topo='center120',
            seams=[(0.119, 0.121, 'asym3', SIG_AL)],
            panel_sigs=[SIG_AL, SIG_CF],
            bridges=[
                ('B1 Bot (-45 mm)', 0.119, 0.121, -0.0475, -0.0425),
                ('B2 Mid (+10 mm)', 0.119, 0.121, +0.0075, +0.0125),
                ('B3 Top (+45 mm)', 0.119, 0.121, +0.0425, +0.0475),
            ],
            banks=[
                ('Al bank [109, 119] mm',   0.109, 0.119),
                ('CFRP bank [121, 131] mm', 0.121, 0.131),
            ],
            x_ret_ref=0.060,
        ),
        dict(
            case='AC_continuous',
            title='Reference (AC_continuous, No Seam Gap)',
            out_file=CAMP / 'AC_continuous_100M_LD50.out',
            topo='center120',
            seams=[(0.119, 0.121, 'continuous', SIG_AL)],
            panel_sigs=[SIG_AL, SIG_CF],
            bridges=[],
            banks=[
                ('Al bank [109, 119] mm',   0.109, 0.119),
                ('CFRP bank [121, 131] mm', 0.121, 0.131),
            ],
            x_ret_ref=0.060,
        ),
    ]

    for spec in cases:
        print('=' * 96)
        print(spec['title'])
        print('=' * 96)
        p = parse_feko_ld50_out(spec['out_file'])
        print(f"Parsed FEKO LD50: {len(p['tri_x'])} triangles, {len(p['load_I'])} lumped loads")
        if len(p['load_I']) != 8:
            print('  [WARNING] Expected 8 lumped loads in RESULTS FOR LOADS, got', len(p['load_I']))
            continue

        # Check sign alignment between voltage source current (Ports 1,2) and load_I[0,1]
        i1_vs = p['vs_curr'][1]
        i1_ld = p['load_I'][0]
        sgn = +1.0 if abs(i1_ld - i1_vs) < abs(i1_ld + i1_vs) else -1.0
        I_port = sgn * p['load_I']
        e_vec = np.array([0.5, 0.5, 0, 0, 0, 0, 0, 0], dtype=complex)
        # Loaded terminal voltage entering network: v_k = e_k - R_load * I_k
        V_port = e_vec - R_LOAD * I_port
        vc_fk = 0.5 * (V_port[0] + V_port[1])
        Zin_fk = vc_fk / (I_port[0] + I_port[1])
        vn_fk = 0.5 * (V_port[4] + V_port[5])
        vf_fk = 0.5 * (V_port[6] + V_port[7])
        vt_fk = 0.5 * (V_port[2] + V_port[3])
        next_fk = vn_fk / vc_fk
        fext_fk = vf_fk / vc_fk
        thr_fk = vt_fk / vc_fk

        # --- GATE 1: Self-Consistency vs Independent 8-port FEKO SP Benchmark ---
        r = sp_ref[spec['case']]
        vc_sp = complex(float(r['drive_c_real']), float(r['drive_c_imag']))
        Zin_sp = complex(float(r['Zin_real']), float(r['Zin_imag']))
        next_sp = complex(float(r['NEXT_c_real']), float(r['NEXT_c_imag']))
        fext_sp = complex(float(r['FEXT_c_real']), float(r['FEXT_c_imag']))
        thr_sp = complex(float(r['through_c_real']), float(r['through_c_imag']))

        print('\n[GATE 1] FEKO LD50 (LZ=50) vs Independent 8-Port FEKO SP Benchmark:')
        for lbl, z1, z2 in [
            ('V_drv_CM',  vc_fk,   vc_sp),
            ('Z_in_CM',   Zin_fk,  Zin_sp),
            ('NEXT_c',    next_fk, next_sp),
            ('FEXT_c',    fext_fk, fext_sp),
            ('through_c', thr_fk,  thr_sp),
        ]:
            print(f"  {lbl:9s}: LD50 = {dB(z1):+8.4f} dB ({deg(z1):+7.3f} deg) | "
                  f"SP = {dB(z2):+8.4f} dB ({deg(z2):+7.3f} deg) | "
                  f"diff = {abs(dB(z1)-dB(z2)):.5f} dB, {abs(wrap_deg(deg(z1)-deg(z2))):.4f} deg")

        # --- Solve TC-DG-MTL (both SK3 one-sided two_sided=False and old two_sided=True) ---
        mod_sk3 = UnifiedTCDG(spec['seams'], spec['panel_sigs'], two_sided=False)
        res_sk3 = mod_sk3.solve_cm(F_HZ, R_LOAD)
        mod_sk3.two_sided = True
        res_old = mod_sk3.solve_cm(F_HZ, R_LOAD)
        mod_sk3.two_sided = False
        mod_old = mod_sk3

        # --- GATE 2: UN-NORMALIZED Complex Port Voltages & Crosstalk ---
        print('\n[GATE 2] UN-NORMALIZED Complex Port Voltages & Crosstalk (e = [0.5, 0.5, 0..0] V, all 50 Ohm):')
        for lbl, z_fk, z_sk3, z_old, unit, scale in [
            ('V_drv_CM',  vc_fk,   res_sk3['vc'],     res_old['vc'],     'mV', 1e3),
            ('V_NEXT_CM', vn_fk,   res_sk3['v_next'], res_old['v_next'], 'mV', 1e3),
            ('V_FEXT_CM', vf_fk,   res_sk3['v_fext'], res_old['v_fext'], 'mV', 1e3),
            ('V_THR_CM',  vt_fk,   res_sk3['v_thr'],  res_old['v_thr'],  'mV', 1e3),
            ('Z_in_CM',   Zin_fk,  res_sk3['Zin'],    res_old['Zin'],    'Ohm', 1.0),
        ]:
            e_sk3 = 100.0 * abs(z_sk3 - z_fk) / abs(z_fk)
            e_old = 100.0 * abs(z_old - z_fk) / abs(z_fk)
            print(f"  {lbl:9s}: FEKO={abs(z_fk)*scale:7.3f} {unit} ({deg(z_fk):+7.2f} deg) | "
                  f"TC(SK3)={abs(z_sk3)*scale:7.3f} ({deg(z_sk3):+7.2f} deg, |dz/z|={e_sk3:5.2f}%, dB={dB(z_sk3)-dB(z_fk):+5.2f}) | "
                  f"TC(old)={abs(z_old)*scale:7.3f} ({deg(z_old):+7.2f} deg, |dz/z|={e_old:5.2f}%, dB={dB(z_old)-dB(z_fk):+5.2f})")
        for lbl, z_fk, z_sk3, z_old in [
            ('NEXT_c', next_fk, res_sk3['NEXT_c'], res_old['NEXT_c']),
            ('FEXT_c', fext_fk, res_sk3['FEXT_c'], res_old['FEXT_c']),
        ]:
            print(f"  {lbl:9s}: FEKO={dB(z_fk):+7.3f} dB ({deg(z_fk):+7.2f} deg) | "
                  f"TC(SK3)={dB(z_sk3):+7.3f} dB ({deg(z_sk3):+7.2f} deg, err={dB(z_sk3)-dB(z_fk):+5.2f} dB, {wrap_deg(deg(z_sk3)-deg(z_fk)):+5.2f} deg) | "
                  f"TC(old)={dB(z_old):+7.3f} dB ({deg(z_old):+7.2f} deg, err={dB(z_old)-dB(z_fk):+5.2f} dB, {wrap_deg(deg(z_old)-deg(z_fk)):+5.2f} deg)")

        # --- GATE 3: UN-NORMALIZED Complex Fastener Bridge Currents & Total Return Current ---
        xx, yy, Jx_fk, Jy_fk, _ = bin_feko_quads(p, spec['topo'])
        x_mid_fk = 0.5 * (xx[:-1] + xx[1:])
        y_mid_fk = 0.5 * (yy[:-1] + yy[1:])
        dy_fk = yy[1:] - yy[:-1]

        ix_ref_fk = int(np.argmin(np.abs(x_mid_fk - spec['x_ret_ref'])))
        I_ret_fk = np.nansum(Jx_fk[ix_ref_fk, :] * dy_fk)
        x_mid_tc = 0.5 * (mod_sk3.x_nodes[:-1] + mod_sk3.x_nodes[1:])
        ix_ref_tc = int(np.argmin(np.abs(x_mid_tc - spec['x_ret_ref'])))
        I_ret_sk3 = np.sum(res_sk3['Ix'][ix_ref_tc, :])
        I_ret_old = np.sum(res_old['Ix'][ix_ref_tc, :])

        # Check sign convention of return current (plate flows in -x while drive flows in +x)
        print(f"\n[GATE 3] UN-NORMALIZED Plate Return Current @ x~{spec['x_ret_ref']*1e3:.0f} mm & Every Fastener Bridge Current:")
        print(f"  Total I_ret(x={x_mid_fk[ix_ref_fk]*1e3:.1f}mm): "
              f"FEKO={abs(I_ret_fk)*1e3:7.3f} mA ({deg(I_ret_fk):+7.2f} deg) | "
              f"TC(SK3)={abs(I_ret_sk3)*1e3:7.3f} mA ({deg(I_ret_sk3):+7.2f} deg, mag={100*(abs(I_ret_sk3)-abs(I_ret_fk))/abs(I_ret_fk):+5.2f}%, |dI/I|={100*abs(I_ret_sk3-I_ret_fk)/abs(I_ret_fk):5.2f}%) | "
              f"TC(old)={abs(I_ret_old)*1e3:7.3f} mA ({deg(I_ret_old):+7.2f} deg, mag={100*(abs(I_ret_old)-abs(I_ret_fk))/abs(I_ret_fk):+5.2f}%)")
        print(f"  Check KCL vs Wire CM I_drive = I1+I2: "
              f"FEKO |I1+I2|={abs(I_port[0]+I_port[1])*1e3:7.3f} mA ({deg(I_port[0]+I_port[1]):+7.2f} deg), "
              f"TC(SK3) |I1+I2|={abs(res_sk3['ip'][0]+res_sk3['ip'][1])*1e3:7.3f} mA ({deg(res_sk3['ip'][0]+res_sk3['ip'][1]):+7.2f} deg)")

        for bname, xL, xR, ylo, yhi in spec['bridges']:
            xm_in = (x_mid_fk > xL) & (x_mid_fk < xR)
            ym_fk = (y_mid_fk > ylo) & (y_mid_fk < yhi)
            dx_in = (xx[1:] - xx[:-1])[xm_in]
            # Length-weighted average across all x-columns spanning [xL, xR], integrated over y in [ylo, yhi]
            Jx_avg_b = np.sum(Jx_fk[np.ix_(xm_in, ym_fk)] * dx_in[:, None], axis=0) / np.sum(dx_in)
            Ib_fk = np.nansum(Jx_avg_b * dy_fk[ym_fk])

            ix_b_tc = int(np.argmin(np.abs(x_mid_tc - 0.5 * (xL + xR))))
            ym_tc = (mod_sk3.strip_y > ylo) & (mod_sk3.strip_y < yhi)
            Ib_sk3 = np.sum(res_sk3['Ix'][ix_b_tc, ym_tc])
            Ib_old = np.sum(res_old['Ix'][ix_b_tc, ym_tc])

            m_err_sk3 = 100.0 * (abs(Ib_sk3) - abs(Ib_fk)) / abs(Ib_fk)
            p_err_sk3 = wrap_deg(deg(Ib_sk3) - deg(Ib_fk))
            c_err_sk3 = 100.0 * abs(Ib_sk3 - Ib_fk) / abs(Ib_fk)
            m_err_old = 100.0 * (abs(Ib_old) - abs(Ib_fk)) / abs(Ib_fk)
            p_err_old = wrap_deg(deg(Ib_old) - deg(Ib_fk))
            c_err_old = 100.0 * abs(Ib_old - Ib_fk) / abs(Ib_fk)

            # Also fraction of local total return current I_ret
            frac_fk = abs(Ib_fk / I_ret_fk)
            frac_sk3 = abs(Ib_sk3 / I_ret_sk3)
            print(f"  Bridge {bname:25s}:")
            print(f"    ABS: FEKO={abs(Ib_fk)*1e3:7.3f} mA ({deg(Ib_fk):+7.2f} deg) | "
                  f"TC(SK3)={abs(Ib_sk3)*1e3:7.3f} mA ({deg(Ib_sk3):+7.2f} deg) "
                  f"[mag={m_err_sk3:+5.2f}%, ph={p_err_sk3:+5.2f} deg, cplx={c_err_sk3:5.2f}%]")
            print(f"         TC(old)={abs(Ib_old)*1e3:7.3f} mA ({deg(Ib_old):+7.2f} deg) "
                  f"[mag={m_err_old:+5.2f}%, ph={p_err_old:+5.2f} deg, cplx={c_err_old:5.2f}%] | "
                  f"Share |Ib/Iret|: FEKO={frac_fk:.3f}, TC(SK3)={frac_sk3:.3f} ({100*(frac_sk3-frac_fk)/frac_fk:+.2f}%)")

        # --- GATE 4: UN-NORMALIZED Complex Transverse Bank Currents I_y(y) ---
        print('\n[GATE 4] UN-NORMALIZED Complex Transverse Bank Currents I_y(y) across identical 10-mm banks:')
        for bk_name, x0, x1 in spec['banks']:
            Iy_fk = integrate_feko_bank_Iy(xx, yy, Jy_fk, x0, x1)
            Iy_sk3 = integrate_tc_bank_Iy(mod_sk3, res_sk3['Iy_pos_y'], x0, x1)
            Iy_old = integrate_tc_bank_Iy(mod_old, res_old['Iy_pos_y'], x0, x1)

            l2_sk3 = 100.0 * np.linalg.norm(Iy_sk3 - Iy_fk) / np.linalg.norm(Iy_fk)
            l2_old = 100.0 * np.linalg.norm(Iy_old - Iy_fk) / np.linalg.norm(Iy_fk)
            pk_fk = np.max(np.abs(Iy_fk))
            pk_sk3 = np.max(np.abs(Iy_sk3))
            pk_old = np.max(np.abs(Iy_old))
            # Complex correlation |<a, b>| / (||a|| ||b||) and real signed correlation
            corr_sk3 = np.abs(np.vdot(Iy_fk, Iy_sk3)) / (np.linalg.norm(Iy_fk) * np.linalg.norm(Iy_sk3))
            mag_corr_sk3 = float(np.corrcoef(np.abs(Iy_fk), np.abs(Iy_sk3))[0, 1])
            print(f"  {bk_name:30s}: peak FEKO={pk_fk*1e3:6.3f} mA, TC(SK3)={pk_sk3*1e3:6.3f} mA ({100*(pk_sk3-pk_fk)/pk_fk:+5.2f}%), "
                  f"cplx L2={l2_sk3:5.2f}% (old={l2_old:5.2f}%), |r_cplx|={corr_sk3:.4f}, r_|Iy|={mag_corr_sk3:.4f}")
        print()


if __name__ == '__main__':
    main()
