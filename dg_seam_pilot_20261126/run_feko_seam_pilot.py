"""Step 1: FEKO seam-topology & heterogeneous material physics pilot (1-300 MHz).

Compares ideal continuous seam vs realistic 2mm gap with discrete 5mm conductive fasteners
(edge2 at y=+/-40mm, center1 at y=0mm) across AA (Al-Al), CC (CFRP-CFRP), and AC (Al-CFRP),
using the exact project 240x120x1.3mm plate and 50-ohm grounded center-tap two-pair harness.
"""
import os
for k in ('OMP_NUM_THREADS', 'MKL_NUM_THREADS', 'OPENBLAS_NUM_THREADS'):
    os.environ[k] = '1'
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
import csv, gzip, hashlib, json, platform, re, subprocess, time
import numpy as np
import psutil

assert platform.node().upper() == 'DESKTOP-730NDTB'

P = Path(__file__).resolve().parent
FIELD = P / 'field'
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


def build_plate_mesh(seam_type, level='M1'):
    """Build triangulated z=0 plate with optional 2mm gap [0.119, 0.121] bridged by 5mm fasteners."""
    if level == 'M1':
        x_left = np.round(np.r_[np.linspace(0.0, 0.02, 5), np.linspace(0.02, 0.115, 20)[1:], 0.119], 12)
        x_right = np.round(np.r_[0.121, np.linspace(0.125, 0.22, 20), np.linspace(0.22, 0.24, 5)[1:]], 12)
        xx = np.r_[x_left, 0.120, x_right]
        yy = np.round(np.linspace(-0.06, 0.06, 49), 12)  # dy = 2.5 mm exactly
    else:  # M2 finer reference check
        x_left = np.round(np.r_[np.linspace(0.0, 0.02, 9), np.linspace(0.02, 0.116, 33)[1:], 0.119], 12)
        x_right = np.round(np.r_[0.121, np.linspace(0.124, 0.22, 33), np.linspace(0.22, 0.24, 9)[1:]], 12)
        xx = np.r_[x_left, 0.120, x_right]
        yy = np.round(np.linspace(-0.06, 0.06, 73), 12)  # dy = 1.6667 mm -> wait: keep 2.5/2 = 1.25mm? 97 -> too big; use 49 with refined y near wires/fasteners!
        # Better M2: exact dy=2.5mm split into 2 in [-0.045, 0.045] -> ny ~ 72
        y_outer_lo = np.linspace(-0.06, -0.045, 7)[:-1]
        y_mid = np.linspace(-0.045, 0.045, 73)  # dy = 1.25 mm exactly!
        y_outer_hi = np.linspace(0.045, 0.06, 7)[1:]
        yy = np.round(np.r_[y_outer_lo, y_mid, y_outer_hi], 12)

    pts = np.array([(x, y) for x in xx for y in yy])
    ny = len(yy)
    # Verify exact contact vertices
    for x0 in (0.02, 0.22):
        for y0 in (-0.01, 0.01):
            ids = np.flatnonzero(np.linalg.norm(pts - [x0, y0], axis=1) < 1e-12)
            assert len(ids) == 1, f'Missing contact vertex ({x0},{y0})'

    # Fastener y-intervals (each 5 mm wide)
    if seam_type == 'continuous':
        bridges = [(-0.061, 0.061)]
    elif seam_type == 'edge2':
        bridges = [(-0.0425, -0.0375), (0.0375, 0.0425)]
    elif seam_type == 'center1':
        bridges = [(-0.0025, 0.0025)]
    else:
        raise ValueError(seam_type)

    tris_by_label = {500: [], 501: [], 502: []}
    for i in range(len(xx) - 1):
        xc = 0.5 * (xx[i] + xx[i + 1])
        in_gap = (0.119 < xc < 0.121)
        for j in range(ny - 1):
            yc = 0.5 * (yy[j] + yy[j + 1])
            if in_gap:
                if seam_type == 'continuous':
                    lab = 500 if xc < 0.120 else 501
                else:
                    if not any(lo < yc < hi for lo, hi in bridges):
                        continue
                    lab = 502  # metallic Aluminum bridge strap
            else:
                lab = 500 if xc < 0.120 else 501
            a = i * ny + j
            b = (i + 1) * ny + j
            tris_by_label[lab].append((a, b, b + 1))
            tris_by_label[lab].append((a, b + 1, a + 1))
    return pts, tris_by_label


def build_input(job):
    kind, seam, level = job['kind'], job['seam'], job['level']
    main_seg = 64 if level == 'M1' else 96
    gnd_seg = 4 if level == 'M1' else 6
    lines = [f'** DG Seam Pilot: {kind} {seam} {level} f={job["f_Hz"]} Hz']
    ys = [-0.0111, -0.0089, 0.0089, 0.0111]
    for c, y in enumerate(ys):
        for k in range(main_seg + 1):
            lines.append(f'DP: C{c}P{k} : : : : : {0.02 + 0.2 * k / main_seg:.17g} : {y:.17g} : .004')
        lines.extend(['IP: : : : : : .00055 : 1 : 1', f'LA: {100 + c}'])
        lines.extend(f'BL: C{c}P{k} : C{c}P{k + 1}' for k in range(main_seg))

    lines.append('IP: : : : : : .000055 : 1 : 1')
    for pair, cy in enumerate((-0.01, 0.01)):
        for side, kend in enumerate((0, main_seg)):
            x = 0.02 + 0.2 * side
            n = f'N{pair}{side}'
            lines.append(f'DP: {n} : : : : : {x:.17g} : {cy:.17g} : .004')
            for leg in (0, 1):
                lab = 1 + 4 * pair + 2 * side + leg
                y = ys[2 * pair + leg]
                ids = [n]
                for k in (1, 2):
                    name = f'A{lab}P{k}'
                    ids.append(name)
                    lines.append(f'DP: {name} : : : : : {x:.17g} : {cy + (y - cy) * k / 3:.17g} : .004')
                ids.append(f'C{2 * pair + leg}P{kend}')
                for k in range(3):
                    lines.extend([f'LA: {lab if k == 1 else 900 + lab}', f'BL: {ids[k]} : {ids[k + 1]}'])
            ids = []
            glab = 700 + 2 * pair + side
            for k in range(gnd_seg):
                name = f'G{pair}{side}P{k}'
                ids.append(name)
                lines.append(f'DP: {name} : : : : : {x:.17g} : {cy:.17g} : {0.004 * k / gnd_seg:.17g}')
            ids.append(n)
            lines.append(f'LA: {glab}')
            lines.extend(f'BL: {ids[k]} : {ids[k + 1]}' for k in range(gnd_seg))

    pts, tris_by_label = build_plate_mesh(seam, level)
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
        'DI: Aluminum : -1 : 3 : : : : 1 : 35000000 : 0',
        'DI: CFRP : -1 : 3 : : : : 1 : 16500 : 0',
    ])
    for half, mat in enumerate(kind):
        mname = 'Aluminum' if mat == 'A' else 'CFRP'
        lines.append(f'SK: {500 + half} : 3 : -1 : {mname} : : .0013')
    if tris_by_label[502]:
        lines.append('SK: 502 : 3 : -1 : Aluminum : : .0013')
    lines.append('PW: 0')
    for lab in range(1, 9):
        lines.append(f'A1: {0 if lab == 1 else 1} : {lab} : 0 : : : {1 if lab <= 2 else 0} : 0 : : : : 50')
    lines.extend([
        f'FR: 1 : 0 : : : : {job["f_Hz"]:.17g}',
        'SP: : : : : : 50',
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
    warns = [v.strip() for v in out.splitlines() if 'WARNING' in v or 'ERROR' in v]
    res = dict(
        **job,
        triangles=ntri,
        unknowns=int(nbf[0]) if nbf else 0,
        connection_points=int(nconn[0]) if nconn else 0,
        cond=float(cond[0]) if cond else None,
        seconds=round(time.time() - start, 2),
        returncode=code,
        finished='Finished:' in out,
        warnings=warns,
    )
    print('FEKO', json.dumps(res), flush=True)
    return res


def export_sp(jobs):
    script = P / 'export_sp.lua'
    script.write_text(LUA_HEADER + ''.join(f"export_one('field/{j['name']}')\n" for j in jobs), encoding='ascii')
    with (P / 'export_sp.log').open('w') as h:
        subprocess.run([POST, '--non-interactive', '--run-script', str(script)], cwd=P,
                       stdout=h, stderr=subprocess.STDOUT, check=True,
                       creationflags=subprocess.CREATE_NO_WINDOW)


def parse_sp(job):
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
        i = (e - v) / 50.0
        vd = v[1] - v[0]
        vc = 0.5 * (v[0] + v[1])
        den = vd if mode == 'DM' else vc
        Zin = den / ((i[1] - i[0]) / 2.0 if mode == 'DM' else (i[0] + i[1]))
        vals = dict(drive_d=vd, drive_c=vc, Zin=Zin)
        for name, k in [('NEXT', 4), ('FEXT', 6), ('through', 2)]:
            vals[name + '_d'] = (v[k + 1] - v[k]) / den
            vals[name + '_c'] = 0.5 * (v[k + 1] + v[k]) / den
        row = dict(method='FEKO_SK', kind=job['kind'], seam=job['seam'], level=job['level'],
                   mode=mode, f_Hz=job['f_Hz'])
        for k, z in vals.items():
            row[k + '_real'] = float(z.real)
            row[k + '_imag'] = float(z.imag)
        rows.append(row)
    return rows


def main():
    FIELD.mkdir(exist_ok=True)
    assert psutil.virtual_memory().available > 32 * 2**30
    tic = time.perf_counter()

    cases = [
        ('AA', 'continuous', 'M1'),
        ('CC', 'continuous', 'M1'),
        ('AC', 'continuous', 'M1'),
        ('AA', 'edge2', 'M1'),
        ('CC', 'edge2', 'M1'),
        ('AC', 'edge2', 'M1'),
        ('AC', 'center1', 'M1'),
    ]
    jobs = [
        dict(name=f'{kind}_{seam}_{lvl}_f{int(f/1e6)}M', kind=kind, seam=seam, level=lvl, f_Hz=f)
        for kind, seam, lvl in cases for f in FREQUENCIES
    ]
    # Add M2 mesh-convergence check on AC_edge2 at 10 MHz and 100 MHz
    for f in (10e6, 100e6):
        jobs.append(dict(name=f'AC_edge2_M2_f{int(f/1e6)}M', kind='AC', seam='edge2', level='M2', f_Hz=f))

    results = []
    with ThreadPoolExecutor(max_workers=15) as pool:
        futs = [pool.submit(run_one, j) for j in jobs]
        for fut in as_completed(futs):
            results.append(fut.result())
    save(P / 'feko_field_results.json', results)
    assert all(r['finished'] and r['returncode'] == 0 and r['connection_points'] == 4 for r in results), \
        'FEKO pilot had failed or disconnected case!'

    export_sp(jobs)
    allrows = []
    for j in jobs:
        allrows.extend(parse_sp(j))
    with (P / 'feko_seam_responses.csv').open('w', newline='') as h:
        w = csv.DictWriter(h, fieldnames=list(allrows[0]))
        w.writeheader()
        w.writerows(allrows)

    save(P / 'feko_pilot_complete.json', dict(
        solves=len(results),
        rows=len(allrows),
        warning_cases=sum(bool(r['warnings']) for r in results),
        seconds=round(time.perf_counter() - tic, 2),
    ))
    print('FEKO PILOT COMPLETE', len(allrows), round(time.perf_counter() - tic, 2), 's', flush=True)


if __name__ == '__main__':
    main()
