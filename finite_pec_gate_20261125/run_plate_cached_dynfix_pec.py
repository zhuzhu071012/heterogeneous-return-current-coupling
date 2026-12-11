"""Experiment 1: Fixed 1648 basis (plate_cached), ONLY repair dynamic_gram near/distributed integration.

Strictly preserves all historical files, geometry, 1648 basis functions, and cached
static L/C matrices from plate_cached/static_grams.npz.
Outputs exclusively to plate_cached_dynfix/.
"""
from pathlib import Path
import os, sys, json, time, csv, itertools
from concurrent.futures import ThreadPoolExecutor

for k in ('OMP_NUM_THREADS', 'MKL_NUM_THREADS', 'OPENBLAS_NUM_THREADS'):
    os.environ[k] = '4'

P = Path(__file__).resolve().parent
sys.path.insert(0, str(P / 'legacy'))

import numpy as np
from scipy import sparse
from scipy.constants import c, mu_0, epsilon_0
from numpy.polynomial.legendre import leggauss

from refined_geometry import build_model
from materials import server_only
from solver import solve_loaded
from averaged_static_cached import union_quadrature, sparse_gram
from kernels import radiation_matrix


def _gl_subpoints(xyz, shapes, radii, n_big, n_small, thresh=5e-4):
    """Build per-subcell Gauss-Legendre points & normalized weights."""
    gl_cache = {}
    for n in {1, n_big, n_small}:
        g, w = leggauss(n)
        gl_cache[n] = (g / 2.0, w / 2.0)

    pts_list = []
    wts_list = []
    counts = np.empty(len(xyz), dtype=np.int32)
    for i, (c0, sh, r) in enumerate(zip(xyz, shapes, radii)):
        if r > 0.0 or (sh[0] <= 0.0 and sh[1] <= 0.0 and sh[2] <= 0.0):
            pts_list.append(c0[None, :])
            wts_list.append(np.array([1.0]))
            counts[i] = 1
            continue
        ax_p = []
        ax_w = []
        for d in range(3):
            s = float(sh[d])
            if s <= 0.0:
                ax_p.append(np.array([c0[d]]))
                ax_w.append(np.array([1.0]))
            else:
                n = n_big if s > thresh else n_small
                g, w = gl_cache[n]
                ax_p.append(c0[d] + s * g)
                ax_w.append(w)
        pts = np.array(list(itertools.product(*ax_p)), dtype=float)
        wts = np.array([a * b * d for a, b, d in itertools.product(*ax_w)], dtype=float)
        pts_list.append(pts)
        wts_list.append(wts)
        counts[i] = len(wts)
    offsets = np.zeros(len(xyz) + 1, dtype=np.int64)
    np.cumsum(counts, out=offsets[1:])
    all_pts = np.vstack(pts_list)
    all_wts = np.concatenate(wts_list)
    return all_pts, all_wts, offsets, counts


def build_dynamic_matrix_consistent(
    xyz, shapes, radii, f,
    far_big=2, far_small=1,
    near_big=4, near_small=2,
    near_factor=1.6, thresh=5e-4,
    workers=16, block_rows=128,
):
    """Build symmetric distributed dynamic kernel G_dyn(i, j) for union quadrature points.

    Tier 1 (all pairs): consistent GL(far_big, far_small) contracted via sparse S.
    Tier 2 (all near pairs R <= near_factor * max(D_i, D_j), INCLUDING i == j):
        consistent GL(near_big, near_small) on both self and near off-diagonal pairs,
        eliminating the self-vs-stacked cancellation mismatch on thin boundary layers.
    """
    tic = time.perf_counter()
    k = 2.0 * np.pi * f / c
    n = len(xyz)
    diag_len = np.where(radii > 0.0, 0.0, np.linalg.norm(shapes, axis=1))

    # --- Tier 1: Global consistent far GL(far_big, far_small) ---
    pts_far, wts_far, off_far, cnt_far = _gl_subpoints(xyz, shapes, radii, far_big, far_small, thresh=thresh)
    m_far = len(pts_far)
    row_idx = np.repeat(np.arange(n, dtype=np.int32), cnt_far)
    S_far = sparse.csr_matrix((wts_far, (row_idx, np.arange(m_far, dtype=np.int32))), shape=(n, m_far))

    G_dyn = np.empty((n, n), dtype=np.complex128)

    def far_block(lo):
        hi = min(lo + block_rows, n)
        p_lo, p_hi = int(off_far[lo]), int(off_far[hi])
        # Compute (p_hi - p_lo) x m_far distances
        diff = pts_far[p_lo:p_hi, None, :] - pts_far[None, :, :]
        R = np.sqrt(np.sum(diff * diff, axis=2))
        G = np.full(R.shape, -1j * k, dtype=np.complex128)
        np.divide(np.expm1(-1j * k * R), R, out=G, where=R > 0.0)
        # Contract right (columns -> n) then left (rows -> hi-lo)
        # S_far is (n, m_far), so G @ S_far.T has shape (p_hi-p_lo, n)
        GS = G @ S_far.T
        S_sub = S_far[lo:hi, p_lo:p_hi]
        out = S_sub @ GS
        return lo, np.asarray(out)

    with ThreadPoolExecutor(max_workers=workers) as pool:
        for lo, blk in pool.map(far_block, range(0, n, block_rows)):
            G_dyn[lo:lo + len(blk)] = blk

    t_far = time.perf_counter() - tic

    # --- Tier 2: Consistent near GL(near_big, near_small) for R <= near_factor * max(D_i, D_j) ---
    pts_near, wts_near, off_near, cnt_near = _gl_subpoints(xyz, shapes, radii, near_big, near_small, thresh=thresh)
    t_near_start = time.perf_counter()

    # Precompute center distances block-wise to find upper-triangular near pairs (i <= j)
    near_lists = [[] for _ in range(n)]
    total_near_pairs = 0
    for lo in range(0, n, 256):
        hi = min(lo + 256, n)
        diff = xyz[lo:hi, None, :] - xyz[None, :, :]
        R = np.sqrt(np.sum(diff * diff, axis=2))
        dmax = np.maximum(diag_len[lo:hi, None], diag_len[None, :])
        mask = (dmax > 0.0) & (R <= near_factor * dmax)
        for ii in range(hi - lo):
            i = lo + ii
            js = np.flatnonzero(mask[ii, i:]) + i
            if len(js):
                near_lists[i] = js
                total_near_pairs += len(js)

    def near_chunk(rows):
        updates = []
        for i in rows:
            js = near_lists[i]
            if len(js) == 0:
                continue
            pi = pts_near[off_near[i]:off_near[i + 1]]
            wi = wts_near[off_near[i]:off_near[i + 1]]
            # Gather all neighbor subpoints for row i
            j_pts = np.vstack([pts_near[off_near[j]:off_near[j + 1]] for j in js])
            j_wts = np.concatenate([wts_near[off_near[j]:off_near[j + 1]] for j in js])
            j_cnt = cnt_near[js]
            diff = pi[:, None, :] - j_pts[None, :, :]
            R = np.sqrt(np.sum(diff * diff, axis=2))
            G = np.full(R.shape, -1j * k, dtype=np.complex128)
            np.divide(np.expm1(-1j * k * R), R, out=G, where=R > 0.0)
            # Contract left by wi -> (total_j_pts,), multiply by j_wts, then sum per neighbor j
            wG = (wi @ G) * j_wts
            j_starts = np.zeros(len(js), dtype=np.int64)
            if len(js) > 1:
                np.cumsum(j_cnt[:-1], out=j_starts[1:])
            vals = np.add.reduceat(wG, j_starts)
            updates.append((i, js, vals))
        return updates

    active_rows = [i for i in range(n) if len(near_lists[i]) > 0]
    chunks = [active_rows[s::workers * 4] for s in range(workers * 4)]
    with ThreadPoolExecutor(max_workers=workers) as pool:
        for updates in pool.map(near_chunk, chunks):
            for i, js, vals in updates:
                G_dyn[i, js] = vals
                G_dyn[js, i] = vals

    # Symmetrize exact float rounding
    G_dyn = 0.5 * (G_dyn + G_dyn.T)
    t_near = time.perf_counter() - t_near_start

    audit = dict(
        points=n,
        far_subpoints=m_far,
        near_subpoints=len(pts_near),
        far_order=(far_big, far_small),
        near_order=(near_big, near_small),
        near_factor=near_factor,
        near_pairs_upper=int(total_near_pairs),
        far_seconds=float(t_far),
        near_seconds=float(t_near),
        total_seconds=float(time.perf_counter() - tic),
    )
    return G_dyn, audit


def radiation_matrix_distributed(xyz, shapes, radii, F, f, ntheta=16, nphi=32):
    """Exact transverse far-field Gram matrix for uniform rectangular subcells (includes sinc factor)."""
    if nphi % 2:
        raise ValueError('Even phi order is required for antipodal pairing')
    u, w = leggauss(ntheta)
    phi = 2.0 * np.pi * (np.arange(nphi) + 0.5) / nphi
    U, PH = np.meshgrid(u, phi, indexing='ij')
    U = U.ravel(); PH = PH.ravel(); st = np.sqrt(1.0 - U * U)
    directions = np.column_stack((st * np.cos(PH), st * np.sin(PH), U))
    weights = np.repeat(w, nphi) * (2.0 * np.pi / nphi)
    et = np.column_stack((U * np.cos(PH), U * np.sin(PH), -st))
    ep = np.column_stack((-np.sin(PH), np.cos(PH), np.zeros(len(PH))))
    k = 2.0 * np.pi * f / c
    phase = k * (directions @ xyz.T)
    # Distributed subcell form factor: prod_d sinc(k * n_d * s_d / (2*pi)) using np.sinc(x)=sin(pi*x)/(pi*x)
    ff_factor = np.ones(phase.shape, dtype=float)
    is_box = radii == 0.0
    if np.any(is_box):
        for d in range(3):
            arg = (k / (2.0 * np.pi)) * np.outer(directions[:, d], shapes[is_box, d])
            ff_factor[:, is_box] *= np.sinc(arg)
    co = np.cos(phase) * ff_factor
    si = np.sin(phase) * ff_factor
    Fc = np.stack([co @ F[:, a] for a in range(3)], axis=1)
    Fs = np.stack([si @ F[:, a] for a in range(3)], axis=1)
    result = np.zeros((F.shape[2], F.shape[2]), dtype=float)
    for polarization in (et, ep):
        for ff in (Fc, Fs):
            z = np.einsum('da,dab->db', polarization, ff) * np.sqrt(weights)[:, None]
            result += z.T @ z
    eta = np.sqrt(mu_0 / epsilon_0)
    return result * (eta * k * k / (16.0 * np.pi * np.pi))


def assemble_dynfix(model, f, static_L, static_C, xyz, shapes, radii, indices, settings, near_big=4, near_small=2):
    fi, qi = indices
    G_dyn, dyn_audit = build_dynamic_matrix_consistent(
        xyz, shapes, radii, f,
        far_big=2, far_small=1,
        near_big=near_big, near_small=near_small,
        near_factor=1.6, workers=16, block_rows=128,
    )
    Fdyn = G_dyn[np.ix_(fi, fi)]
    Qdyn = G_dyn[np.ix_(qi, qi)]
    Ld = sum(sparse_gram(Fdyn, model['F'][:, a]) for a in range(3))
    Cd = sparse_gram(Qdyn, model['Q'])

    omega = 2.0 * np.pi * f
    weak = (1j * omega * mu_0 / (4.0 * np.pi)) * (static_L + Ld) + (1.0 / (1j * omega * epsilon_0 * 4.0 * np.pi)) * (static_C + Cd)

    nt = settings.get('radiation_theta', 16)
    np_ = settings.get('radiation_phi', 32)
    rad_legacy = radiation_matrix(model['Fxyz'], model['F'], f, nt, np_)
    rad_dist = radiation_matrix_distributed(model['Fxyz'], model['Fshapes'], model['Fradii'], model['F'], f, nt, np_)

    # Critical diagnostics: eigenvalues of (static_C + Cd.real), (static_L + Ld.real), and weak.real
    C_tot = static_C + Cd.real
    L_tot = static_L + Ld.real
    ec = np.linalg.eigvalsh(0.5 * (C_tot + C_tot.T))
    el = np.linalg.eigvalsh(0.5 * (L_tot + L_tot.T))
    er_weak = np.linalg.eigvalsh(0.5 * (weak.real + weak.real.T))
    er_dist = np.linalg.eigvalsh(0.5 * (rad_dist + rad_dist.T))

    diag = dict(
        dynamic_audit=dyn_audit,
        reciprocity_weak_relative=float(np.linalg.norm(weak - weak.T) / np.linalg.norm(weak)),
        weak_vs_raddist_relative=float(np.linalg.norm(weak.real - rad_dist) / max(np.linalg.norm(rad_dist), 1e-300)),
        weak_vs_radlegacy_relative=float(np.linalg.norm(weak.real - rad_legacy) / max(np.linalg.norm(rad_legacy), 1e-300)),
        raddist_vs_radlegacy_relative=float(np.linalg.norm(rad_dist - rad_legacy) / max(np.linalg.norm(rad_legacy), 1e-300)),
        C_tot_min_eig=float(ec[0]),
        C_tot_max_eig=float(ec[-1]),
        C_tot_min_over_max=float(ec[0] / max(ec[-1], 1e-300)),
        L_tot_min_eig=float(el[0]),
        L_tot_max_eig=float(el[-1]),
        weak_real_min_eig=float(er_weak[0]),
        weak_real_max_eig=float(er_weak[-1]),
        weak_real_min_over_max=float(er_weak[0] / max(er_weak[-1], 1e-300)),
        raddist_min_eig=float(er_dist[0]),
        raddist_max_eig=float(er_dist[-1]),
    )
    return weak, rad_dist, rad_legacy, diag


def main():
    server_only()
    D = P / 'plate_cached_dynfix'
    D.mkdir(exist_ok=False)
    tic = time.perf_counter()

    def save(n, v):
        (D / n).write_text(json.dumps(v, indent=2), encoding='utf8')

    # Strictly reuse plate_cached configuration & static L/C
    src = P / 'plate_cached'
    cfg = json.loads((src / 'config.json').read_text(encoding='utf8'))
    save('config_reused.json', cfg)
    model = build_model(cfg)
    assert model['nb'] == 1648, f"Expected 1648 unknowns, got {model['nb']}"
    save('geometry_summary.json', {k: v for k, v in model['metadata'].items() if k not in ('cell_centers_m', 'raw_face_metadata')})

    grams = np.load(src / 'static_grams.npz')
    L = grams['L']
    C = grams['C']
    assert L.shape == (1648, 1648) and C.shape == (1648, 1648)

    xyz, shapes, radii, indices = union_quadrature(model)
    assert len(xyz) == 9808, f"Expected 9808 union points, got {len(xyz)}"

    rows = []
    checks = []
    # Run all 4 pilot frequencies with GL(4,2) near + GL(2,1) far, PLUS quadrature convergence check GL(6,2) at 2.5 GHz
    schedule = [
        (0, 1e6,   4, 2, 'GL4x2'),
        (1, 1e8,   4, 2, 'GL4x2'),
        (2, 1.5e9, 4, 2, 'GL4x2'),
        (3, 2.5e9, 4, 2, 'GL4x2'),
        (4, 2.5e9, 6, 2, 'GL6x2_conv'),
    ]

    for idx, f, nb, ns, qtag in schedule:
        weak, rad_dist, rad_legacy, diag = assemble_dynfix(
            model, f, L, C, xyz, shapes, radii, indices, cfg['integration'], near_big=nb, near_small=ns
        )
        variants = [
            ('weak_pure', weak, weak.real),
            ('rad_dist_imag_weak', rad_dist + 1j * weak.imag, rad_dist),
            ('rad_legacy_imag_weak', rad_legacy + 1j * weak.imag, rad_legacy),
        ]
        solve_checks = {}
        for vname, K_use, rad_use in variants:
            rr, cc, _, _ = solve_loaded(model, K_use, rad_use, 'PEC', f, cfg['materials'])
            solve_checks[vname] = cc
            for r in rr:
                rows.append(dict(index=idx, quad=qtag, operator_variant=vname, **r))
        checks.append(dict(index=idx, f_Hz=f, quad=qtag, field=diag, solve=solve_checks))
        save('checks.json', checks)
        with (D / 'responses.csv').open('w', newline='') as h:
            w = csv.DictWriter(h, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)
        print(
            f'DYNFIX f={f/1e9:.4f}GHz ({qtag}): '
            f'C_tot_min/max={diag["C_tot_min_over_max"]:.2e}, '
            f'weak_vs_raddist={diag["weak_vs_raddist_relative"]:.2e}, '
            f'weak_vs_radleg={diag["weak_vs_radlegacy_relative"]:.2e}, '
            f't={diag["dynamic_audit"]["total_seconds"]:.1f}s',
            flush=True,
        )

    save('complete.json', dict(
        rows=len(rows),
        seconds=time.perf_counter() - tic,
        fixed_unknowns=1648,
        reused_static_grams='plate_cached/static_grams.npz',
        material_stage_enabled=False,
    ))
    print('DYNFIX COMPLETE', time.perf_counter() - tic, flush=True)


if __name__ == '__main__':
    main()
