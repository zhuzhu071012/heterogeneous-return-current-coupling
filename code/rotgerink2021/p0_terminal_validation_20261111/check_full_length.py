"""Additional two-frequency ablation, server only; no parity in full solver."""
import json
import platform
from pathlib import Path
import run_validation as v
import numpy as np
from scipy import linalg


def full(Z, Y, cfg, ng, exact=True):
    n = len(Z)
    q, yt = v.exact_load_basis(cfg, ng)
    if not exact:
        q = np.eye(n)
        yt = v.old.terminations(cfg, ng)
    Z, Y, s = q.T@Z@q, q.T@Y@q, q.T@v.sources(cfg, n)
    zref = 100.
    P = linalg.expm(np.block([[np.zeros_like(Z), -Z/zref], [-zref*Y, np.zeros_like(Y)]])*cfg['length_m'])
    p11, p12, p21, p22 = P[:n,:n], P[:n,n:]*zref, P[n:,:n]/zref, P[n:,n:]
    av = p11-p12@yt
    ai = p21-p22@yt
    mat = ai-yt@av
    rhs = (yt@p12-p22)@s
    a, checks = v.scaled_solve(mat, rhs)
    b = av@a+p12@s
    sol = dict(V0=q@a, VL=q@b, I0=q@(s-yt@a), IL=q@(yt@b))
    return sol, checks


if __name__ == '__main__':
    if platform.node().upper() != 'DESKTOP-730NDTB':
        raise RuntimeError('Server only')
    root = Path(__file__).parent
    out = root/'full_length_ablation'
    out.mkdir(exist_ok=False)
    cfg = json.loads((root/'config.json').read_text(encoding='utf-8-sig'))
    rows = []
    for f in (1e5, 1e7):
        Z, Y = v.matrices(cfg, 'dg', 50, f)
        ref, _ = v.solve_parity(Z, Y, cfg, 50)
        for exact in (False, True):
            a, d = full(Z, Y, cfg, 50, exact)
            row = dict(f_Hz=f, exact_load_basis=exact, checks=d, difference=v.comparison(a, ref, 50))
            rows.append(row)
            v.save_states(out/f'f{int(f)}_exact{int(exact)}.npz', dict(full=a, parity=ref))
            print(json.dumps(row), flush=True)
    (out/'checks.json').write_text(json.dumps(rows, indent=2), encoding='utf-8')
