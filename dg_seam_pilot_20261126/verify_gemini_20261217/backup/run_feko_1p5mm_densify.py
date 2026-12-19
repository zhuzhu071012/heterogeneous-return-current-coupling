"""Densify Altair FEKO 2020 full-wave 1.5mm/6061-T6 frequency sweeps across all plotted curves.

Appends only missing frequencies to the existing 158-solve dataset, keeping every
geometry, mesh (M1), wire feed, and SK thin-sheet SIBC 100% identical to run_feko_1p5mm_all.py.
Outputs merged superset: feko_1p5mm_responses_dense.csv (leaves feko_1p5mm_responses.csv untouched).
"""
import os
for k in ('OMP_NUM_THREADS', 'MKL_NUM_THREADS', 'OPENBLAS_NUM_THREADS'):
    os.environ[k] = '1'
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
import csv, json, time
import psutil

import run_feko_1p5mm_all as base

P = Path(__file__).resolve().parent


def ftag_exact(f):
    if f < 1e6:
        return f'{int(round(f / 1e3))}k'
    mhz = f / 1e6
    if abs(mhz - round(mhz)) < 1e-6:
        return f'{int(round(mhz))}M'
    return f'{mhz:.1f}M'.replace('.', 'p')


def main():
    base.FIELD.mkdir(exist_ok=True)
    assert psutil.virtual_memory().available > 48 * 2**30
    tic = time.perf_counter()

    # Load existing FEKO responses so we skip any already-computed (case, level, f_Hz)
    existing_rows = []
    existing_keys = set()
    with (P / 'feko_1p5mm_responses.csv').open() as h:
        for r in csv.DictReader(h):
            existing_rows.append(r)
            existing_keys.add((r['case'], r['level'], int(round(float(r['f_Hz'])))))
    print(f'Loaded {len(existing_rows)} existing FEKO rows ({len(existing_keys)} unique case-freqs).', flush=True)

    # Dense grids (all frequencies in Hz, aligned with smooth log/linear spacing)
    f_dense_300 = [
        0.3e6, 0.5e6, 1e6, 2e6, 3e6, 5e6, 10e6, 15e6, 20e6, 30e6, 45e6, 60e6, 80e6,
        100e6, 125e6, 150e6, 175e6, 200e6, 225e6, 250e6, 275e6, 300e6,
    ]
    f_dense_500 = f_dense_300 + [325e6, 350e6, 375e6, 400e6, 425e6, 450e6, 475e6, 500e6]
    f_hold_dense = [
        0.3e6, 1e6, 2e6, 3e6, 5e6, 10e6, 20e6, 30e6, 45e6, 60e6, 80e6,
        100e6, 150e6, 200e6, 250e6, 300e6,
    ]
    f_hold_1_300 = [f for f in f_hold_dense if f >= 1e6]

    specs = [
        # Main validation cases (Fig. 3 + Fig. 7 + Fig. 8)
        (dict(case='AC_edge2',          topo='center120',      seam='edge2',      level='M1', wire_h=0.004, R_load=50.0,  sigma_L=base.SIG_AL, sigma_R=base.SIG_CF, sigma_B=base.SIG_AL),    f_dense_500),
        (dict(case='AC_center1',        topo='center120',      seam='center1',    level='M1', wire_h=0.004, R_load=50.0,  sigma_L=base.SIG_AL, sigma_R=base.SIG_CF, sigma_B=base.SIG_AL),    f_dense_300),
        (dict(case='AC_shift70_edge2',  topo='shift70',        seam='edge2',      level='M1', wire_h=0.004, R_load=50.0,  sigma_L=base.SIG_AL, sigma_R=base.SIG_CF, sigma_B=base.SIG_AL),    f_dense_500),
        (dict(case='ACA_double_edge2',  topo='double_edge2',   seam='edge2',      level='M1', wire_h=0.004, R_load=50.0,  sigma_L=base.SIG_AL, sigma_R=base.SIG_CF, sigma_B=base.SIG_AL),    f_dense_500),
        (dict(case='ACA_double_stagger',topo='double_stagger', seam='edge2',      level='M1', wire_h=0.004, R_load=50.0,  sigma_L=base.SIG_AL, sigma_R=base.SIG_CF, sigma_B=base.SIG_AL),    f_dense_500),
        # 5 plotted unseen holdout panels (Fig. 5)
        (dict(case='AC_edge2_Rc50m',    topo='center120',      seam='edge2',      level='M1', wire_h=0.004, R_load=50.0,  sigma_L=base.SIG_AL, sigma_R=base.SIG_CF, sigma_B=base.SIG_RC50),  f_hold_dense),
        (dict(case='AC_edge2_Rc500m',   topo='center120',      seam='edge2',      level='M1', wire_h=0.004, R_load=50.0,  sigma_L=base.SIG_AL, sigma_R=base.SIG_CF, sigma_B=base.SIG_RC500), f_hold_dense),
        (dict(case='AC_asym3',          topo='center120',      seam='asym3',      level='M1', wire_h=0.004, R_load=50.0,  sigma_L=base.SIG_AL, sigma_R=base.SIG_CF, sigma_B=base.SIG_AL),    f_hold_1_300),
        (dict(case='AC_edge2_h8mm',     topo='center120',      seam='edge2',      level='M1', wire_h=0.008, R_load=50.0,  sigma_L=base.SIG_AL, sigma_R=base.SIG_CF, sigma_B=base.SIG_AL),    f_hold_1_300),
        (dict(case='AC_edge2_R200',     topo='center120',      seam='edge2',      level='M1', wire_h=0.004, R_load=200.0, sigma_L=base.SIG_AL, sigma_R=base.SIG_CF, sigma_B=base.SIG_AL),    f_hold_1_300),
    ]

    new_jobs = []
    for meta, flist in specs:
        for f in flist:
            key = (meta['case'], meta['level'], int(round(f)))
            if key in existing_keys:
                continue
            existing_keys.add(key)
            new_jobs.append(dict(name=f'{meta["case"]}_{meta["level"]}_f{ftag_exact(f)}', f_Hz=f, **meta))

    print(f'LAUNCHING {len(new_jobs)} NEW DENSE FEKO SOLVES (24 parallel workers)...', flush=True)
    results = []
    if new_jobs:
        with ThreadPoolExecutor(max_workers=24) as pool:
            futs = [pool.submit(base.run_one, j) for j in new_jobs]
            for fut in as_completed(futs):
                results.append(fut.result())
        assert all(r['finished'] and r['returncode'] == 0 and r['connection_points'] == 4 for r in results)

        # Export S-parameters via POSTFEKO Lua for the new jobs only
        script = P / 'export_1p5mm_dense_sp.lua'
        script.write_text(base.LUA_HEADER + ''.join(f"export_one('field_1p5mm/{j['name']}')\n" for j in new_jobs), encoding='ascii')
        with (P / 'export_1p5mm_dense_sp.log').open('w') as h:
            import subprocess
            subprocess.run([base.POST, '--non-interactive', '--run-script', str(script)], cwd=P,
                           stdout=h, stderr=subprocess.STDOUT, check=True,
                           creationflags=subprocess.CREATE_NO_WINDOW)

        new_rows = []
        for j in new_jobs:
            new_rows.extend(base.parse_sp(j))
        merged = existing_rows + new_rows
    else:
        merged = existing_rows

    # Sort merged cleanly by (case, level, mode, f_Hz)
    merged.sort(key=lambda r: (r['case'], r['level'], r['mode'], float(r['f_Hz'])))
    with (P / 'feko_1p5mm_responses_dense.csv').open('w', newline='') as h:
        w = csv.DictWriter(h, fieldnames=list(merged[0]))
        w.writeheader()
        w.writerows(merged)

    base.save(P / 'feko_1p5mm_dense_summary.json', dict(
        new_solves=len(new_jobs),
        total_solves=len(merged) // 2,
        total_rows=len(merged),
        seconds=round(time.perf_counter() - tic, 2),
    ))
    print(f'DENSE FEKO COMPLETE: +{len(new_jobs)} new solves -> {len(merged)//2} total solves in {time.perf_counter()-tic:.1f}s', flush=True)


if __name__ == '__main__':
    main()
