"""Step 3a: FEKO blind-holdout validation suite (contact resistance Rc, asymmetric fasteners,
unseen wire height h=8mm, unseen load R=200 Ohm, and CFRP conductivity bounds 2k/40k S/m).

Reuses the exact M1 meshing strategy from Step 1; outputs to holdout/ without touching Step 1 files.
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
FIELD = P / 'field_holdout'
FEKO = 'E:/software/Altair/2020/feko/bin/runfeko.exe'
POST = 'E:/software/Altair/2020/feko/bin/postfeko.exe'

FREQUENCIES = [1e6, 10e6, 100e6, 300e6]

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


def save(path, value):
    t = path.with_suffix(path.suffix + '.tmp')
    t.write_text(json.dumps(value, indent=2), encoding='utf-8')
    os.replace(t, path)


def build_plate_mesh(seam_type):
    x_left = np.round(np.r_[np.linspace(0.0, 0.02, 5), np.linspace(0.02, 0.115, 20)[1:], 0.119], 12)
    x_right = np.round(np.r_[0.121, np.linspace(0.125, 0.22, 20), np.linspace(0.22, 0.24, 5)[1:]], 12)
    xx = np.r_[x_left, 0.120, x_right]
    yy = np.round(np.linspace(-0.06, 0.06, 49), 12)  # dy = 2.5 mm exactly

    pts = np.array([(x, y) for x in xx for y in yy])
    ny = len(yy)
    for x0 in (0.02, 0.22):
        for y0 in (-0.01, 0.01):
            ids = np.flatnonzero(np.linalg.norm(pts - [x0, y0], axis=1) < 1e-12)
            assert len(ids) == 1

    if seam_type == 'edge2':
        bridges = [(-0.0425, -0.0375), (0.0375, 0.0425)]
    elif seam_type == 'asym3':
        # 3 asymmetric 5mm fasteners: y = -45mm, +10mm (under victim!), +45mm
        bridges = [(-0.0475, -0.0425), (0.0075, 0.0125), (0.0425, 0.0475)]
    else:
        raise ValueError(seam_type)

    tris_by_label = {500: [], 501: [], 502: []}
    for i in range(len(xx) - 1):
        xc = 0.5 * (xx[i] + xx[i + 1])
        in_gap = (0.119 < xc < 0.121)
        for j in range(ny - 1):
            yc = 0.5 * (yy[j] + yy[j + 1])
            if in_gap:
                if not any(lo < yc < hi for lo, hi in bridges):
                    continue
                lab = 502
            else:
                lab = 500 if xc < 0.120 else 501
            a = i * ny + j
            b = (i + 1) * ny + j
            tris_by_label[lab].append((a, b, b + 1))
            tris_by_label[lab].append((a, b + 1, a + 1))
    return pts, tris_by_label


def build_input(job):
    h_w = job['wire_h']
    R_load = job['R_load']
    sig_R = job['sigma_R']
    sig_B = job['sigma_B']
    main_seg = 64
    gnd_seg = 4 if h_w <= 0.005 else 8

    lines = [f'** DG Seam Holdout: {job["case"]} f={job["f_Hz"]} Hz']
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

    pts, tris_by_label = build_plate_mesh(job['seam'])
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
        'DI: LeftMat : -1 : 3 : : : : 1 : 35000000 : 0',
        f'DI: RightMat : -1 : 3 : : : : 1 : {sig_R:.12g} : 0',
        f'DI: BondMat : -1 : 3 : : : : 1 : {sig_B:.12g} : 0',
        'SK: 500 : 3 : -1 : LeftMat : : .0013',
        'SK: 501 : 3 : -1 : RightMat : : .0013',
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
    print('FEKO_HOLDOUT', json.dumps(res), flush=True)
    return res


def export_sp(jobs):
    script = P / 'export_holdout_sp.lua'
    script.write_text(LUA_HEADER + ''.join(f"export_one('field_holdout/{j['name']}')\n" for j in jobs), encoding='ascii')
    with (P / 'export_holdout_sp.log').open('w') as h:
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
        row = dict(method='FEKO_SK', case=job['case'], seam=job['seam'], mode=mode, f_Hz=job['f_Hz'],
                   wire_h=job['wire_h'], R_load=R_load, sigma_R=job['sigma_R'], sigma_B=job['sigma_B'])
        for k, z in vals.items():
            row[k + '_real'] = float(z.real)
            row[k + '_imag'] = float(z.imag)
        rows.append(row)
    return rows


def main():
    FIELD.mkdir(exist_ok=True)
    assert psutil.virtual_memory().available > 32 * 2**30
    tic = time.perf_counter()

    # Exact bond conductivity for 2mm x 5mm x 1.3mm fastener strip:
    # R_c = 0.002 / (sigma_B * 0.005 * 0.0013) -> sigma_B = 0.002 / (R_c * 6.5e-6) = 307.6923 / R_c
    holdouts = [
        # 1-2: Unseen fastener contact resistance Rc = 50 mOhm and 500 mOhm per fastener
        dict(case='AC_edge2_Rc50m',  seam='edge2', wire_h=0.004, R_load=50.0,  sigma_R=16500.0, sigma_B=307.6923076923 / 0.05),
        dict(case='AC_edge2_Rc500m', seam='edge2', wire_h=0.004, R_load=50.0,  sigma_R=16500.0, sigma_B=307.6923076923 / 0.50),
        # 3: Unseen 3 asymmetric fasteners (y = -45mm, +10mm under victim, +45mm)
        dict(case='AC_asym3',        seam='asym3', wire_h=0.004, R_load=50.0,  sigma_R=16500.0, sigma_B=3.5e7),
        # 4: Unseen wire height h = 8 mm (doubled height)
        dict(case='AC_edge2_h8mm',   seam='edge2', wire_h=0.008, R_load=50.0,  sigma_R=16500.0, sigma_B=3.5e7),
        # 5: Unseen terminal load R_load = 200 Ohm (4x baseline)
        dict(case='AC_edge2_R200',   seam='edge2', wire_h=0.004, R_load=200.0, sigma_R=16500.0, sigma_B=3.5e7),
        # 6-7: Unseen CFRP conductivity bounds (2000 S/m and 40000 S/m) bracketing anisotropic CFRP
        dict(case='AC_edge2_sig2k',  seam='edge2', wire_h=0.004, R_load=50.0,  sigma_R=2000.0,  sigma_B=3.5e7),
        dict(case='AC_edge2_sig40k', seam='edge2', wire_h=0.004, R_load=50.0,  sigma_R=40000.0, sigma_B=3.5e7),
    ]
    jobs = [dict(name=f'{h["case"]}_f{int(f/1e6)}M', f_Hz=f, **h) for h in holdouts for f in FREQUENCIES]

    results = []
    with ThreadPoolExecutor(max_workers=15) as pool:
        futs = [pool.submit(run_one, j) for j in jobs]
        for fut in as_completed(futs):
            results.append(fut.result())
    save(P / 'feko_holdout_results.json', results)
    assert all(r['finished'] and r['returncode'] == 0 and r['connection_points'] == 4 for r in results)

    export_sp(jobs)
    allrows = []
    for j in jobs:
        allrows.extend(parse_sp(j))
    with (P / 'feko_holdout_responses.csv').open('w', newline='') as h:
        w = csv.DictWriter(h, fieldnames=list(allrows[0]))
        w.writeheader()
        w.writerows(allrows)

    save(P / 'feko_holdout_complete.json', dict(
        solves=len(results), rows=len(allrows), seconds=round(time.perf_counter() - tic, 2)
    ))
    print('FEKO HOLDOUT COMPLETE', len(allrows), round(time.perf_counter() - tic, 2), 's', flush=True)


if __name__ == '__main__':
    main()
