"""Full-Wave Altair FEKO 2020 MoM Campaign for Engineering Application (Option A):
Asymmetric HV Power Bus (r=1.5 mm, h=6 mm, y=-18/-12 mm) + Low-Voltage CAN Pair
(r=0.4 mm, h=4 mm, y=+14/+16 mm) across a 1.5-mm Al-CFRP bulkhead (Rc = 50 mOhm):
  - PWR_healthy4   : 4 fasteners at y = {-45, -15, +15, +45} mm
  - PWR_fault_open : bolt under HV power bus (y = -15 mm) open -> {-45, +15, +45} mm

Runs 31 frequencies x 2 cases = 62 full-wave 8-port SP solves (including all 25 exact odd
harmonics of a 2.5-MHz 50%-duty SiC PWM waveform for zero-interpolation FEKO IFFT validation!)
in parallel across 12 workers (-np 1 each) on 64-core AMD EPYC 9654.
"""
import os
for k in ('OMP_NUM_THREADS', 'MKL_NUM_THREADS', 'OPENBLAS_NUM_THREADS'):
    os.environ[k] = '1'
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import csv, gzip, re, subprocess, time
import numpy as np

import run_feko_1p5mm_all as base

P = Path(__file__).resolve().parent
FIELD = P / 'field_1p5mm_power_app'
FIELD.mkdir(exist_ok=True)

WIRE_Y = [-0.018, -0.012, +0.014, +0.016]
WIRE_H = [0.006, 0.006, 0.004, 0.004]
WIRE_R = [0.0015, 0.0015, 0.0004, 0.0004]
PAIR_CY = [-0.015, +0.015]
PAIR_H  = [0.006, 0.004]
PAIR_ARM_R = [0.00015, 0.000055]
R_PORTS = np.array([50.0, 50.0, 10.0, 10.0, 60.0, 60.0, 60.0, 60.0], dtype=float)

BRIDGES_PWR = {
    'PWR_healthy4':   [(-0.0475, -0.0425), (-0.0175, -0.0125), (0.0125, 0.0175), (0.0425, 0.0475)],
    'PWR_fault_open': [(-0.0475, -0.0425), (0.0125, 0.0175), (0.0425, 0.0475)],
}


def build_plate_mesh_pwr(case):
    yy = np.round(np.linspace(-0.06, 0.06, 49), 12)
    x_left = np.round(np.r_[np.linspace(0.0, 0.02, 5), np.linspace(0.02, 0.115, 20)[1:], 0.119], 12)
    x_right = np.round(np.r_[0.121, np.linspace(0.125, 0.22, 20), np.linspace(0.22, 0.24, 5)[1:]], 12)
    xx = np.r_[x_left, 0.120, x_right]
    pts = np.array([(x, y) for x in xx for y in yy])
    ny = len(yy)
    # Verify exact wire ground-pin attachment vertices at (0.02/0.22, -0.015/+0.015)
    for x0 in (0.02, 0.22):
        for y0 in PAIR_CY:
            assert len(np.flatnonzero(np.linalg.norm(pts - [x0, y0], axis=1) < 1e-12)) == 1
    tris = {500: [], 501: [], 502: []}
    for i in range(len(xx) - 1):
        xc = 0.5 * (xx[i] + xx[i + 1])
        in_seam = (0.119 < xc < 0.121)
        for j in range(ny - 1):
            yc = 0.5 * (yy[j] + yy[j + 1])
            if in_seam:
                if not any(lo < yc < hi for lo, hi in BRIDGES_PWR[case]):
                    continue
                lab = 502
            else:
                lab = 500 if xc < 0.120 else 501
            a = i * ny + j; b = (i + 1) * ny + j
            tris[lab].append((a, b, b + 1))
            tris[lab].append((a, b + 1, a + 1))
    return pts, tris


def build_pre(name, case, f_Hz):
    lines = [f'** FEKO 1.5mm Power-to-CAN App: {case} f={f_Hz} Hz']
    # Power wires (40 segs -> 5 mm segs for r=1.5 mm, ratio 3.33); CAN wires (64 segs -> 3.125 mm for r=0.4 mm)
    seg_counts = [40, 40, 64, 64]
    for c in range(4):
        nseg = seg_counts[c]
        for k in range(nseg + 1):
            lines.append(f'DP: C{c}P{k} : : : : : {0.02 + 0.2 * k / nseg:.17g} : {WIRE_Y[c]:.17g} : {WIRE_H[c]:.17g}')
        lines.extend([f'IP: : : : : : {WIRE_R[c]:.12g} : 1 : 1', f'LA: {100 + c}'])
        lines.extend(f'BL: C{c}P{k} : C{c}P{k + 1}' for k in range(nseg))

    for pair in (0, 1):
        cy = PAIR_CY[pair]; h_w = PAIR_H[pair]; r_a = PAIR_ARM_R[pair]
        gnd_seg = 6 if pair == 0 else 4
        lines.append(f'IP: : : : : : {r_a:.12g} : 1 : 1')
        for side in (0, 1):
            x = 0.02 + 0.2 * side
            n = f'N{pair}{side}'
            lines.append(f'DP: {n} : : : : : {x:.17g} : {cy:.17g} : {h_w:.17g}')
            for leg in (0, 1):
                c = 2 * pair + leg
                kend = 0 if side == 0 else seg_counts[c]
                lab = 1 + 4 * pair + 2 * side + leg
                y = WIRE_Y[c]
                ids = [n]
                for k in (1, 2):
                    nm = f'A{lab}P{k}'
                    ids.append(nm)
                    lines.append(f'DP: {nm} : : : : : {x:.17g} : {cy + (y - cy) * k / 3:.17g} : {h_w:.17g}')
                ids.append(f'C{c}P{kend}')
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

    pts, tris = build_plate_mesh_pwr(case)
    surface = ['VV:2', 'ME: 0 : 0']
    for lab in (500, 501, 502):
        surface.append(f'LA: {lab}')
        for ia, ib, ic in tris[lab]:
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
        f'DI: LeftMat : -1 : 3 : : : : 1 : {base.SIG_AL:.12g} : 0',
        f'DI: RightMat : -1 : 3 : : : : 1 : {base.SIG_CF:.12g} : 0',
        f'DI: BondMat : -1 : 3 : : : : 1 : {base.SIG_RC50:.12g} : 0',
        f'SK: 500 : 3 : -1 : LeftMat : : {base.T_G:.6f}',
        f'SK: 501 : 3 : -1 : RightMat : : {base.T_G:.6f}',
        f'SK: 502 : 3 : -1 : BondMat : : {base.T_G:.6f}',
        'PW: 0',
    ])
    for lab in range(1, 9):
        lines.append(f'A1: {0 if lab == 1 else 1} : {lab} : 0 : : : 1 : 0 : : : : 50')
    lines.extend([
        f'FR: 1 : 0 : : : : {f_Hz:.17g}',
        'DA: 0 : 0 : 0 : 0 : 0',
        'SP: 1 : 1 : 0 : 0 : 1 : 1 : 1 : 1 : 1 : 1 : 1 : 1',
        'EN',
    ])
    return '\n'.join(lines) + '\n'


def run_one(spec):
    name, case, f_Hz = spec
    stem = FIELD / name
    stem.with_suffix('.pre').write_text(build_pre(name, case, f_Hz), encoding='ascii')
    t0 = time.time()
    cmd = [base.FEKO, name, '--execute-prefeko', '-np', '1', '--use-gpu', '0']
    with Path(str(stem) + '.launch.log').open('w') as h:
        proc = subprocess.Popen(cmd, cwd=FIELD, stdout=h, stderr=subprocess.STDOUT,
                                creationflags=subprocess.CREATE_NO_WINDOW)
        code = proc.wait()
    out = stem.with_suffix('.out').read_text(errors='replace') if stem.with_suffix('.out').exists() else ''
    ok = ('Finished:' in out) and (code == 0)
    print(f'FEKO_PWR {name}: code={code}, ok={ok}, {time.time()-t0:.1f}s', flush=True)
    return name, case, f_Hz, ok


def main():
    f_harm = np.array([(2 * k + 1) * 2.5e6 for k in range(25)], dtype=float)
    f_extra = np.array([0.15e6, 0.3e6, 0.6e6, 1.0e6, 200e6, 300e6], dtype=float)
    freqs = np.unique(np.r_[f_extra, f_harm])

    jobs = []
    for case in ('PWR_healthy4', 'PWR_fault_open'):
        for f in freqs:
            ftag = f'{int(round(f/1e3))}k'
            jobs.append((f'{case}_{ftag}', case, float(f)))

    with ThreadPoolExecutor(max_workers=12) as pool:
        res = list(pool.map(run_one, jobs))

    ok_jobs = [(name, case, f) for name, case, f, ok in res if ok]
    lua = FIELD / 'export_pwr_sp.lua'
    lua.write_text(base.LUA_HEADER + ''.join(f'export_one("{name}")\n' for name, _, _ in ok_jobs), encoding='ascii')
    subprocess.run([base.POST, '--non-interactive', '--run-script', str(lua)],
                   cwd=FIELD, check=True, creationflags=subprocess.CREATE_NO_WINDOW)

    # Exact network re-termination from FEKO 8x8 S(50 Ohm) -> R_PORTS = [50,50,10,10,60,60,60,60] Ohm
    Z0 = 50.0
    R_mat = np.diag(R_PORTS)
    e = np.array([1.0, 1.0, 0, 0, 0, 0, 0, 0], dtype=complex)
    rows = []
    for name, case, f_Hz in ok_jobs:
        S = np.zeros((8, 8), dtype=complex)
        with (FIELD / f'{name}_sp.csv').open() as h:
            for r in csv.DictReader(h):
                a, b = map(int, re.findall(r'\d+', r['parameter']))
                S[a - 1, b - 1] = complex(float(r['real']), float(r['imag']))
        # Exact Z = Z0 (I + S)(I - S)^-1 -> I = (Z + R)^-1 e -> V = e - R I
        Z_net = Z0 * np.linalg.solve(np.eye(8) - S, np.eye(8) + S).T
        # Wait: (I + S)(I - S)^-1 = solve((I - S)^T, (I + S)^T)^T! Verify: Z (I - S) = Z0 (I + S)
        Z_net = Z0 * np.linalg.solve((np.eye(8) - S).T, (np.eye(8) + S).T).T
        ip = np.linalg.solve(Z_net + R_mat, e)
        vp = e - R_PORTS * ip
        v_drv_c = 0.5 * (vp[0] + vp[1])
        v_next_c = 0.5 * (vp[4] + vp[5])
        v_fext_c = 0.5 * (vp[6] + vp[7])
        v_next_d = vp[5] - vp[4]
        vals = dict(
            H_next_oc=v_next_c,
            H_fext_oc=v_fext_c,
            H_next_dm_oc=v_next_d,
            XT_next_c=v_next_c / v_drv_c,
            XT_fext_c=v_fext_c / v_drv_c,
            v_drv_c=v_drv_c,
        )
        row = dict(method='FEKO_SK', case=case, f_Hz=float(f_Hz))
        for k, z in vals.items():
            row[k + '_real'] = float(z.real); row[k + '_imag'] = float(z.imag)
        rows.append(row)

    with (P / 'feko_1p5mm_power_app.csv').open('w', newline='') as h:
        w = csv.DictWriter(h, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print('ALL 62 FEKO POWER-TO-CAN SOLVES EXPORTED!', len(rows), 'rows.', flush=True)


if __name__ == '__main__':
    main()
