"""Unified 158-Solve Full-Wave FEKO MoM Benchmark Suite (t_g = 1.5 mm, 6061-T6 Al = 24 MS/m).

1:1 physically aligned with the domestic 1.5 mm standard-stock E7 VNA test coupon:
  - Plate thickness: t_g = 1.5 mm (SK mode 3 two-sided thin-sheet SIBC)
  - 6061-T6 Aluminum conductivity: sigma_Al = 2.4e7 S/m (41.4% IACS)
  - Baseline isotropic CFRP conductivity: sigma_CFRP = 1.65e4 S/m
  - Controlled contact resistance bridges at t_g = 1.5 mm:
      R_bridge = g / (sigma_B * w_f * t_g) = 266.6667 / sigma_B
      -> 50 mOhm: sigma_B = 5333.3333 S/m; 500 mOhm: sigma_B = 533.3333 S/m

Total: 158 FEKO MoM solves (156 baseline M1 + 2 refined M2 convergence checks).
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
FIELD = P / 'field_1p5mm'
FEKO = 'E:/software/Altair/2020/feko/bin/runfeko.exe'
POST = 'E:/software/Altair/2020/feko/bin/postfeko.exe'

T_G = 0.0015
SIG_AL = 2.4e7
SIG_CF = 16500.0
RC_FACTOR = 0.002 / (0.005 * T_G)  # 266.6666666667
SIG_RC50 = RC_FACTOR / 0.05
SIG_RC500 = RC_FACTOR / 0.50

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
    'continuous': [(-0.061, 0.061)],
    'edge2': [(-0.0425, -0.0375), (0.0375, 0.0425)],
    'center1': [(-0.0025, 0.0025)],
    'asym3': [(-0.0475, -0.0425), (0.0075, 0.0125), (0.0425, 0.0475)],
}


def save(path, value):
    t = path.with_suffix(path.suffix + '.tmp')
    t.write_text(json.dumps(value, indent=2), encoding='utf-8')
    os.replace(t, path)


def build_plate_mesh_unified(topo, seam_type, level='M1'):
    if level == 'M1':
        yy = np.round(np.linspace(-0.06, 0.06, 49), 12)
    else:
        y_outer_lo = np.linspace(-0.06, -0.045, 7)[:-1]
        y_mid = np.linspace(-0.045, 0.045, 73)
        y_outer_hi = np.linspace(0.045, 0.06, 7)[1:]
        yy = np.round(np.r_[y_outer_lo, y_mid, y_outer_hi], 12)

    if topo == 'center120':
        if level == 'M1':
            x_left = np.round(np.r_[np.linspace(0.0, 0.02, 5), np.linspace(0.02, 0.115, 20)[1:], 0.119], 12)
            x_right = np.round(np.r_[0.121, np.linspace(0.125, 0.22, 20), np.linspace(0.22, 0.24, 5)[1:]], 12)
        else:
            x_left = np.round(np.r_[np.linspace(0.0, 0.02, 9), np.linspace(0.02, 0.116, 33)[1:], 0.119], 12)
            x_right = np.round(np.r_[0.121, np.linspace(0.124, 0.22, 33), np.linspace(0.22, 0.24, 9)[1:]], 12)
        xx = np.r_[x_left, 0.120, x_right]
        seams = [(0.119, 0.121, seam_type)]
        panel_fn = lambda xc: 500 if xc < 0.120 else 501
    elif topo == 'shift70':
        xx = np.round(np.r_[
            np.linspace(0.0, 0.02, 5),
            np.linspace(0.02, 0.065, 10)[1:],
            [0.069, 0.070, 0.071],
            np.linspace(0.075, 0.22, 30),
            np.linspace(0.22, 0.24, 5)[1:],
        ], 12)
        seams = [(0.069, 0.071, 'edge2')]
        panel_fn = lambda xc: 500 if xc < 0.070 else 501
    elif topo in ('double_edge2', 'double_stagger'):
        xx = np.round(np.r_[
            np.linspace(0.0, 0.02, 5),
            np.linspace(0.02, 0.075, 12)[1:],
            [0.079, 0.080, 0.081],
            np.linspace(0.085, 0.155, 15),
            [0.159, 0.160, 0.161],
            np.linspace(0.165, 0.22, 12),
            np.linspace(0.22, 0.24, 5)[1:],
        ], 12)
        s2 = 'edge2' if topo == 'double_edge2' else 'center1'
        seams = [(0.079, 0.081, 'edge2'), (0.159, 0.161, s2)]
        panel_fn = lambda xc: 501 if (0.080 < xc < 0.160) else 500
    else:
        raise ValueError(topo)

    assert np.all(np.diff(xx) > 1e-9)
    pts = np.array([(x, y) for x in xx for y in yy])
    ny = len(yy)
    for x0 in (0.02, 0.22):
        for y0 in (-0.01, 0.01):
            ids = np.flatnonzero(np.linalg.norm(pts - [x0, y0], axis=1) < 1e-12)
            assert len(ids) == 1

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
                if seam_hit == 'continuous':
                    lab = panel_fn(xc)
                else:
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
    h_w = job['wire_h']
    R_load = job['R_load']
    sig_L = job['sigma_L']
    sig_R = job['sigma_R']
    sig_B = job['sigma_B']
    level = job['level']
    main_seg = 64 if level == 'M1' else 96
    gnd_seg = (4 if h_w <= 0.005 else 8) if level == 'M1' else 6

    lines = [f'** FEKO 1.5mm 6061-T6: {job["case"]} ({level}) f={job["f_Hz"]} Hz']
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

    pts, tris_by_label = build_plate_mesh_unified(job['topo'], job['seam'], level=level)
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
        f'DI: LeftMat : -1 : 3 : : : : 1 : {sig_L:.12g} : 0',
        f'DI: RightMat : -1 : 3 : : : : 1 : {sig_R:.12g} : 0',
        f'DI: BondMat : -1 : 3 : : : : 1 : {sig_B:.12g} : 0',
        f'SK: 500 : 3 : -1 : LeftMat : : {T_G:.6f}',
        f'SK: 501 : 3 : -1 : RightMat : : {T_G:.6f}',
    ])
    if tris_by_label[502]:
        lines.append(f'SK: 502 : 3 : -1 : BondMat : : {T_G:.6f}')
    lines.append('PW: 0')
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
    np_arg = '1' if job['level'] == 'M1' else '4'
    cmd = [FEKO, job['name'], '--execute-prefeko', '-np', np_arg, '--use-gpu', '0']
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
    print('FEKO_1P5', job['name'], f'({res["unknowns"]} unks)', res['seconds'], 's', 'ok=' + str(res['finished']), flush=True)
    return res


def export_sp(jobs):
    script = P / 'export_1p5mm_sp.lua'
    script.write_text(LUA_HEADER + ''.join(f"export_one('field_1p5mm/{j['name']}')\n" for j in jobs), encoding='ascii')
    with (P / 'export_1p5mm_sp.log').open('w') as h:
        subprocess.run([POST, '--non-interactive', '--run-script', str(script)], cwd=P,
                       stdout=h, stderr=subprocess.STDOUT, check=True,
                       creationflags=subprocess.CREATE_NO_WINDOW)


def parse_sp(job):
    R_load = job['R_load']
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
        row = dict(method='FEKO_SK', case=job['case'], topo=job['topo'], seam=job['seam'],
                   level=job['level'], mode=mode, f_Hz=job['f_Hz'], wire_h=job['wire_h'],
                   R_load=R_load, sigma_L=job['sigma_L'], sigma_R=job['sigma_R'], sigma_B=job['sigma_B'])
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
    assert psutil.virtual_memory().available > 64 * 2**30
    tic = time.perf_counter()

    f4 = [1e6, 10e6, 100e6, 300e6]
    f8 = [1e6, 3e6, 10e6, 30e6, 60e6, 100e6, 200e6, 300e6]
    f9 = [0.3e6, 1e6, 3e6, 10e6, 30e6, 60e6, 100e6, 200e6, 300e6]
    f10 = [1e6, 3e6, 10e6, 30e6, 60e6, 100e6, 150e6, 200e6, 250e6, 300e6]
    f15 = [0.3e6, 1e6, 3e6, 10e6, 30e6, 60e6, 100e6, 150e6, 200e6, 250e6, 300e6, 350e6, 400e6, 450e6, 500e6]

    specs = [
        # Baseline homogeneous & heterogeneous cases (Fig 2 + E1/E3)
        (dict(case='AA_continuous',     topo='center120',      seam='continuous', level='M1', wire_h=0.004, R_load=50.0,  sigma_L=SIG_AL, sigma_R=SIG_AL, sigma_B=SIG_AL),    f4),
        (dict(case='AA_edge2',          topo='center120',      seam='edge2',      level='M1', wire_h=0.004, R_load=50.0,  sigma_L=SIG_AL, sigma_R=SIG_AL, sigma_B=SIG_AL),    f4),
        (dict(case='CC_continuous',     topo='center120',      seam='continuous', level='M1', wire_h=0.004, R_load=50.0,  sigma_L=SIG_CF, sigma_R=SIG_CF, sigma_B=SIG_AL),    f4),
        (dict(case='CC_edge2',          topo='center120',      seam='edge2',      level='M1', wire_h=0.004, R_load=50.0,  sigma_L=SIG_CF, sigma_R=SIG_CF, sigma_B=SIG_AL),    f4),
        (dict(case='AC_continuous',     topo='center120',      seam='continuous', level='M1', wire_h=0.004, R_load=50.0,  sigma_L=SIG_AL, sigma_R=SIG_CF, sigma_B=SIG_AL),    f10),
        (dict(case='AC_center1',        topo='center120',      seam='center1',    level='M1', wire_h=0.004, R_load=50.0,  sigma_L=SIG_AL, sigma_R=SIG_CF, sigma_B=SIG_AL),    f10),
        (dict(case='AC_edge2',          topo='center120',      seam='edge2',      level='M1', wire_h=0.004, R_load=50.0,  sigma_L=SIG_AL, sigma_R=SIG_CF, sigma_B=SIG_AL),    f15),
        # M2 refined mesh convergence check (2 solves)
        (dict(case='AC_edge2',          topo='center120',      seam='edge2',      level='M2', wire_h=0.004, R_load=50.0,  sigma_L=SIG_AL, sigma_R=SIG_CF, sigma_B=SIG_AL),    [10e6, 100e6]),
        # 7 Blind holdouts (60 solves)
        (dict(case='AC_edge2_Rc50m',    topo='center120',      seam='edge2',      level='M1', wire_h=0.004, R_load=50.0,  sigma_L=SIG_AL, sigma_R=SIG_CF, sigma_B=SIG_RC50),  f9),
        (dict(case='AC_edge2_Rc500m',   topo='center120',      seam='edge2',      level='M1', wire_h=0.004, R_load=50.0,  sigma_L=SIG_AL, sigma_R=SIG_CF, sigma_B=SIG_RC500), f9),
        (dict(case='AC_edge2_sig2k',    topo='center120',      seam='edge2',      level='M1', wire_h=0.004, R_load=50.0,  sigma_L=SIG_AL, sigma_R=2000.0, sigma_B=SIG_AL),    f9),
        (dict(case='AC_edge2_sig40k',   topo='center120',      seam='edge2',      level='M1', wire_h=0.004, R_load=50.0,  sigma_L=SIG_AL, sigma_R=40000.0,sigma_B=SIG_AL),    f9),
        (dict(case='AC_asym3',          topo='center120',      seam='asym3',      level='M1', wire_h=0.004, R_load=50.0,  sigma_L=SIG_AL, sigma_R=SIG_CF, sigma_B=SIG_AL),    f8),
        (dict(case='AC_edge2_h8mm',     topo='center120',      seam='edge2',      level='M1', wire_h=0.008, R_load=50.0,  sigma_L=SIG_AL, sigma_R=SIG_CF, sigma_B=SIG_AL),    f8),
        (dict(case='AC_edge2_R200',     topo='center120',      seam='edge2',      level='M1', wire_h=0.004, R_load=200.0, sigma_L=SIG_AL, sigma_R=SIG_CF, sigma_B=SIG_AL),    f8),
        # Multi-seam & shifted seam broadband 0.3-500 MHz (45 solves)
        (dict(case='AC_shift70_edge2',  topo='shift70',        seam='edge2',      level='M1', wire_h=0.004, R_load=50.0,  sigma_L=SIG_AL, sigma_R=SIG_CF, sigma_B=SIG_AL),    f15),
        (dict(case='ACA_double_edge2',  topo='double_edge2',   seam='edge2',      level='M1', wire_h=0.004, R_load=50.0,  sigma_L=SIG_AL, sigma_R=SIG_CF, sigma_B=SIG_AL),    f15),
        (dict(case='ACA_double_stagger',topo='double_stagger', seam='edge2',      level='M1', wire_h=0.004, R_load=50.0,  sigma_L=SIG_AL, sigma_R=SIG_CF, sigma_B=SIG_AL),    f15),
    ]
    jobs = [dict(name=f'{meta["case"]}_{meta["level"]}_f{ftag(f)}', f_Hz=f, **meta) for meta, flist in specs for f in flist]
    assert len(jobs) == 158, f'Expected 158 jobs, got {len(jobs)}'

    # Launch M2 jobs first so they run in parallel with the M1 queue!
    jobs_sorted = [j for j in jobs if j['level'] == 'M2'] + [j for j in jobs if j['level'] == 'M1']
    print(f'LAUNCHING {len(jobs_sorted)} FEKO 1.5mm/6061-T6 SOLVES (28 parallel workers)...', flush=True)

    results = []
    with ThreadPoolExecutor(max_workers=28) as pool:
        futs = [pool.submit(run_one, j) for j in jobs_sorted]
        for fut in as_completed(futs):
            results.append(fut.result())
    save(P / 'feko_1p5mm_results.json', results)
    assert all(r['finished'] and r['returncode'] == 0 and r['connection_points'] == 4 for r in results)

    export_sp(jobs)
    allrows = []
    for j in jobs:
        allrows.extend(parse_sp(j))
    with (P / 'feko_1p5mm_responses.csv').open('w', newline='') as h:
        w = csv.DictWriter(h, fieldnames=list(allrows[0]))
        w.writeheader()
        w.writerows(allrows)

    save(P / 'feko_1p5mm_complete.json', dict(
        t_g_mm=1.5, sigma_Al_Sm=SIG_AL, solves=len(results), rows=len(allrows),
        seconds=round(time.perf_counter() - tic, 2)
    ))
    print('FEKO 1.5MM COMPLETE:', len(results), 'solves in', round(time.perf_counter() - tic, 2), 's', flush=True)


if __name__ == '__main__':
    main()
