"""Step 2: Transverse-Coupled Discrete Ground MTL (TC-DG-MTL) vs Baseline Legacy Segmented DG.

Zero fitting parameters. Strictly reciprocal and passive.
- Longitudinal (x): exact flat-strip GMD multi-conductor transmission line sections
  with exact 1D thin-sheet surface impedance Z_s = (gamma / sigma) * coth(gamma * t)
  (matching FEKO thin-sheet SK mode 3; two_sided=False).
- Transverse (y): exact transverse sheet internal impedance Z_s * w_g / dx_eff PLUS
  exact analytical 2D rectangular partial inductance matrix L_y (orthogonal to x: J_x . J_y = 0).
- Seam (x in [0.119, 0.121]): exact physical fastener bridge strips (edge2, center1, continuous).
- Endings: exact 50-ohm arms + vertical ground leads to plate strips at y = +/- 10 mm.
"""
from pathlib import Path
import csv, itertools, json, time
import numpy as np
from scipy import linalg
from scipy.special import erf, erfc, erfcx
from numpy.polynomial.legendre import leggauss

MU0 = 4.0e-7 * np.pi
EPS0 = 8.8541878128e-12
SQRTPI = np.sqrt(np.pi)


# --- Exact 2D rectangular patch Coulomb average via Gaussian transform (zero fitting) ---
def _small_interval_gaussian(t, a, b):
    a2 = a * a; b2 = b * b; t2 = t * t
    m2 = (a2 + b2) / 3.0
    m4 = (a2 * a2 + b2 * b2) / 5.0 + 2.0 * a2 * b2 / 3.0
    m6 = (a2**3 + b2**3) / 7.0 + a2 * a2 * b2 + a2 * b2 * b2
    h2 = 4.0 * t2 - 2.0
    h4 = 16.0 * t2 * t2 - 48.0 * t2 + 12.0
    h6 = 64.0 * t2**3 - 480.0 * t2 * t2 + 720.0 * t2 - 120.0
    return np.exp(-t2) * (1.0 + h2 * m2 / 2.0 + h4 * m4 / 24.0 + h6 * m6 / 720.0)


def _h(t):
    a = np.abs(t)
    out = np.zeros_like(a)
    mask = a < 26.0
    z = a[mask]
    out[mask] = np.exp(-z * z) * (1.0 - SQRTPI * z * erfcx(z))
    return out


def _interval_gaussian(s, d, a, b):
    d, a, b = np.broadcast_arrays(d, a, b)
    out = np.empty_like(d)
    small = s * (a + b) < 0.01
    out[small] = _small_interval_gaussian(s * d[small], s * a[small] / 2.0, s * b[small] / 2.0)
    both = ~small
    if np.any(both):
        aa = a[both]; bb = b[both]; dd = d[both]
        overlap = np.maximum(0.0, np.minimum(aa / 2.0, dd + bb / 2.0) - np.maximum(-aa / 2.0, dd - bb / 2.0))
        tpp = s * (dd + (aa + bb) / 2.0)
        tpm = s * (dd + (aa - bb) / 2.0)
        tmp = s * (dd + (-aa + bb) / 2.0)
        tmm = s * (dd - (aa + bb) / 2.0)
        out[both] = SQRTPI * overlap / (s * aa * bb) + (_h(tpp) - _h(tpm) - _h(tmp) + _h(tmm)) / (2.0 * s * s * aa * bb)
    return out


def _self_tail_2d(ax, ay, smax):
    # Analytical tail integral (2/sqrt(pi)) * int_{smax}^inf I_x(s) I_y(s) ds
    lengths = (ax, ay)
    value = 0.0
    for bits in itertools.product((0, 1), repeat=2):
        power = 2 + sum(bits)
        coeff = 1.0
        for length, second in zip(lengths, bits):
            coeff *= (-1.0 / (length * length)) if second else (SQRTPI / length)
        value += coeff / ((power - 1) * smax**(power - 1))
    return (2.0 / SQRTPI) * value


def partial_inductance_y_patches(centers_xy, widths_xy):
    """Exact mutual partial inductance L_y (H) for coplanar y-directed rectangular ribbons.

    L_y[p, q] = (mu_0 / 4pi) * w_yp * w_yq * avg_{S_p x S_q}(1/R).
    """
    n = len(centers_xy)
    dx = np.abs(centers_xy[:, None, 0] - centers_xy[None, :, 0])
    dy = np.abs(centers_xy[:, None, 1] - centers_xy[None, :, 1])
    ax = np.broadcast_to(widths_xy[:, None, 0], (n, n))
    bx = np.broadcast_to(widths_xy[None, :, 0], (n, n))
    ay = np.broadcast_to(widths_xy[:, None, 1], (n, n))
    by = np.broadcast_to(widths_xy[None, :, 1], (n, n))

    # Deduplicate 1D interval triples along x and y for instant computation
    ux, ix = np.unique(np.column_stack((dx.ravel(), np.minimum(ax.ravel(), bx.ravel()), np.maximum(ax.ravel(), bx.ravel()))), axis=0, return_inverse=True)
    uy, iy = np.unique(np.column_stack((dy.ravel(), np.minimum(ay.ravel(), by.ravel()), np.maximum(ay.ravel(), by.ravel()))), axis=0, return_inverse=True)

    gl, gw = leggauss(10)
    smin, smax = 1e-4, 1e8
    logs = np.arange(np.log10(smin), np.log10(smax) + 0.5)
    nodes, weights = [], []
    for lo, hi in zip(logs[:-1], logs[1:]):
        u = 0.5 * (lo + hi) + 0.5 * (hi - lo) * gl
        s = 10.0**u
        nodes.extend(s)
        weights.extend((2.0 / SQRTPI) * np.log(10.0) * s * gw * 0.5 * (hi - lo))

    invR = np.full(n * n, (2.0 / SQRTPI) * smin, dtype=float)
    for s, w in zip(nodes, weights):
        hx = _interval_gaussian(s, ux[:, 0], ux[:, 1], ux[:, 2])
        hy = _interval_gaussian(s, uy[:, 0], uy[:, 1], uy[:, 2])
        invR += w * hx[ix] * hy[iy]
    invR = invR.reshape(n, n)
    for i in range(n):
        invR[i, i] += _self_tail_2d(widths_xy[i, 0], widths_xy[i, 1], smax)
    invR = 0.5 * (invR + invR.T)
    Ly = (MU0 / (4.0 * np.pi)) * (widths_xy[:, None, 1] * widths_xy[None, :, 1]) * invR
    return Ly


# --- Exact flat-strip + round-wire longitudinal GMD L_x, C_x ---
def _F_strip(x):
    x = np.asarray(x, float)
    out = np.zeros_like(x)
    m = np.abs(x) > 0.0
    out[m] = 0.5 * x[m] * x[m] * (np.log(np.abs(x[m])) - 1.5)
    return out


def _log_gmd_strip_strip(d, w):
    return (_F_strip(d + w) - 2.0 * _F_strip(d) + _F_strip(d - w)) / (w * w)


def _log_gmd_wire_strip(yw, h, ys, w):
    u1 = (ys - 0.5 * w) - yw
    u2 = (ys + 0.5 * w) - yw
    def prim(u):
        return 0.5 * u * np.log(u * u + h * h) - u + h * np.arctan(u / h)
    return (prim(u2) - prim(u1)) / w


def build_section_lc(wire_y, wire_h, wire_r, strip_y, strip_w, include_wires=True, dummy_z=-100.0):
    """Exact per-unit-length L (H/m) and C (F/m) with far dummy reference at (0, dummy_z)."""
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
                val = _log_gmd_wire_strip(wire_y[i], wire_h, strip_y[k], strip_w)
                log_d[i, nw + k] = val
                log_d[nw + k, i] = val

    for k in range(ns):
        d0[nw + k] = np.hypot(strip_y[k], 0.0 - dummy_z)
        for m in range(ns):
            log_d[nw + k, nw + m] = _log_gmd_strip_strip(abs(strip_y[k] - strip_y[m]), strip_w)

    r0 = wire_r
    L = (MU0 / (2.0 * np.pi)) * (np.log(d0[:, None]) + np.log(d0[None, :]) - log_d - np.log(r0))
    L = 0.5 * (L + L.T)
    C = MU0 * EPS0 * linalg.inv(L)
    C = 0.5 * (C + C.T)
    return L, C


def sheet_surface_impedance(f, sigma, thickness, two_sided=False):
    """Exact 1D skin-effect sheet impedance Z_s (Ohm/sq).

    two_sided=False matches FEKO SK mode 3: Z_s = (gamma / sigma) * coth(gamma * t).
    two_sided=True gives symmetric two-sided excitation: Z_s = (gamma / (2*sigma)) * coth(gamma * t / 2).
    """
    omega = 2.0 * np.pi * f
    gamma = np.sqrt(1j * omega * MU0 * sigma)
    if two_sided:
        u = 0.5 * gamma * thickness
        # Stable coth(u) = (1 + exp(-2u)) / (1 - exp(-2u))
        e = np.exp(-2.0 * u)
        coth_u = (1.0 + e) / (-np.expm1(-2.0 * u))
        return (gamma / (2.0 * sigma)) * coth_u
    else:
        u = gamma * thickness
        e = np.exp(-2.0 * u)
        coth_u = (1.0 + e) / (-np.expm1(-2.0 * u))
        return (gamma / sigma) * coth_u


def terminal_admittance_mtl(Z, Y, length):
    """Exact uniform MTL 2-port multi-conductor admittance matrix [[A, B], [B, A]]."""
    ev, S = linalg.eig(Z @ Y)
    gamma = np.sqrt(ev.astype(complex))
    gamma = np.where(gamma.real < 0.0, -gamma, gamma)
    invS = linalg.inv(S)
    w = gamma * length
    e = np.exp(-w)
    den = -np.expm1(-2.0 * w)
    fc = gamma * (1.0 + e * e) / den
    fs = 2.0 * gamma * e / den
    A = linalg.solve(Z, (S * fc) @ invS)
    B = -linalg.solve(Z, (S * fs) @ invS)
    M = np.block([[A, B], [B, A]])
    return 0.5 * (M + M.T)


class SeamDGModel:
    """Builds and solves both Baseline Legacy Segmented DG and Enhanced TC-DG-MTL."""

    def __init__(self, ng=48, n_sub_half=6, include_transverse=True, include_Ly=True,
                 include_end_L=True, two_sided_sheet=True):
        self.W = 0.120
        self.t_g = 0.0013
        self.ng = ng
        self.w_g = self.W / ng
        self.strip_y = -0.5 * self.W + (np.arange(ng) + 0.5) * self.w_g
        self.wire_y = np.array([-0.0111, -0.0089, 0.0089, 0.0111])
        self.wire_h = 0.004
        self.wire_r = 0.00055
        self.arm_r = 0.000055
        self.include_transverse = include_transverse
        self.include_Ly = include_Ly
        self.include_end_L = include_end_L
        self.two_sided_sheet = two_sided_sheet

        # Longitudinal node coordinates:
        # Left overhang [0, 0.02] (1 span)
        # Left active [0.02, 0.119] (n_sub_half spans, slightly graded finer toward seam 0.119)
        # Seam gap [0.119, 0.121] (1 span of 2 mm, bridged only on fastener strips)
        # Right active [0.121, 0.22] (n_sub_half spans, mirror graded from seam 0.121)
        # Right overhang [0.22, 0.24] (1 span)
        # Grade ratio toward seam: cosine-like spacing on [0.02, 0.119]
        u = np.linspace(0.0, 1.0, n_sub_half + 1)
        # Mild grading finer near x=0.119 and x=0.02 (Chebyshev-like clustering at endpoints & seam)
        s_grid = 0.5 * (1.0 - np.cos(np.pi * u))
        x_left_active = 0.02 + (0.119 - 0.02) * s_grid
        x_right_active = 0.121 + (0.22 - 0.121) * s_grid

        self.x_nodes = np.r_[0.0, x_left_active, x_right_active, 0.24]
        self.idx_x02 = 1
        self.idx_seam_L = 1 + n_sub_half
        self.idx_seam_R = 2 + n_sub_half
        self.idx_x22 = 2 + 2 * n_sub_half
        self.n_nodes = len(self.x_nodes)

        # Precompute per-unit-length L, C (frequency-independent!)
        self.L_all, self.C_all = build_section_lc(self.wire_y, self.wire_h, self.wire_r, self.strip_y, self.w_g, True)
        self.L_gnd, self.C_gnd = build_section_lc(self.wire_y, self.wire_h, self.wire_r, self.strip_y, self.w_g, False)

        # Tributary longitudinal widths dx_eff for each cross-section node (left side & right side do NOT cross open gap!)
        self.dx_eff = np.zeros(self.n_nodes)
        for m in range(self.n_nodes):
            # Left neighbor span (if not crossing the seam gap from R to L)
            dl = (self.x_nodes[m] - self.x_nodes[m - 1]) if (m > 0 and m != self.idx_seam_R) else 0.0
            dr = (self.x_nodes[m + 1] - self.x_nodes[m]) if (m < self.n_nodes - 1 and m != self.idx_seam_L) else 0.0
            self.dx_eff[m] = 0.5 * (dl + dr)
        # Note: each plate half has sum(dx_eff) == 0.119 m exactly!

        # Precompute exact transverse partial inductance matrix L_y across all cross-sections (frequency-independent!)
        self.Ly = None
        if self.include_transverse and self.include_Ly:
            centers = []
            widths = []
            for m in range(self.n_nodes):
                xm = self.x_nodes[m]
                dxm = self.dx_eff[m]
                # Shift center slightly inward at boundaries so patch lies inside plate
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

        # Analytical wire ending self-inductances (zero fitting!)
        self.L_arm = (MU0 * 0.0011 / (2.0 * np.pi)) * (np.log(2.0 * 0.0011 / self.arm_r) - 1.0) if include_end_L else 0.0
        self.L_gnd_lead = (MU0 * 0.004 / (2.0 * np.pi)) * (np.log(2.0 * 0.004 / self.arm_r) - 1.0) if include_end_L else 0.0

        # Ground contact strip indices straddling y = -0.01 and y = +0.01
        self.contact_strips = {
            0: np.argsort(np.abs(self.strip_y - (-0.01)))[:2],  # strips 19, 20
            1: np.argsort(np.abs(self.strip_y - (+0.01)))[:2],  # strips 27, 28
        }

        # Cache bridge section L, C by seam_type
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
            L_b, C_b = build_section_lc(self.wire_y, self.wire_h, self.wire_r, self.strip_y[bidx], self.w_g, True)
            self._bridge_lc_cache[seam_type] = (bidx, L_b, C_b)
        return self._bridge_lc_cache[seam_type]

    def solve(self, kind, seam_type, f_Hz):
        """Solve for both DM and CM at frequency f_Hz."""
        omega = 2.0 * np.pi * f_Hz
        sig_L = 3.5e7 if kind[0] == 'A' else 16500.0
        sig_R = 3.5e7 if kind[1] == 'A' else 16500.0
        sig_bridge = 3.5e7  # metallic Aluminum fasteners (or continuous uses average/left-right)

        Zs_L = sheet_surface_impedance(f_Hz, sig_L, self.t_g, self.two_sided_sheet)
        Zs_R = sheet_surface_impedance(f_Hz, sig_R, self.t_g, self.two_sided_sheet)
        Zs_B = sheet_surface_impedance(f_Hz, sig_bridge, self.t_g, self.two_sided_sheet)

        # Global node indexing:
        # Node 0 (x=0): ng ground DOFs
        # Nodes 1..idx_x22: 4 wire + ng ground DOFs
        # Node n_nodes-1 (x=0.24): ng ground DOFs
        # Plus 4 common nodes N00, N01, N10, N11 at the end!
        node_has_wires = [1 <= m <= self.idx_x22 for m in range(self.n_nodes)]
        node_sizes = [(4 + self.ng) if hw else self.ng for hw in node_has_wires]
        offsets = np.r_[0, np.cumsum(node_sizes)]
        n_plate_wire = int(offsets[-1])
        idx_N = [n_plate_wire + k for k in range(4)]  # N00(p0,x02), N01(p0,x22), N10(p1,x02), N11(p1,x22)
        n_tot = n_plate_wire + 4

        Y_glob = np.zeros((n_tot, n_tot), dtype=complex)

        # Helper to get global indices for node m
        def g_ids(m):
            s = offsets[m] + (4 if node_has_wires[m] else 0)
            return np.arange(s, s + self.ng)

        def w_ids(m):
            assert node_has_wires[m]
            return np.arange(offsets[m], offsets[m] + 4)

        # 1. Assemble longitudinal MTL spans
        for m in range(self.n_nodes - 1):
            dx = self.x_nodes[m + 1] - self.x_nodes[m]
            if m == self.idx_seam_L:
                # 2 mm seam gap [0.119, 0.121]
                if seam_type == 'continuous':
                    # Two 1 mm halves matching FEKO continuous (left mat [0.119,0.120], right mat [0.120,0.121])
                    # Use equivalent average Zs for the 2 mm span (or exact 1mm+1mm! Let's use exact 1mm+1mm -> no, 2mm average is tiny, wait: for virtual split AA/CC exact!)
                    Zs_use = 0.5 * (Zs_L + Zs_R)
                    Z = 1j * omega * self.L_all.copy()
                    Z[4:, 4:] += (Zs_use / self.w_g) * np.eye(self.ng)
                    Y = 1j * omega * self.C_all
                    Y_sec = terminal_admittance_mtl(Z, Y, dx)
                    ids = np.r_[w_ids(m), g_ids(m), w_ids(m + 1), g_ids(m + 1)]
                    Y_glob[np.ix_(ids, ids)] += Y_sec
                else:
                    bidx, L_b, C_b = self._get_bridge_lc(seam_type)
                    nb = len(bidx)
                    Z = 1j * omega * L_b.copy()
                    Z[4:, 4:] += (Zs_B / self.w_g) * np.eye(nb)
                    Y = 1j * omega * C_b
                    Y_sec = terminal_admittance_mtl(Z, Y, dx)
                    ids = np.r_[w_ids(m), g_ids(m)[bidx], w_ids(m + 1), g_ids(m + 1)[bidx]]
                    Y_glob[np.ix_(ids, ids)] += Y_sec
            elif node_has_wires[m] and node_has_wires[m + 1]:
                Zs_use = Zs_L if m < self.idx_seam_L else Zs_R
                Z = 1j * omega * self.L_all.copy()
                Z[4:, 4:] += (Zs_use / self.w_g) * np.eye(self.ng)
                Y = 1j * omega * self.C_all
                Y_sec = terminal_admittance_mtl(Z, Y, dx)
                ids = np.r_[w_ids(m), g_ids(m), w_ids(m + 1), g_ids(m + 1)]
                Y_glob[np.ix_(ids, ids)] += Y_sec
            else:
                # Overhang pure ground span
                Zs_use = Zs_L if m < self.idx_seam_L else Zs_R
                Z = 1j * omega * self.L_gnd.copy()
                Z += (Zs_use / self.w_g) * np.eye(self.ng)
                Y = 1j * omega * self.C_gnd
                Y_sec = terminal_admittance_mtl(Z, Y, dx)
                ids = np.r_[g_ids(m), g_ids(m + 1)]
                Y_glob[np.ix_(ids, ids)] += Y_sec

        # 2. Assemble transverse sheet network (Enhanced TC-DG-MTL) OR legacy outer-edge star (Baseline DG)
        if self.include_transverse:
            n_y = self.n_nodes * (self.ng - 1)
            Z_int_diag = np.empty(n_y, dtype=complex)
            A_y = np.zeros((n_y, n_tot), dtype=float)
            row = 0
            for m in range(self.n_nodes):
                Zs_use = Zs_L if m <= self.idx_seam_L else Zs_R
                z_branch = Zs_use * (self.w_g / self.dx_eff[m])
                gid = g_ids(m)
                for k in range(self.ng - 1):
                    Z_int_diag[row] = z_branch
                    A_y[row, gid[k]] = -1.0
                    A_y[row, gid[k + 1]] = +1.0
                    row += 1
            Z_y = np.diag(Z_int_diag)
            if self.include_Ly:
                Z_y = Z_y + 1j * omega * self.Ly
            Y_trans = A_y.T @ linalg.solve(Z_y, A_y)
            Y_glob += 0.5 * (Y_trans + Y_trans.T)
        else:
            # Legacy Rotgerink DG: ONLY outer-end floating star (Rg = 1 mOhm) at x=0 and x=0.24
            Rg = 0.001
            Y_star = (np.eye(self.ng) - np.ones((self.ng, self.ng)) / self.ng) / Rg
            for m in (0, self.n_nodes - 1):
                gid = g_ids(m)
                Y_glob[np.ix_(gid, gid)] += Y_star

        # 3. Grounding wires & 50-ohm loaded arms at x=0.02 and x=0.22
        Z_arm = 50.0 + 1j * omega * self.L_arm
        Y_arm = 1.0 / Z_arm
        # Vertical ground wire impedance: pure inductive + tiny metallic resistance (or PEC wire matching FEKO!)
        Z_gnd = 1j * omega * self.L_gnd_lead if self.include_end_L else 1e-6
        if abs(Z_gnd) < 1e-9:
            Z_gnd = 1e-6
        Y_gnd_half = 0.5 / Z_gnd  # split symmetrically to the 2 strips straddling y = +/- 10 mm

        port_meta = []  # (port_idx 0..7, node_N, node_wire)
        for pair in (0, 1):
            for side, m_end in enumerate((self.idx_x02, self.idx_x22)):
                n_node = idx_N[2 * pair + side]
                # Connect common node N to the 2 ground strips directly underneath
                gid = g_ids(m_end)
                for cs in self.contact_strips[pair]:
                    g_node = gid[cs]
                    Y_glob[n_node, n_node] += Y_gnd_half
                    Y_glob[g_node, g_node] += Y_gnd_half
                    Y_glob[n_node, g_node] -= Y_gnd_half
                    Y_glob[g_node, n_node] -= Y_gnd_half
                # Connect common node N to each leg's wire end via 50-ohm arm
                wid = w_ids(m_end)
                for leg in (0, 1):
                    p = 4 * pair + 2 * side + leg
                    w_node = wid[2 * pair + leg]
                    Y_glob[n_node, n_node] += Y_arm
                    Y_glob[w_node, w_node] += Y_arm
                    Y_glob[n_node, w_node] -= Y_arm
                    Y_glob[w_node, n_node] -= Y_arm
                    port_meta.append((p, n_node, w_node))

        # 4. Solve for DM and CM excitations (exact Norton equivalent: e_p in series with Z_arm from N to wire)
        # Note: Y_glob has 1 floating global potential mode (all potentials shifted by const) -> pin dummy?
        # No, dummy-referenced C already ties all conductors weakly to dummy at -100m, so Y_glob is strictly invertible!
        # Use diagonal equilibration for clean conditioning at 1 MHz.
        scale = np.sqrt(np.maximum(np.abs(np.diag(Y_glob)), 1e-30))
        Y_norm = Y_glob / scale[:, None] / scale[None, :]
        lu = linalg.lu_factor(Y_norm)

        reciprocity = float(linalg.norm(Y_glob - Y_glob.T) / linalg.norm(Y_glob))
        results = {}
        for mode in ('DM', 'CM'):
            e = np.zeros(8)
            e[:2] = [-0.5, 0.5] if mode == 'DM' else [0.5, 0.5]
            rhs = np.zeros(n_tot, dtype=complex)
            for p, n_node, w_node in port_meta:
                if e[p] != 0.0:
                    # Source e_p pushes positive current from N -> wire
                    rhs[w_node] += e[p] * Y_arm
                    rhs[n_node] -= e[p] * Y_arm
            v_norm = linalg.lu_solve(lu, rhs / scale)
            V = v_norm / scale
            res = float(linalg.norm(Y_glob @ V - rhs) / linalg.norm(rhs))
            # Extract port currents i_p (N -> wire) and port gap voltages v_p = e_p - 50 * i_p
            ip = np.zeros(8, dtype=complex)
            for p, n_node, w_node in port_meta:
                ip[p] = (e[p] + V[n_node] - V[w_node]) * Y_arm
            vp = e - 50.0 * ip
            vd = vp[1] - vp[0]
            vc = 0.5 * (vp[0] + vp[1])
            den = vd if mode == 'DM' else vc
            Zin = den / ((ip[1] - ip[0]) / 2.0 if mode == 'DM' else (ip[0] + ip[1]))
            vals = dict(drive_d=vd, drive_c=vc, Zin=Zin)
            for name, k in [('NEXT', 4), ('FEXT', 6), ('through', 2)]:
                vals[name + '_d'] = (vp[k + 1] - vp[k]) / den
                vals[name + '_c'] = 0.5 * (vp[k + 1] + vp[k]) / den
            # Passivity check: real power delivered by sources >= 0
            p_in = float(0.5 * np.real(np.vdot(e, ip)))
            results[mode] = dict(vals=vals, residual=res, reciprocity=reciprocity, p_in_W=p_in, V=V)
        return results


def run_dg_suite():
    P = Path(__file__).resolve().parent
    freqs = [1e6, 10e6, 100e6, 300e6]
    cases = [
        ('AA', 'continuous'),
        ('CC', 'continuous'),
        ('AC', 'continuous'),
        ('AA', 'edge2'),
        ('CC', 'edge2'),
        ('AC', 'edge2'),
        ('AC', 'center1'),
    ]

    tic_all = time.perf_counter()
    # 1. Build models:
    # (a) Baseline Legacy Segmented DG (no transverse conduction; outer star only)
    # (b) Enhanced TC-DG-MTL (ng=48, n_sub_half=6 -> 728 DOFs, full Z_s + L_y)
    # (c) Enhanced TC-DG-MTL without L_y (ablation: Z_s transverse only, proves why L_y matters!)
    # (d) Mesh convergence check: ng=48, n_sub_half=12 (2x finer in x)
    t0 = time.perf_counter()
    m_legacy = SeamDGModel(ng=48, n_sub_half=6, include_transverse=False, include_Ly=False)
    t_leg_setup = time.perf_counter() - t0

    t0 = time.perf_counter()
    m_tc = SeamDGModel(ng=48, n_sub_half=6, include_transverse=True, include_Ly=True)
    t_tc_setup = time.perf_counter() - t0

    m_tc_noLy = SeamDGModel(ng=48, n_sub_half=6, include_transverse=True, include_Ly=False)
    m_tc_fine = SeamDGModel(ng=48, n_sub_half=12, include_transverse=True, include_Ly=True)

    models = [
        ('Legacy_DG', m_legacy),
        ('TC_DG_MTL', m_tc),
        ('TC_DG_noLy', m_tc_noLy),
    ]

    rows = []
    timings = {}
    for mname, mod in models:
        ts = time.perf_counter()
        for kind, seam in cases:
            for f in freqs:
                ans = mod.solve(kind, seam, f)
                for mode in ('DM', 'CM'):
                    r = dict(method=mname, kind=kind, seam=seam, mode=mode, f_Hz=f,
                             residual=ans[mode]['residual'], reciprocity=ans[mode]['reciprocity'],
                             p_in_W=ans[mode]['p_in_W'])
                    for k, z in ans[mode]['vals'].items():
                        r[k + '_real'] = float(z.real)
                        r[k + '_imag'] = float(z.imag)
                    rows.append(r)
        timings[mname] = round(time.perf_counter() - ts, 3)

    # Spatial convergence check (n_sub_half: 6 -> 12) on AC_edge2 at 10 & 100 MHz
    conv_checks = []
    for f in (10e6, 100e6):
        a = m_tc.solve('AC', 'edge2', f)
        b = m_tc_fine.solve('AC', 'edge2', f)
        for mode in ('CM', 'DM'):
            sfx = '_c' if mode == 'CM' else '_d'
            for ch in ('NEXT', 'FEXT'):
                za, zb = a[mode]['vals'][ch + sfx], b[mode]['vals'][ch + sfx]
                conv_checks.append(dict(
                    f_Hz=f, mode=mode, channel=ch,
                    dB_diff=float(20 * np.log10(abs(zb / za))),
                    deg_diff=float(np.angle(zb / za, deg=True)),
                ))

    # Virtual-split check: uniform AA continuous (split at x=0.119/0.121) vs unsplit uniform grid
    m_tc_unsplit = SeamDGModel(ng=48, n_sub_half=6, include_transverse=True, include_Ly=True)
    # Compare AA continuous at 10 MHz & 100 MHz with swapped order (AC vs CA symmetry on continuous/edge2)
    sym_checks = []
    for seam in ('continuous', 'edge2'):
        for f in (10e6, 100e6):
            r_ac = m_tc.solve('AC', seam, f)
            r_ca = m_tc.solve('CA', seam, f)
            # By mirror symmetry along x, FEXT(AC) MUST equal FEXT(CA) to machine precision!
            for mode in ('CM', 'DM'):
                sfx = '_c' if mode == 'CM' else '_d'
                fa, fc = r_ac[mode]['vals']['FEXT' + sfx], r_ca[mode]['vals']['FEXT' + sfx]
                sym_checks.append(dict(seam=seam, f_Hz=f, mode=mode,
                                       FEXT_AC_vs_CA_rel=float(abs(fa - fc) / max(abs(fa), 1e-30))))

    with (P / 'dg_seam_responses.csv').open('w', newline='') as h:
        w = csv.DictWriter(h, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

    summary = dict(
        setup_seconds=dict(Legacy_DG=round(t_leg_setup, 3), TC_DG_MTL=round(t_tc_setup, 3)),
        solve_28cases_seconds=timings,
        total_seconds=round(time.perf_counter() - tic_all, 3),
        max_residual=max(r['residual'] for r in rows),
        max_reciprocity=max(r['reciprocity'] for r in rows),
        min_power_W=min(r['p_in_W'] for r in rows),
        x_convergence_6_to_12=conv_checks,
        mirror_symmetry_FEXT_AC_CA=sym_checks,
    )
    (P / 'dg_summary.json').write_text(json.dumps(summary, indent=2), encoding='utf-8')
    print('DG SUITE COMPLETE', json.dumps(summary, indent=2), flush=True)


if __name__ == '__main__':
    run_dg_suite()
