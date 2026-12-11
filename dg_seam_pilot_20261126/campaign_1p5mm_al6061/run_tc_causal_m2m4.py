"""Compute Unified SK3 TC-DG-MTL & Seg-DG for the Causal 2+2 Double-Seam Control:
  - M2 (Aligned): Seam 1 @ x=80 (y=+/-40 mm), Seam 2 @ x=160 (y=+/-40 mm)
  - M4 (Shifted): Seam 1 @ x=80 (y=+/-40 mm), Seam 2 @ x=160 (y=+/-10 mm)

Exact same bridge count (2 per seam), width (5 mm), material (Al6061), and solver discretization
(ng=48, target_dx=0.014, two_sided=False). Saves dg_1p5mm_causal_m2m4.csv and dg_1p5mm_causal_m2m4_cur.npz.
"""
from pathlib import Path
import csv, sys, time
import numpy as np

CAMP = Path(__file__).resolve().parent
ROOT = CAMP.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(CAMP))

import recompute_all_unified_sk3 as rec


class CausalMultiSeamModel(rec.UnifiedMultiSeamModel):
    def bridge_indices(self, seam_type):
        if seam_type == 'inner2':
            return np.flatnonzero(((self.strip_y > -0.0125) & (self.strip_y < -0.0075)) |
                                  ((self.strip_y > +0.0075) & (self.strip_y < +0.0125)))
        return super().bridge_indices(seam_type)


def main():
    t0 = time.perf_counter()
    AL = (rec.SIG_AL, rec.SIG_AL)
    CF = (rec.SIG_CF, rec.SIG_CF)
    f_exact = np.array([0.3e6, 1e6, 3e6, 10e6, 30e6, 60e6, 100e6, 150e6, 200e6, 250e6, 300e6])
    f_grid = np.unique(np.round(np.r_[np.geomspace(3e5, 1e8, 18), np.linspace(1e8, 3e8, 12), f_exact], 1))

    specs = [
        ('ACA_double_edge2',  [(0.079, 0.081, 'edge2',  rec.SIG_AL), (0.159, 0.161, 'edge2',  rec.SIG_AL)], [AL, CF, AL]),
        ('ACA_double_shift2', [(0.079, 0.081, 'edge2',  rec.SIG_AL), (0.159, 0.161, 'inner2', rec.SIG_AL)], [AL, CF, AL]),
    ]
    rows = []
    cur = {}
    for cname, seams, psigs in specs:
        mod_tc = CausalMultiSeamModel(seams, psigs, ng=48, target_dx=0.014, include_transverse=True)
        mod_lg = CausalMultiSeamModel(seams, psigs, ng=48, target_dx=0.014, include_transverse=False)
        for mname, mod in [('TC_DG_MTL', mod_tc), ('Legacy_DG', mod_lg)]:
            for f in f_grid:
                ex = (mname == 'TC_DG_MTL' and abs(f - 100e6) < 1.0)
                ans = mod.solve(float(f), extract_currents=ex)
                for mode in ('DM', 'CM'):
                    r = dict(method=mname, case=cname, mode=mode, f_Hz=float(f))
                    for k, z in ans[mode]['vals'].items():
                        r[k + '_real'] = float(z.real); r[k + '_imag'] = float(z.imag)
                    rows.append(r)
                if ex:
                    cm = ans['CM']['current_map']
                    for k in ('x_mid', 'x_nodes', 'strip_y', 'Jx', 'Jy_nodes'):
                        cur[f'{cname}_100M_{k}'] = cm[k]
        print(f'CAUSAL TC DONE {cname} ({time.perf_counter()-t0:.1f}s)', flush=True)

    with (CAMP / 'dg_1p5mm_causal_m2m4.csv').open('w', newline='') as h:
        w = csv.DictWriter(h, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    np.savez_compressed(CAMP / 'dg_1p5mm_causal_m2m4_cur.npz', **cur)
    print(f'ALL CAUSAL TC-DG COMPLETE in {time.perf_counter()-t0:.1f}s!', flush=True)


if __name__ == '__main__':
    main()
