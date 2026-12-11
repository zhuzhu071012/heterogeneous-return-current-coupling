"""Server-only DG conditioning diagnosis and terminated source-derived GI.

Same physical inputs as the frozen baseline; no added ground/shunt/gauge fixing.
The two new numerical realizations retain every voltage and current component.
"""
import os
for _key in ('OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS', 'OMP_NUM_THREADS'):
    os.environ[_key] = '1'
import hashlib
import json
import platform
import time
from pathlib import Path
import numpy as np
import scipy
from scipy import linalg
import baseline as old
from gi_source import ground_impedance

ROOT = Path(__file__).resolve().parent
KEYS = ('V0', 'VL', 'I0', 'IL')
GATE = 1e-6  # Original full-voltage gate, unchanged.


def exact_load_basis(cfg, ng):
    """Analytic orthogonal basis of the floating differential/star loads.

    Star elimination gives (I-11^T/ng)/Rg. Its common eigenvalue is exactly
    zero; this is an open-current mode, NOT an imposed zero common voltage.
    """
    q2 = np.array([[1., -1.], [1., 1.]])/np.sqrt(2.)
    blocks = [q2, q2]
    diagonal = [0., 2/cfg['differential_termination_ohm']]*2
    if ng:
        qg = np.zeros((ng, ng))
        qg[:, 0] = 1/np.sqrt(ng)
        for k in range(1, ng):
            qg[:k, k] = 1/np.sqrt(k*(k+1))
            qg[k, k] = -k/np.sqrt(k*(k+1))
        blocks.append(qg)
        diagonal += [0.]+[1/cfg['ground_star_arm_ohm']]*(ng-1)
    return linalg.block_diag(*blocks), np.diag(diagonal)


def scaled_solve(a, b):
    """Invertible two-sided scaling; preserves all unknowns."""
    r = np.maximum(np.max(abs(a), axis=1), 1e-300)
    ar = a/r[:, None]
    c = np.maximum(np.max(abs(ar), axis=0), 1e-300)
    ae = ar/c[None, :]
    x = linalg.solve(ae, b/r)/c
    return x, {'condition_raw': float(np.linalg.cond(a)),
               'condition_scaled': float(np.linalg.cond(ae)),
               'residual_relative': float(np.linalg.norm(a@x-b)/np.linalg.norm(b))}


def sources(cfg, n):
    s = np.zeros(n, complex)
    s[:2] = np.array([-1., 1.])*cfg['source_voltage_V']/cfg['differential_termination_ohm']
    return s


def solve_parity(Z, Y, cfg, ng, method='modal', load_mode='exact', zref=100.):
    """Equal-end-load parity factorization, exp(+jwt), both I positive +z.

    modal: matrix tanh/coth at l/2, without forming A+B by cancellation.
    expm: independent midpoint state exponential, separate boundary solve.
    """
    n = len(Z)
    q, yt = exact_load_basis(cfg, ng)
    if load_mode == 'dense_projection':
        yt = q.T@old.terminations(cfg, ng)@q
    zb, yb, s = q.T@Z@q, q.T@Y@q, q.T@sources(cfg, n)
    half = cfg['length_m']/2
    if method == 'modal':
        ev, S = linalg.eig(zb@yb)
        gam = np.sqrt(ev.astype(complex))
        gam = np.where(gam.real < 0, -gam, gam)
        invS = linalg.inv(S)
        th = np.tanh(gam*half)
        ye = linalg.solve(zb, (S*(gam*th))@invS)
        yo = linalg.solve(zb, (S*(gam/th))@invS)
        ve, de = scaled_solve(ye+yt, s/2)
        vo, do = scaled_solve(yo+yt, s/2)
        ie, io = ye@ve, yo@vo
    elif method == 'expm':
        # State [V; zref I], backwards propagation midpoint -> left end.
        zero = np.zeros_like(zb)
        P = linalg.expm(np.block([[zero, zb/zref], [zref*yb, zero]])*half)
        p11, p12 = P[:n, :n], P[:n, n:]
        p21, p22 = P[n:, :n]/zref, P[n:, n:]/zref
        vm, de = scaled_solve(p21+yt@p11, s/2)
        im_scaled, do = scaled_solve(p22+yt@p12, s/2)
        ve, ie = p11@vm, p21@vm
        vo, io = p12@im_scaled, p22@im_scaled
    else:
        raise ValueError(method)
    ans = dict(V0=q@(ve+vo), VL=q@(ve-vo), I0=q@(ie+io), IL=q@(-ie+io))
    yt_physical = old.terminations(cfg, ng)
    src = sources(cfg, n)
    bc = np.r_[ans['I0']+yt_physical@ans['V0']-src,
               ans['IL']-yt_physical@ans['VL']]
    diagnostics = {'even': de, 'odd': do,
                   'boundary_residual_relative': float(np.linalg.norm(bc)/np.linalg.norm(src)),
                   'basis_orthogonality': float(np.linalg.norm(q.T@q-np.eye(n))),
                   'load_reconstruction_relative': float(np.linalg.norm(q@yt@q.T-yt_physical)/np.linalg.norm(yt_physical))}
    return ans, diagnostics


def vectors(sol):
    return np.r_[sol['V0'], sol['VL']], np.r_[sol['I0'], sol['IL']]


def observables(sol, ng):
    v0, vl, i0, il = (sol[k] for k in KEYS)
    dv = v0[1]-v0[0]
    o = dict(NEXT=(v0[3]-v0[2])/dv, FEXT=(vl[3]-vl[2])/dv,
             Zin_DM=dv/((i0[1]-i0[0])/2), drive_far_current=(il[1]-il[0])/2)
    if ng:
        o.update(ground_I0_sum=np.sum(i0[4:]), ground_IL_sum=np.sum(il[4:]))
    return o


def comparison(a, b, ng):
    av, ai = vectors(a)
    bv, bi = vectors(b)
    out = {'V_relative_2norm': float(np.linalg.norm(av-bv)/np.linalg.norm(bv)),
           'I_relative_2norm': float(np.linalg.norm(ai-bi)/np.linalg.norm(bi)),
           'V_max_absolute_V': float(np.max(abs(av-bv))),
           'I_max_absolute_A': float(np.max(abs(ai-bi)))}
    ap = np.array([a[k][j+1]-a[k][j] for k in ('V0', 'VL') for j in (0, 2)])
    bp = np.array([b[k][j+1]-b[k][j] for k in ('V0', 'VL') for j in (0, 2)])
    out['pair_voltage_max_absolute_V'] = float(np.max(abs(ap-bp)))
    out['pair_voltage_relative_2norm'] = float(np.linalg.norm(ap-bp)/np.linalg.norm(bp))
    # Diagnostic only: do NOT use mean-subtracted voltages for acceptance.
    dv = (av-bv).reshape(2, -1)
    out['remaining_after_constant_shift_V'] = float(np.max(abs(dv-dv.mean(axis=1)[:, None])))
    if ng:
        ag = np.concatenate([(a[k][:4, None]-a[k][None, 4:]).ravel() for k in ('V0', 'VL')])
        bg = np.concatenate([(b[k][:4, None]-b[k][None, 4:]).ravel() for k in ('V0', 'VL')])
        out['wire_ground_voltage_max_absolute_V'] = float(np.max(abs(ag-bg)))
        out['wire_ground_voltage_relative_2norm'] = float(np.linalg.norm(ag-bg)/np.linalg.norm(bg))
        out['ground_total_current_max_absolute_A'] = float(max(abs(np.sum(a[k][4:]-b[k][4:])) for k in ('I0', 'IL')))
    out['pass_original_voltage_gate'] = out['V_relative_2norm'] < GATE
    return out


def matrices(cfg, kind, ng, f):
    xy, radius = old.geometry(cfg, ng)
    L, C = old.pec_lc(cfg) if kind in ('pec', 'gi') else old.free_reference_lc(xy, radius, cfg)
    Z = 1j*2*np.pi*f*L
    if kind == 'dg':
        Z[4:, 4:] += old.cylinder_z(f, cfg['ground_thickness_m'], 4*cfg['ground_conductivity_S_m']/np.pi)*np.eye(ng)
    if kind == 'gi':
        zg, _ = ground_impedance(xy, f, cfg['ground_thickness_m'], cfg['ground_conductivity_S_m'], epsabs=1e-12, upper=60., split=True)
        Z += zg
    return Z, 1j*2*np.pi*f*C


def old_expm_full(Z, Y, cfg, ng):
    v = old.direct_expm_response(Z, Y, cfg, ng)
    n = len(Z)
    yt = old.terminations(cfg, ng)
    return dict(V0=v[:n], VL=v[n:], I0=sources(cfg, n)-yt@v[:n], IL=yt@v[n:])


def save_states(path, solutions, **extra):
    np.savez_compressed(path, **extra, **{name+'_'+k: s[k] for name, s in solutions.items() for k in KEYS})


def main():
    if platform.node().upper() != 'DESKTOP-730NDTB':
        raise RuntimeError('All numerical runs must execute on the authorized server.')
    outdir = ROOT/'results'
    outdir.mkdir(exist_ok=False)
    cfg = json.loads((ROOT/'config.json').read_text(encoding='utf-8-sig'))
    tic = time.perf_counter()
    report = {'scope': 'Numerical implementation checks, not independent field validation',
              'original_voltage_gate': GATE, 'dg_checks': [], 'gi_checks': [], 'dummy_checks': []}
    for f in (1e5, 1e7):
        Z, Y = matrices(cfg, 'dg', 50, f)
        modal, dm = solve_parity(Z, Y, cfg, 50)
        ex, de = solve_parity(Z, Y, cfg, 50, 'expm')
        dense, dd = solve_parity(Z, Y, cfg, 50, load_mode='dense_projection')
        legacy, dl = old.response(Z, Y, cfg, 50)
        lex = old_expm_full(Z, Y, cfg, 50)
        q, yt = exact_load_basis(cfg, 50)
        leakage = q.T@old.terminations(cfg, 50)@q-yt
        net = old.terminal_admittance(Z, Y, cfg['length_m'])
        sys = net+linalg.block_diag(old.terminations(cfg, 50), old.terminations(cfg, 50))
        # Single-variable ablations identify which numerical operations matter.
        row = dict(f_Hz=f, parity_modal_vs_midpoint_expm=comparison(modal, ex, 50),
                   legacy_modal_vs_legacy_expm=comparison(legacy, lex, 50),
                   legacy_modal_vs_new=comparison(legacy, ex, 50),
                   legacy_expm_vs_new=comparison(lex, ex, 50),
                   dense_load_projection_vs_exact=comparison(dense, ex, 50),
                   load_projection_error_max_S=float(np.max(abs(leakage))),
                   legacy_boundary_condition=float(np.linalg.cond(sys)),
                   modal_diagnostics=dm, expm_diagnostics=de, legacy_diagnostics=dl)
        report['dg_checks'].append(row)
        save_states(outdir/f'dg_{int(f)}.npz', dict(modal=modal, expm=ex, dense=dense, legacy=legacy, legacy_expm=lex), Z=Z, Y=Y, q=q, exact_load_diagonal=yt, load_projection_error=leakage)
        print('DG', f, row['parity_modal_vs_midpoint_expm'], flush=True)
    for f in (1e5, 1e6, 1e7, 31.08e6, 1e8, 2e8):
        Z, Y = matrices(cfg, 'gi', 0, f)
        a, da = solve_parity(Z, Y, cfg, 0)
        b, db = solve_parity(Z, Y, cfg, 0, 'expm')
        c = old_expm_full(Z, Y, cfg, 0)
        row = dict(f_Hz=f, modal_vs_midpoint_expm=comparison(a, b, 0), modal_vs_full_length_expm=comparison(a, c, 0), modal_diagnostics=da, expm_diagnostics=db)
        report['gi_checks'].append(row)
        save_states(outdir/f'gi_{int(f)}.npz', dict(modal=a, expm=b, full_length_expm=c), Z=Z, Y=Y)
        print('GI', f, row['modal_vs_midpoint_expm'], flush=True)
    for f in (1e5, 1e7):
        Z, Y = matrices(cfg, 'dg', 50, f)
        ref, _ = solve_parity(Z, Y, cfg, 50)
        for distance in (50., 100., 200.):
            variant = dict(cfg, dummy_xy_m=[0., -distance])
            Z, Y = matrices(variant, 'dg', 50, f)
            a, da = solve_parity(Z, Y, variant, 50)
            b, db = solve_parity(Z, Y, variant, 50, 'expm')
            row = dict(f_Hz=f, dummy_distance_m=distance, solver_crosscheck=comparison(a, b, 50),
                       sensitivity_vs_100m=comparison(a, ref, 50))
            report['dummy_checks'].append(row)
            save_states(outdir/f'dummy_{int(distance)}_{int(f)}.npz', dict(modal=a, expm=b))
    dg_pass = all(r['parity_modal_vs_midpoint_expm']['pass_original_voltage_gate'] and r['parity_modal_vs_midpoint_expm']['I_relative_2norm'] < GATE for r in report['dg_checks'])
    gi_pass = all(r['modal_vs_midpoint_expm']['pass_original_voltage_gate'] and r['modal_vs_midpoint_expm']['I_relative_2norm'] < GATE and r['modal_vs_full_length_expm']['pass_original_voltage_gate'] for r in report['gi_checks'])
    report.update(dg_numerical_pass=dg_pass, gi_numerical_pass=gi_pass, sweep=[])
    if dg_pass and gi_pass:
        freq = np.unique(np.r_[np.geomspace(1e5, 2e8, 31), [1e6, 1e7, 31.08e6, 1e8]])
        for kind, ng in [('pec', 0), ('gi', 0), ('dg', 50), ('dg', 150)]:
            rows, stats = [], []
            for f in freq:
                Z, Y = matrices(cfg, kind, ng, f)
                a, da = solve_parity(Z, Y, cfg, ng)
                b, db = solve_parity(Z, Y, cfg, ng, 'expm')
                rows.append(dict(**a, **observables(a, ng)))
                stats.append(dict(f_Hz=float(f), **comparison(a, b, ng)))
            name = f'{kind}_ng{ng}'
            np.savez_compressed(outdir/(name+'.npz'), f_Hz=freq, **{k: np.asarray([r[k] for r in rows]) for k in rows[0]})
            report['sweep'].append(dict(name=name, frequencies=len(freq), ground_width_m=ng*cfg['ground_thickness_m'] if ng else None,
                                        numerical_comparisons=stats,
                                        full_voltage_pass=all(s['pass_original_voltage_gate'] for s in stats),
                                        full_current_pass=all(s['I_relative_2norm'] < GATE for s in stats)))
            print('SWEEP', name, 'V max', max(s['V_relative_2norm'] for s in stats), 'I max', max(s['I_relative_2norm'] for s in stats), flush=True)
    report['seconds'] = time.perf_counter()-tic
    (outdir/'checks.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
    inputs = [ROOT/n for n in ('run_validation.py', 'config.json', 'baseline.py', 'gi_source.py')]
    (outdir/'manifest.json').write_text(json.dumps(dict(host=platform.node(), python=platform.python_version(), numpy=np.__version__, scipy=scipy.__version__, seconds=report['seconds'], threads_requested=1, source_hashes={p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in inputs}, fullwave_validated=False), indent=2), encoding='utf-8')
    print('COMPLETE', report['seconds'], dg_pass, gi_pass, flush=True)


if __name__ == '__main__':
    main()
