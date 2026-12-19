"""Smoke test + full 5-case FEKO 2D surface current export at 100 MHz (CM excitation)."""
import os
for k in ('OMP_NUM_THREADS', 'MKL_NUM_THREADS', 'OPENBLAS_NUM_THREADS'):
    os.environ[k] = '1'
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
import re, subprocess, time
import numpy as np

import run_feko_1p5mm_all as base

P = Path(__file__).resolve().parent
FIELD = P / 'field_1p5mm_currents'
FIELD.mkdir(exist_ok=True)


def build_cm_current_input(job):
    """Exact same geometry & SIBC as run_feko_1p5mm_all, but simultaneous CM drive + OS export."""
    h_w = job['wire_h']
    R_load = job['R_load']
    sig_L, sig_R, sig_B = job['sigma_L'], job['sigma_R'], job['sigma_B']
    main_seg, gnd_seg = 64, 4

    lines = [f'** FEKO 1.5mm CM Current Map @ 100MHz: {job["name"]}']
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
    import gzip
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
    # Simultaneous CM excitation: +0.5 V on ports 1 & 2, 0 V on ports 3..8, all with R_load = 50 Ohm
    for lab in range(1, 9):
        amp = 0.5 if lab <= 2 else 0.0
        lines.append(f'A1: {0 if lab == 1 else 1} : {lab} : 0 : : : {amp:.6g} : 0 : : : : {R_load:.12g}')
    lines.extend([
        f'FR: 1 : 0 : : : : {job["f_Hz"]:.17g}',
        'DA: 0 : 0 : 1 : 0 : 0',
        'OS: 1',
        'EN',
    ])
    return '\n'.join(lines) + '\n'


def run_current_job(job):
    stem = FIELD / job['name']
    stem.with_suffix('.pre').write_text(build_cm_current_input(job), encoding='ascii')
    t0 = time.time()
    cmd = [base.FEKO, job['name'], '--execute-prefeko', '-np', '1', '--use-gpu', '0']
    with Path(str(stem) + '.launch.log').open('w') as h:
        proc = subprocess.Popen(cmd, cwd=FIELD, stdout=h, stderr=subprocess.STDOUT,
                                creationflags=subprocess.CREATE_NO_WINDOW)
        code = proc.wait()
    out = stem.with_suffix('.out').read_text(errors='replace') if stem.with_suffix('.out').exists() else ''
    os_file = stem.with_suffix('.os')
    ok = ('Finished:' in out) and (code == 0) and os_file.exists()
    print(f'FEKO_CUR {job["name"]}: code={code}, os_exists={os_file.exists()}, '
          f'os_bytes={os_file.stat().st_size if os_file.exists() else 0}, {time.time()-t0:.1f}s', flush=True)
    return job['name'], ok


def parse_os_file(path):
    """Parse Altair FEKO ASCII .os surface-current file -> (x, y, z, Jx, Jy, Jz)."""
    xs, ys, zs, jx, jy, jz = [], [], [], [], [], []
    for line in Path(path).read_text(errors='replace').splitlines():
        s = line.strip()
        if not s or s.startswith('#') or s.startswith('*'):
            continue
        parts = s.split()
        # FEKO .os surface current lines have 11 or 12+ numeric columns:
        # idx/label, x, y, z, Re(Jx), Im(Jx), Re(Jy), Im(Jy), Re(Jz), Im(Jz), ...
        # or x, y, z, Re(Jx), Im(Jx), Re(Jy), Im(Jy), Re(Jz), Im(Jz), area
        if len(parts) >= 9:
            try:
                vals = [float(p) for p in parts]
            except ValueError:
                continue
            # Detect whether first column is integer triangle index or x coordinate
            if len(vals) >= 10 and abs(vals[0] - round(vals[0])) < 1e-9 and vals[0] >= 1 and abs(vals[3]) < 1e-4:
                x, y, z = vals[1], vals[2], vals[3]
                c_off = 4
            elif abs(vals[2]) < 1e-4:
                x, y, z = vals[0], vals[1], vals[2]
                c_off = 3
            else:
                continue
            if c_off + 6 <= len(vals):
                xs.append(x); ys.append(y); zs.append(z)
                jx.append(complex(vals[c_off], vals[c_off + 1]))
                jy.append(complex(vals[c_off + 2], vals[c_off + 3]))
                jz.append(complex(vals[c_off + 4], vals[c_off + 5]))
    return (np.array(xs), np.array(ys), np.array(zs),
            np.array(jx), np.array(jy), np.array(jz))


def main():
    jobs = [
        dict(name='AC_continuous_100M_J',     topo='center120',      seam='continuous', f_Hz=100e6, wire_h=0.004, R_load=50.0, sigma_L=base.SIG_AL, sigma_R=base.SIG_CF, sigma_B=base.SIG_AL),
        dict(name='AC_edge2_100M_J',          topo='center120',      seam='edge2',      f_Hz=100e6, wire_h=0.004, R_load=50.0, sigma_L=base.SIG_AL, sigma_R=base.SIG_CF, sigma_B=base.SIG_AL),
        dict(name='AC_asym3_100M_J',          topo='center120',      seam='asym3',      f_Hz=100e6, wire_h=0.004, R_load=50.0, sigma_L=base.SIG_AL, sigma_R=base.SIG_CF, sigma_B=base.SIG_AL),
        dict(name='AC_shift70_edge2_100M_J',  topo='shift70',        seam='edge2',      f_Hz=100e6, wire_h=0.004, R_load=50.0, sigma_L=base.SIG_AL, sigma_R=base.SIG_CF, sigma_B=base.SIG_AL),
        dict(name='ACA_double_stagger_100M_J',topo='double_stagger', seam='edge2',      f_Hz=100e6, wire_h=0.004, R_load=50.0, sigma_L=base.SIG_AL, sigma_R=base.SIG_CF, sigma_B=base.SIG_AL),
    ]
    with ThreadPoolExecutor(max_workers=5) as pool:
        res = list(pool.map(run_current_job, jobs))

    # Print first 20 lines of one .os file so we can verify exact column format
    sample_os = FIELD / 'AC_edge2_100M_J.os'
    if sample_os.exists():
        print('=== SAMPLE .os HEADER ===')
        for ln in sample_os.read_text(errors='replace').splitlines()[:25]:
            print(' ', ln)

    out_dict = {}
    for j in jobs:
        os_path = FIELD / f'{j["name"]}.os'
        if os_path.exists():
            x, y, z, jx, jy, jz = parse_os_file(os_path)
            print(f'PARSED {j["name"]}: {len(x)} triangles, max|J|={np.max(np.sqrt(np.abs(jx)**2+np.abs(jy)**2)) if len(x) else 0:.4g}')
            tag = j['name'].replace('_J', '')
            out_dict[tag + '_x'] = x
            out_dict[tag + '_y'] = y
            out_dict[tag + '_Jx'] = jx
            out_dict[tag + '_Jy'] = jy
    np.savez_compressed(P / 'feko_1p5mm_current_maps.npz', **out_dict)
    print('SAVED feko_1p5mm_current_maps.npz with keys:', sorted(out_dict.keys()))


if __name__ == '__main__':
    main()
