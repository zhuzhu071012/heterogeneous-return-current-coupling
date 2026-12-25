"""Uniform-line and transverse kernels from tc_dg_mtl.py."""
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
    small = np.abs(w) < 1e-4
    fc = np.empty_like(w)
    fs = np.empty_like(w)
    if np.any(small):
        ws = w[small]
        w2 = ws * ws
        fc[small] = (1.0 + w2 / 3.0 - (w2 * w2) / 45.0) / length
        fs[small] = (1.0 - w2 / 6.0 + 7.0 * (w2 * w2) / 360.0) / length
    reg = ~small
    if np.any(reg):
        wr = w[reg]
        e = np.exp(-wr)
        den = -np.expm1(-2.0 * wr)
        fc[reg] = gamma[reg] * (1.0 + e * e) / den
        fs[reg] = 2.0 * gamma[reg] * e / den
    A = linalg.solve(Z, (S * fc) @ invS)
    B = -linalg.solve(Z, (S * fs) @ invS)
    M = np.block([[A, B], [B, A]])
    return 0.5 * (M + M.T)


