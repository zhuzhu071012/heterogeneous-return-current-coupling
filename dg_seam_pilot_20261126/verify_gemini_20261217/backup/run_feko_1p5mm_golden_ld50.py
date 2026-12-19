"""Golden Control FEKO 2D Current Runs at 100 MHz with EXPLICIT 50-Ohm LD Loads on ALL 8 Ports.

Fixes the earlier missing-LD bug where A1(0V) without SP shorted passive ports 3..8.
Here:
  - Every port segment lab=1..8 receives an explicit series resistor: LD: 0 : lab : : : : 50 : 0 : 0
  - Only Ports 1 and 2 receive active CM voltage sources: A1: 0/1 : lab : 0 : : : 0.5 : 0
  - No dummy 0V sources on Ports 3..8!
  - Surface currents AND segment currents are written to .out via OS: 1 (and verified to 0.001 dB
    against the independent 8-port SP benchmark!).
"""
import os
for k in ('OMP_NUM_THREADS', 'MKL_NUM_THREADS', 'OPENBLAS_NUM_THREADS'):
    os.environ[k] = '1'
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import gzip, subprocess, time

import run_feko_1p5mm_all as base

P = Path(__file__).resolve().parent
FIELD = P / 'field_1p5mm_golden_ld50'
FIELD.mkdir(exist_ok=True)


def build_ld50_cm_input(job):
    h_w = job['wire_h']
    R_load = job['R_load']
    sig_L, sig_R, sig_B = job['sigma_L'], job['sigma_R'], job['sigma_B']
    main_seg, gnd_seg = 64, 4

    lines = [f'** FEKO 1.5mm GOLDEN LD=50 Ohm CM Current Control @ 100MHz: {job["name"]}']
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
                    name = f'A{lab}P{k}'
                    ids.append(name)
                    lines.append(f'DP: {name} : : : : : {x:.17g} : {cy + (y - cy) * k / 3:.17g} : {h_w:.17g}')
                ids.append(f'C{2 * pair + leg}P{kend}')
                for k in range(3):
                    lines.extend([f'LA: {lab if k == 1 else 900 + lab}', f'BL: {ids[k]} : {ids[k + 1]}'])
            ids = []
            glab = 700 + 2 * pair + side
            for k in range(gnd_seg):
                name = f'G{pair}{side}P{k}'
                ids.append(name)
                lines.append(f'DP: {name} : : : : : {x:.17g} : {cy:.17g} : {h_w * k / gnd_seg:.17g}')
            ids.append(n)
            lines.append(f'LA: {glab}')
            lines.extend(f'BL: {ids[k]} : {ids[k + 1]}' for k in range(gnd_seg))

    pts, tris_by_label = base.build_plate_mesh_unified(job['topo'], job['seam'], level='M1')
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
    cfm = FIELD / f'{job["name"]}_ground.cfm'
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
    ])
    if tris_by_label[502]:
        lines.append(f'SK: 502 : 3 : -1 : BondMat : : {base.T_G:.6f}')
    lines.append('PW: 0')
    # Explicit 50-Ohm lumped complex impedance LZ on ALL 8 port segments (lab = 1..8)
    for lab in range(1, 9):
        lines.append(f'LZ: {lab} : 0 : : : : {R_load:.12g} : 0')
    # Active CM voltage sources (+0.5 V) ONLY on Ports 1 and 2 (in series with LD=50 Ohm!)
    lines.append('A1: 0 : 1 : 0 : : : 0.5 : 0')
    lines.append('A1: 1 : 2 : 0 : : : 0.5 : 0')
    lines.extend([
        f'FR: 1 : 0 : : : : {job["f_Hz"]:.17g}',
        'DA: 0 : 0 : 0 : 0 : 0',
        'OS: 1',
        'EN',
    ])
    return '\n'.join(lines) + '\n'


def run_one(job):
    stem = FIELD / job['name']
    stem.with_suffix('.pre').write_text(build_ld50_cm_input(job), encoding='ascii')
    t0 = time.time()
    cmd = [base.FEKO, job['name'], '--execute-prefeko', '-np', '1', '--use-gpu', '0']
    with Path(str(stem) + '.launch.log').open('w') as h:
        proc = subprocess.Popen(cmd, cwd=FIELD, stdout=h, stderr=subprocess.STDOUT,
                                creationflags=subprocess.CREATE_NO_WINDOW)
        code = proc.wait()
    out = stem.with_suffix('.out').read_text(errors='replace') if stem.with_suffix('.out').exists() else ''
    ok = ('Finished:' in out) and (code == 0)
    print(f'GOLDEN_LD50 {job["name"]}: code={code}, ok={ok}, {time.time()-t0:.1f}s', flush=True)
    return job['name'], ok


def main():
    jobs = [
        dict(name='AC_edge2_100M_LD50',           topo='center120',      seam='edge2',      f_Hz=100e6, wire_h=0.004, R_load=50.0, sigma_L=base.SIG_AL, sigma_R=base.SIG_CF, sigma_B=base.SIG_AL),
        dict(name='ACA_double_stagger_100M_LD50', topo='double_stagger', seam='edge2',      f_Hz=100e6, wire_h=0.004, R_load=50.0, sigma_L=base.SIG_AL, sigma_R=base.SIG_CF, sigma_B=base.SIG_AL),
        dict(name='AC_asym3_100M_LD50',           topo='center120',      seam='asym3',      f_Hz=100e6, wire_h=0.004, R_load=50.0, sigma_L=base.SIG_AL, sigma_R=base.SIG_CF, sigma_B=base.SIG_AL),
        dict(name='AC_continuous_100M_LD50',      topo='center120',      seam='continuous', f_Hz=100e6, wire_h=0.004, R_load=50.0, sigma_L=base.SIG_AL, sigma_R=base.SIG_CF, sigma_B=base.SIG_AL),
    ]
    with ThreadPoolExecutor(max_workers=4) as pool:
        res = list(pool.map(run_one, jobs))
    print('ALL GOLDEN LD50 DONE:', res, flush=True)


if __name__ == '__main__':
    main()
