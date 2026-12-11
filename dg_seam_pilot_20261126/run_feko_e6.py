"""Experiment E6 (FEKO reference): Broadband up to 500 MHz + Shifted-Seam & Multi-Seam (Al-CFRP-Al) benchmarks.

Cases (28 new FEKO M1 solves total, parallelized on DESKTOP-730NDTB):
  1. AC_edge2         (centered seam at x=120mm): 6 new pts (0.3, 3, 30, 200, 400, 500 MHz)
                      combined with Step 1 (1, 10, 100, 300 MHz) -> 10 pts spanning 0.3-500 MHz.
  2. AC_shift70_edge2 (eccentric seam at x=70mm, Al[0..69] + CFRP[71..240]): 8 pts (1..500 MHz).
  3. ACA_double_edge2 (3-panel Al-CFRP-Al, seams at x=80mm & x=160mm, both edge2): 8 pts (1..500 MHz).
  4. ACA_double_stagger (3-panel Al-CFRP-Al, x=80mm edge2 + x=160mm center1): 6 pts (1..500 MHz).
"""
import os
for k in ('OMP_NUM_THREADS', 'MKL_NUM_THREADS', 'OPENBLAS_NUM_THREADS'):
    os.environ[k] = '1'
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
import csv, gzip, json, platform, re, subprocess, time
import numpy as np
import psutil

assert platform.node().upper() == 'DESKTOP-730NDTB'

P = Path(__file__).resolve().parent
FIELD = P / 'field_e6'
FEKO = 'E:/software/Altair/2020/feko/bin/runfeko.exe'
POST = 'E:/software/Altair/2020/feko/bin/postfeko.exe'

LUA_HEADER = r'''local app=pf.GetApplication()
function export_one(stem)
 app:NewProject()
 app:OpenFile(stem..'.bof')
 local out=assert(io.open(stem..'_sp.csv','w'))
 out:write('frequency_Hz,parameter,real,imag\n')
 for _,c in ipairs(app.Models[1].Configurations:Items()) do
  for _,s in ipairs(c.SParameters:Items()) do
   local d=s:GetDataSet()
   for fi=1,#d.Axes[1] do
    for k=1,#d.Axes[2] do
     local v=d[fi][k].SParameter
     out:write(string.format('%.17g,"%s",%.17g,%.17g\n',d.Axes[1]:ValueAt(fi),tostring(d.Axes[2]:ValueAt(k)),v.re,v.im))
    end
   end
  end
 end
 out:close()
end
'''

BRIDGES = {
    'edge2': [(-0.0425, -0.0375), (0.0375, 0.0425)],
    'center1': [(-0.0025, 0.0025)],
}


def save(path, value):
    t = path.with_suffix(path.suffix + '.tmp')
    t.write_text(json.dumps(value, indent=2), encoding='utf-8')
    os.replace(t, path)


def build_plate_mesh_e6(case_name):
    yy = np.round(np.linspace(-0.06, 0.06, 49), 12)  # dy = 2.5 mm exactly

    if case_name == 'AC_edge2':
        x_left = np.round(np.r_[np.linspace(0.0, 0.02, 5), np.linspace(0.02, 0.115, 20)[1:], 0.119], 12)
        x_right = np.round(np.r_[0.121, np.linspace(0.125, 0.22, 20), np.linspace(0.22, 0.24, 5)[1:]], 12)
        xx = np.r_[x_left, 0.120, x_right]
        seams = [(0.119, 0.121, 'edge2')]
        panel_fn = lambda xc: 500 if xc < 0.120 else 501  # 500=Al, 501=CFRP

    elif case_name == 'AC_shift70_edge2':
        xx = np.round(np.r_[
            np.linspace(0.0, 0.02, 5),
            np.linspace(0.02, 0.065, 10)[1:],
            [0.069, 0.070, 0.071],
            np.linspace(0.075, 0.22, 30),
            np.linspace(0.22, 0.24, 5)[1:],
        ], 12)
        seams = [(0.069, 0.071, 'edge2')]
        panel_fn = lambda xc: 500 if xc < 0.070 else 501  # Al [0..69], CFRP [71..240]

    elif case_name in ('ACA_double_edge2', 'ACA_double_stagger'):
        xx = np.round(np.r_[
            np.linspace(0.0, 0.02, 5),
            np.linspace(0.02, 0.075, 12)[1:],
            [0.079, 0.080, 0.081],
            np.linspace(0.085, 0.155, 15),
            [0.159, 0.160, 0.161],
            np.linspace(0.165, 0.22, 12),
            np.linspace(0.22, 0.24, 5)[1:],
        ], 12)
        s2 = 'edge2' if case_name == 'ACA_double_edge2' else 'center1'
        seams = [(0.079, 0.081, 'edge2'), (0.159, 0.161, s2)]
        panel_fn = lambda xc: 501 if (0.080 < xc < 0.160) else 500  # Al - CFRP - Al

    else:
        raise ValueError(case_name)

    assert np.all(np.diff(xx) > 1e-9), (case_name, xx)
    pts = np.array([(x, y) for x in xx for y in yy])
    ny = len(yy)
    for x0 in (0.02, 0.22):
        for y0 in (-0.01, 0.01):
            ids = np.flatnonzero(np.linalg.norm(pts - [x0, y0], axis=1) < 1e-12)
            assert len(ids) == 1, (case_name, x0, y0, len(ids))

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
                if not any(lo < yc < hi for lo, hi in BRIDGES[seam_hit]):
                    continue
                lab = 502
            else:
                lab = panel_fn(xc)
            a = i * ny + j
            b = (i + 1) * ny + j
            tris_by_label[lab].append((a, b, b + 1))
            tris_by_label[lab].append((a, b + 1, a + 1))
    return pts, tris_by_label


def build_input(job):
    h_w = 0.004
    R_load = 50.0
    main_seg = 64
    gnd_seg = 4

    lines = [f'** E6 Broadband/Multi-Seam: {job["case"]} f={job["f_Hz"]} Hz']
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

    pts, tris_by_label = build_plate_mesh_e6(job['case'])
    surface = ['VV:2', 'ME: 0 : 0']
    ntri = 0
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
            ntri += 1
    cfm = FIELD / f'{job["name"]}_ground.cfm'
    cfm.write_bytes(gzip.compress(('\n'.join(surface) + '\n').encode('ascii'), mtime=0))

    lines.extend([
        f'IN   8 1055  "{cfm.name}"',
        'FP: 0 : 2',
        'EG: 1 : 0 : 0 : : : 1e-6 : : : : : : : 0',
        'PS: 0 : 0 : 3 : 1 : : 1',
        'CG: -1 : : -1',
        'DI: 0 : : -1 : : : 1 : : : : 0 : 1000',
        'DI: AlMat : -1 : 3 : : : : 1 : 35000000 : 0',
        'DI: CfrpMat : -1 : 3 : : : : 1 : 16500 : 0',
        'DI: BondMat : -1 : 3 : : : : 1 : 35000000 : 0',
        'SK: 500 : 3 : -1 : AlMat : : .0013',
        'SK: 501 : 3 : -1 : CfrpMat : : .0013',
        'SK: 502 : 3 : -1 : BondMat : : .0013',
        'PW: 0',
    ])
    for lab in range(1, 9):
        lines.append(f'A1: {0 if lab == 1 else 1} : {lab} : 0 : : : {1 if lab <= 2 else 0} : 0 : : : : {R_load:.12g}')
    lines.extend([
        f'FR: 1 : 0 : : : : {job["f_Hz"]:.17g}',
        f'SP: : : : : : {R_load:.12g}',
        'DA: : : : : 0',
        'EN',
    ])
    return '\n'.join(lines) + '\n', ntri


def run_one(job):
    stem = FIELD / job['name']
    pre = stem.with_suffix('.pre')
    text, ntri = build_input(job)
    pre.write_text(text, encoding='ascii')
    start = time.time()
    cmd = [FEKO, job['name'], '--execute-prefeko', '-np', '1', '--use-gpu', '0']
    with Path(str(stem) + '.launch.log').open('w') as h:
        proc = subprocess.Popen(cmd, cwd=FIELD, stdout=h, stderr=subprocess.STDOUT,
                                creationflags=subprocess.CREATE_NO_WINDOW)
        code = proc.wait()
    out = stem.with_suffix('.out').read_text(errors='replace') if stem.with_suffix('.out').exists() else ''
    cond = re.findall(r'Condition number of the matrix:\s*([0-9.E+-]+)', out)
    nbf = re.findall(r'Number of basis funct\. for MoM:\s*(\d+)', out)
    nconn = re.findall(r'Number of connection points:\s*(\d+)', out)
    res = dict(
        **job,
        triangles=ntri,
        unknowns=int(nbf[0]) if nbf else 0,
        connection_points=int(nconn[0]) if nconn else 0,
        cond=float(cond[0]) if cond else None,
        seconds=round(time.time() - start, 2),
        returncode=code,
        finished='Finished:' in out,
    )
    print('FEKO_E6', json.dumps(res), flush=True)
    return res


def export_sp(jobs):
    script = P / 'export_e6_sp.lua'
    script.write_text(LUA_HEADER + ''.join(f"export_one('field_e6/{j['name']}')\n" for j in jobs), encoding='ascii')
    with (P / 'export_e6_sp.log').open('w') as h:
        subprocess.run([POST, '--non-interactive', '--run-script', str(script)], cwd=P,
                       stdout=h, stderr=subprocess.STDOUT, check=True,
                       creationflags=subprocess.CREATE_NO_WINDOW)


def parse_sp(job):
    R_load = 50.0
    S = np.zeros((8, 2), complex)
    seen = set()
    with (FIELD / f'{job["name"]}_sp.csv').open() as h:
        for r in csv.DictReader(h):
            a, b = map(int, re.findall(r'\d+', r['parameter']))
            S[a - 1, b - 1] = complex(float(r['real']), float(r['imag']))
            seen.add((a, b))
    assert len(seen) == 16
    rows = []
    for mode in ('DM', 'CM'):
        e = np.zeros(8)
        e[:2] = [-0.5, 0.5] if mode == 'DM' else [0.5, 0.5]
        v = 0.5 * (e + S @ e[:2])
        i = (e - v) / R_load
        vd = v[1] - v[0]
        vc = 0.5 * (v[0] + v[1])
        den = vd if mode == 'DM' else vc
        Zin = den / ((i[1] - i[0]) / 2.0 if mode == 'DM' else (i[0] + i[1]))
        vals = dict(drive_d=vd, drive_c=vc, Zin=Zin)
        for name, k in [('NEXT', 4), ('FEXT', 6), ('through', 2)]:
            vals[name + '_d'] = (v[k + 1] - v[k]) / den
            vals[name + '_c'] = 0.5 * (v[k + 1] + v[k]) / den
        row = dict(method='FEKO_SK', case=job['case'], mode=mode, f_Hz=job['f_Hz'])
        for k, z in vals.items():
            row[k + '_real'] = float(z.real)
            row[k + '_imag'] = float(z.imag)
        rows.append(row)
    return rows


def ftag(f):
    if f < 1e6:
        return f'{int(round(f / 1e3))}k'
    return f'{int(round(f / 1e6))}M'


def main():
    FIELD.mkdir(exist_ok=True)
    assert psutil.virtual_memory().available > 32 * 2**30
    tic = time.perf_counter()

    specs = [
        # AC_edge2: 6 new pts (combined with Step 1 1,10,100,300 MHz -> 10 pts across 0.3-500 MHz)
        ('AC_edge2',          [0.3e6, 3e6, 30e6, 200e6, 400e6, 500e6]),
        # Shifted eccentric seam at x=70mm (breaks NEXT/FEXT symmetry)
        ('AC_shift70_edge2',  [1e6, 10e6, 30e6, 100e6, 200e6, 300e6, 400e6, 500e6]),
        # 3-panel Al-CFRP-Al double seam (both edge2 at x=80mm and x=160mm)
        ('ACA_double_edge2',  [1e6, 10e6, 30e6, 100e6, 200e6, 300e6, 400e6, 500e6]),
        # 3-panel Al-CFRP-Al staggered double seam (x=80mm edge2 + x=160mm center1)
        ('ACA_double_stagger',[1e6, 10e6, 100e6, 200e6, 300e6, 500e6]),
    ]
    jobs = [dict(name=f'{c}_f{ftag(f)}', case=c, f_Hz=f) for c, flist in specs for f in flist]

    results = []
    with ThreadPoolExecutor(max_workers=15) as pool:
        futs = [pool.submit(run_one, j) for j in jobs]
        for fut in as_completed(futs):
            results.append(fut.result())
    save(P / 'feko_e6_results.json', results)
    assert all(r['finished'] and r['returncode'] == 0 and r['connection_points'] == 4 for r in results)

    export_sp(jobs)
    allrows = []
    for j in jobs:
        allrows.extend(parse_sp(j))
    with (P / 'feko_e6_responses.csv').open('w', newline='') as h:
        w = csv.DictWriter(h, fieldnames=list(allrows[0]))
        w.writeheader()
        w.writerows(allrows)

    save(P / 'feko_e6_complete.json', dict(
        solves=len(results), rows=len(allrows), seconds=round(time.perf_counter() - tic, 2)
    ))
    print('FEKO E6 COMPLETE', len(allrows), round(time.perf_counter() - tic, 2), 's', flush=True)


if __name__ == '__main__':
    main()
