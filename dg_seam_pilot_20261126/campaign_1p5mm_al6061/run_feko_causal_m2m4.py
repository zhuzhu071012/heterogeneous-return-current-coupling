"""Causal Double-Seam Control Experiment (Fixed bridge count=2, width=5mm, material=Al6061):
  - M2 (Aligned): Seam 1 @ x=80mm (y=+/-40mm), Seam 2 @ x=160mm (y=+/-40mm)
  - M4 (Shifted): Seam 1 @ x=80mm (y=+/-40mm), Seam 2 @ x=160mm (y=+/-10mm)

Runs on 64-core AMD EPYC 9654 (DESKTOP-730NDTB):
  1. 100-MHz explicit LZ=50 Ohm full-wave current exports for M2 and M4;
  2. 11-frequency (0.3 - 300 MHz) 8-port SP benchmark for M4 (M2 already in feko_1p5mm_responses_dense.csv).
"""
import os
for k in ('OMP_NUM_THREADS', 'MKL_NUM_THREADS', 'OPENBLAS_NUM_THREADS'):
    os.environ[k] = '1'
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import csv, gzip, subprocess, time
import numpy as np

import run_feko_1p5mm_all as base

P = Path(__file__).resolve().parent
FIELD = P / 'field_1p5mm_causal_m2m4'
FIELD.mkdir(exist_ok=True)

BRIDGES_EX = dict(base.BRIDGES)
BRIDGES_EX['inner2'] = [(-0.0125, -0.0075), (0.0075, 0.0125)]


def build_double_plate_mesh(s2_type):
    """Exact M1 double-seam mesh (matching ACA_double_edge2 & ACA_double_stagger identically)."""
    yy = np.round(np.linspace(-0.06, 0.06, 49), 12)
    xx = np.round(np.r_[
        np.linspace(0.0, 0.02, 5),
        np.linspace(0.02, 0.075, 12)[1:],
        [0.079, 0.080, 0.081],
        np.linspace(0.085, 0.155, 15),
        [0.159, 0.160, 0.161],
        np.linspace(0.165, 0.22, 12),
        np.linspace(0.22, 0.24, 5)[1:],
    ], 12)
    seams = [(0.079, 0.081, 'edge2'), (0.159, 0.161, s2_type)]
    pts = np.array([(x, y) for x in xx for y in yy])
    ny = len(yy)
    tris_by_label = {500: [], 501: [], 502: []}
    for i in range(len(xx) - 1):
        xc = 0.5 * (xx[i] + xx[i + 1])
        seam_hit = None
        for xL, xR, stype in seams:
            if xL < xc < xR:
                seam_hit = stype
                break
        for j in range(ny - 1):
            yc = 0.5 * (yy[j] + yy[j + 1])
            if seam_hit is not None:
                if not any(lo < yc < hi for lo, hi in BRIDGES_EX[seam_hit]):
                    continue
                lab = 502
            else:
                lab = 501 if (0.080 < xc < 0.160) else 500
            a = i * ny + j
            b = (i + 1) * ny + j
            tris_by_label[lab].append((a, b, b + 1))
            tris_by_label[lab].append((a, b + 1, a + 1))
    return pts, tris_by_label


def build_pre(name, s2_type, f_Hz, mode_kind='SP'):
    h_w = 0.004; R_load = 50.0
    sig_L, sig_R, sig_B = base.SIG_AL, base.SIG_CF, base.SIG_AL
    main_seg, gnd_seg = 64, 4

    lines = [f'** FEKO 1.5mm Causal Control ({mode_kind}): {name} f={f_Hz} Hz']
    ys = [-0.0111, -0.0089, 0.0089, 0.0111]
    for c, y in enumerate(ys):
        for k in range(main_seg + 1):
            lines.append(f'DP: C{c}P{k} : : : : : {0.02 + 0.2 * k / main_seg:.17g} : {y:.17g} : {h_w:.17g}')
        lines.extend(['IP: : : : : : .00055 : 1 : 1', f'LA: {100 + c}'])
        lines.extend(f'BL: C{c}P{k} : C{c}P{k + 1}' for k in range(main_seg))

    lines.append('IP: : : : : : .000055 : 1 : 1')
    for pair, cy in enumerate((-0.01, 0.01)):
        for side, kend in enumerate((0, main_seg)):
            x = 0.02 + 0.2 * side
            n = f'N{pair}{side}'
            lines.append(f'DP: {n} : : : : : {x:.17g} : {cy:.17g} : {h_w:.17g}')
            for leg in (0, 1):
                lab = 1 + 4 * pair + 2 * side + leg
                y = ys[2 * pair + leg]
                ids = [n]
                for k in (1, 2):
                    nm = f'A{lab}P{k}'
                    ids.append(nm)
                    lines.append(f'DP: {nm} : : : : : {x:.17g} : {cy + (y - cy) * k / 3:.17g} : {h_w:.17g}')
                ids.append(f'C{2 * pair + leg}P{kend}')
                for k in range(3):
                    lines.extend([f'LA: {lab if k == 1 else 900 + lab}', f'BL: {ids[k]} : {ids[k + 1]}'])
            ids = []
            glab = 700 + 2 * pair + side
            for k in range(gnd_seg):
                nm = f'G{pair}{side}P{k}'
                ids.append(nm)
                lines.append(f'DP: {nm} : : : : : {x:.17g} : {cy:.17g} : {h_w * k / gnd_seg:.17g}')
            ids.append(n)
            lines.append(f'LA: {glab}')
            lines.extend(f'BL: {ids[k]} : {ids[k + 1]}' for k in range(gnd_seg))

    pts, tris_by_label = build_double_plate_mesh(s2_type)
    surface = ['VV:2', 'ME: 0 : 0']
    for lab in (500, 501, 502):
        tlist = tris_by_label[lab]
        if not tlist:
            continue
        surface.append(f'LA: {lab}')
        for ia, ib, ic in tlist:
            a, b, cc = pts[ia], pts[ib], pts[ic]
            surface.extend([
                f'DR: - : - : - : 0 : : {a[0]:.17g} : {a[1]:.17g} : 0 : 0',
                f'  : : : : : : {b[0]:.17g} : {b[1]:.17g} : 0',
                f'  : : : : : : {cc[0]:.17g} : {cc[1]:.17g} : 0',
            ])
    cfm = FIELD / f'{name}_ground.cfm'
    cfm.write_bytes(gzip.compress(('\n'.join(surface) + '\n').encode('ascii'), mtime=0))

    lines.extend([
        f'IN   8 1055  "{cfm.name}"',
        'FP: 0 : 2',
        'EG: 1 : 0 : 0 : : : 1e-6 : : : : : : : 0',
        'PS: 0 : 0 : 3 : 1 : : 1',
        'CG: -1 : : -1',
        'DI: 0 : : -1 : : : 1 : : : : 0 : 1000',
        f'DI: LeftMat : -1 : 3 : : : : 1 : {sig_L:.12g} : 0',
        f'DI: RightMat : -1 : 3 : : : : 1 : {sig_R:.12g} : 0',
        f'DI: BondMat : -1 : 3 : : : : 1 : {sig_B:.12g} : 0',
        f'SK: 500 : 3 : -1 : LeftMat : : {base.T_G:.6f}',
        f'SK: 501 : 3 : -1 : RightMat : : {base.T_G:.6f}',
        f'SK: 502 : 3 : -1 : BondMat : : {base.T_G:.6f}',
        'PW: 0',
    ])
    if mode_kind == 'LD50':
        for lab in range(1, 9):
            lines.append(f'LZ: {lab} : 0 : : : : {R_load:.12g} : 0')
        lines.append('A1: 0 : 1 : 0 : : : 0.5 : 0')
        lines.append('A1: 1 : 2 : 0 : : : 0.5 : 0')
        lines.extend([
            f'FR: 1 : 0 : : : : {f_Hz:.17g}',
            'DA: 0 : 0 : 0 : 0 : 0',
            'OS: 1',
            'EN',
        ])
    else:
        for lab in range(1, 9):
            lines.append(f'A1: {0 if lab == 1 else 1} : {lab} : 0 : : : 1 : 0 : : : : {R_load:.12g}')
        lines.extend([
            f'FR: 1 : 0 : : : : {f_Hz:.17g}',
            'DA: 0 : 0 : 0 : 0 : 0',
            'SP: 1 : 1 : 0 : 0 : 1 : 1 : 1 : 1 : 1 : 1 : 1 : 1',
            'EN',
        ])
    return '\n'.join(lines) + '\n'


def run_job(spec):
    name, s2_type, f_Hz, mode_kind = spec
    stem = FIELD / name
    stem.with_suffix('.pre').write_text(build_pre(name, s2_type, f_Hz, mode_kind), encoding='ascii')
    t0 = time.time()
    cmd = [base.FEKO, name, '--execute-prefeko', '-np', '1', '--use-gpu', '0']
    with Path(str(stem) + '.launch.log').open('w') as h:
        proc = subprocess.Popen(cmd, cwd=FIELD, stdout=h, stderr=subprocess.STDOUT,
                                creationflags=subprocess.CREATE_NO_WINDOW)
        code = proc.wait()
    out = stem.with_suffix('.out').read_text(errors='replace') if stem.with_suffix('.out').exists() else ''
    ok = ('Finished:' in out) and (code == 0)
    print(f'CAUSAL {name}: code={code}, ok={ok}, {time.time()-t0:.1f}s', flush=True)
    return name, f_Hz, mode_kind, ok


def main():
    f_list = [0.3e6, 1e6, 3e6, 10e6, 30e6, 60e6, 100e6, 150e6, 200e6, 250e6, 300e6]
    jobs = [
        ('ACA_double_edge2_100M_LD50',  'edge2',  100e6, 'LD50'),
        ('ACA_double_shift2_100M_LD50', 'inner2', 100e6, 'LD50'),
    ]
    for f in f_list:
        tag = f'{int(f/1e3)}k' if f < 1e6 else f'{int(f/1e6)}M'
        jobs.append((f'ACA_double_shift2_SP_{tag}', 'inner2', f, 'SP'))

    with ThreadPoolExecutor(max_workers=8) as pool:
        res = list(pool.map(run_job, jobs))

    # Export S-parameters via postfeko for all SP jobs
    sp_stems = [name for name, _, mk, ok in res if mk == 'SP' and ok]
    lua = FIELD / 'export_m4_sp.lua'
    lua_lines = [base.LUA_HEADER]
    for st in sp_stems:
        lua_lines.append(f'export_one("{st}")')
    lua.write_text('\n'.join(lua_lines) + '\n', encoding='ascii')
    subprocess.run([base.POST, '--run-script', str(lua)], cwd=FIELD, check=True)

    # Parse all exported SP CSVs into feko_1p5mm_causal_m4_sp.csv
    rows = []
    for name, f_Hz, mk, ok in res:
        if mk != 'SP' or not ok:
            continue
        sp_csv = FIELD / f'{name}_sp.csv'
        parsed = base.parse_sp(sp_csv, 50.0)
        for mode in ('DM', 'CM'):
            r = dict(method='FEKO_SK', case='ACA_double_shift2', topo='double_shift2',
                     seam='inner2', level='M1', mode=mode, f_Hz=float(f_Hz),
                     wire_h=0.004, R_load=50.0, sigma_L=base.SIG_AL, sigma_R=base.SIG_CF, sigma_B=base.SIG_AL)
            for k, z in parsed[mode].items():
                r[k + '_real'] = float(z.real); r[k + '_imag'] = float(z.imag)
            rows.append(r)
    with (P / 'feko_1p5mm_causal_m4_sp.csv').open('w', newline='') as h:
        w = csv.DictWriter(h, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print('ALL CAUSAL M2/M4 FEKO JOBS COMPLETE!', len(rows), 'SP rows saved.', flush=True)


if __name__ == '__main__':
    main()
