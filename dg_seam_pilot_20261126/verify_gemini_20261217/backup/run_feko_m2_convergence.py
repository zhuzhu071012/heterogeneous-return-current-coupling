"""Major Comment 3: FEKO M2 Fine-Mesh Convergence Suite (~20,000-21,000 RWG unknowns)
across 3 representative topologies at low / mid / high frequencies (10, 100, 300 MHz):
  - Case S1 (AC_edge2): 300 MHz (10 & 100 MHz M2 already archived!)
  - Case S2 (AC_center1): 10, 100, 300 MHz
  - Case M3 (M3_double_stagger): 10, 100, 300 MHz
Total: 7 new FEKO M2 solves, running in parallel on AMD EPYC 9654 (-np 8, 4 workers).
"""
import os
for k in ('OMP_NUM_THREADS', 'MKL_NUM_THREADS', 'OPENBLAS_NUM_THREADS'):
    os.environ[k] = '8'
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
import csv, gzip, json, platform, re, subprocess, time
import numpy as np

assert platform.node().upper() == 'DESKTOP-730NDTB'

P = Path(__file__).resolve().parent
FIELD = Path('D:/feko_m2conv_tmp')
FIELD.mkdir(parents=True, exist_ok=True)
FEKO = 'E:/software/Altair/2020/feko/bin/runfeko.exe'
POST = 'E:/software/Altair/2020/feko/bin/postfeko.exe'

T_G = 0.0015
SIG_AL = 2.4e7
SIG_CF = 16500.0

BRIDGES = {
    'edge2': [(-0.0425, -0.0375), (0.0375, 0.0425)],
    'center1': [(-0.0025, 0.0025)],
}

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


def build_plate_mesh_m2(topo, seam_type):
    # Fine M2 y-grid: dy=1.25 mm in [-45, +45] mm, exact nodes at y=+/-10, +/-42.5, +/-37.5, +/-2.5 mm
    y_outer_lo = np.linspace(-0.06, -0.045, 7)[:-1]
    y_mid = np.linspace(-0.045, 0.045, 73)
    y_outer_hi = np.linspace(0.045, 0.06, 7)[1:]
    yy = np.round(np.r_[y_outer_lo, y_mid, y_outer_hi], 12)

    if topo == 'center120':
        x_left = np.round(np.r_[np.linspace(0.0, 0.02, 9), np.linspace(0.02, 0.116, 33)[1:], 0.119], 12)
        x_right = np.round(np.r_[0.121, np.linspace(0.124, 0.22, 33), np.linspace(0.22, 0.24, 9)[1:]], 12)
        xx = np.r_[x_left, 0.120, x_right]
        seams = [(0.119, 0.121, seam_type)]
        panel_fn = lambda xc: 500 if xc < 0.120 else 501
    elif topo == 'double_stagger':
        xx = np.round(np.r_[
            np.linspace(0.0, 0.02, 7),
            np.linspace(0.02, 0.076, 19)[1:],
            [0.079, 0.080, 0.081],
            np.linspace(0.084, 0.156, 25),
            [0.159, 0.160, 0.161],
            np.linspace(0.164, 0.22, 19),
            np.linspace(0.22, 0.24, 7)[1:],
        ], 12)
        seams = [(0.079, 0.081, 'edge2'), (0.159, 0.161, 'center1')]
        panel_fn = lambda xc: 501 if (0.080 < xc < 0.160) else 500
    else:
        raise ValueError(topo)

    assert np.all(np.diff(xx) > 1e-9)
    pts = np.array([(x, y) for x in xx for y in yy])
    ny = len(yy)
    for x0 in (0.02, 0.22):
        for y0 in (-0.01, 0.01):
            ids = np.flatnonzero(np.linalg.norm(pts - [x0, y0], axis=1) < 1e-12)
            assert len(ids) == 1, f'Missing pin node at ({x0},{y0})'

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
    main_seg = 96
    gnd_seg = 6

    lines = [f'** FEKO M2 Convergence: {job["case"]} f={job["f_Hz"]} Hz']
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

    pts, tris_by_label = build_plate_mesh_m2(job['topo'], job['seam'])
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
        f'DI: LeftMat : -1 : 3 : : : : 1 : {SIG_AL:.12g} : 0',
        f'DI: RightMat : -1 : 3 : : : : 1 : {SIG_CF:.12g} : 0',
        f'DI: BondMat : -1 : 3 : : : : 1 : {SIG_AL:.12g} : 0',
        f'SK: 500 : 3 : -1 : LeftMat : : {T_G:.6f}',
        f'SK: 501 : 3 : -1 : RightMat : : {T_G:.6f}',
        f'SK: 502 : 3 : -1 : BondMat : : {T_G:.6f}',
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
    proc = subprocess.Popen(cmd, cwd=FIELD, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                            creationflags=subprocess.CREATE_NO_WINDOW)
    code = proc.wait()
    out = stem.with_suffix('.out').read_text(errors='replace') if stem.with_suffix('.out').exists() else ''
    nbf = re.findall(r'Number of basis funct\. for MoM:\s*(\d+)', out)
    nconn = re.findall(r'Number of connection points:\s*(\d+)', out)
    res = dict(
        **job,
        triangles=ntri,
        unknowns=int(nbf[0]) if nbf else 0,
        connection_points=int(nconn[0]) if nconn else 0,
        seconds=round(time.time() - start, 2),
        returncode=code,
        finished='Finished:' in out,
    )
    print(f"DONE {job['name']}: unknowns={res['unknowns']}, conn={res['connection_points']}, sec={res['seconds']}s, ok={res['finished']}", flush=True)
    return res


def parse_sp_csv(path):
    S = np.zeros((8, 8), dtype=complex)
    for r in csv.DictReader(path.open()):
        m = re.match(r'S\(?(\d+),(\d+)\)?', r['parameter'].strip())
        if m:
            i, j = int(m.group(1)) - 1, int(m.group(2)) - 1
            S[i, j] = complex(float(r['real']), float(r['imag']))
    return S


def extract_cm_dm(S):
    # Port numbering: 0,1 = Agg NE; 2,3 = Agg FE; 4,5 = Vic NE; 6,7 = Vic FE
    out = {}
    for mode, e_src in (('CM', np.array([0.5, 0.5, 0, 0, 0, 0, 0, 0], complex)),
                        ('DM', np.array([-0.5, 0.5, 0, 0, 0, 0, 0, 0], complex))):
        # Exact loaded port voltages V = (I + S) * a_inc, where a_inc = e_src / (2 * sqrt(Z0)) -> ratio V/e_src = 0.5*(I+S) e_src
        v = 0.5 * (np.eye(8) + S) @ e_src
        if mode == 'CM':
            v_drv = 0.5 * (v[0] + v[1])
            v_ne = 0.5 * (v[4] + v[5])
            v_fe = 0.5 * (v[6] + v[7])
        else:
            v_drv = v[1] - v[0]
            v_ne = v[5] - v[4]
            v_fe = v[7] - v[6]
        out[mode] = (v_ne / v_drv, v_fe / v_drv)
    return out


def main():
    jobs = [
        dict(name='M2_AC_edge2_300M', case='AC_edge2', topo='center120', seam='edge2', f_Hz=300e6),
        dict(name='M2_AC_center1_10M', case='AC_center1', topo='center120', seam='center1', f_Hz=10e6),
        dict(name='M2_AC_center1_100M', case='AC_center1', topo='center120', seam='center1', f_Hz=100e6),
        dict(name='M2_AC_center1_300M', case='AC_center1', topo='center120', seam='center1', f_Hz=300e6),
        dict(name='M2_M3_stagger_10M', case='M3_double_stagger', topo='double_stagger', seam='stagger', f_Hz=10e6),
        dict(name='M2_M3_stagger_100M', case='M3_double_stagger', topo='double_stagger', seam='stagger', f_Hz=100e6),
        dict(name='M2_M3_stagger_300M', case='M3_double_stagger', topo='double_stagger', seam='stagger', f_Hz=300e6),
    ]
    print(f'Launching {len(jobs)} FEKO M2 convergence solves (7 parallel workers x -np 1, MKL=8)...', flush=True)
    t0 = time.time()
    results = []
    with ThreadPoolExecutor(max_workers=7) as ex:
        futs = [ex.submit(run_one, j) for j in jobs]
        for fut in as_completed(futs):
            results.append(fut.result())

    # Export S-parameters via non-interactive POSTFEKO Lua
    lua_lines = [LUA_HEADER]
    for j in jobs:
        stem = str(FIELD / j['name']).replace('\\', '/')
        lua_lines.append(f'export_one("{stem}")')
    lua_file = FIELD / 'export_m2_conv.lua'
    lua_file.write_text('\n'.join(lua_lines) + '\n', encoding='ascii')
    subprocess.run([POST, '--non-interactive', '--run-script', str(lua_file)], cwd=FIELD, check=True)

    rows = []
    for r in sorted(results, key=lambda x: (x['case'], x['f_Hz'])):
        sp_csv = FIELD / f'{r["name"]}_sp.csv'
        S = parse_sp_csv(sp_csv)
        modes = extract_cm_dm(S)
        for mode, (xn, xf) in modes.items():
            rows.append(dict(
                name=r['name'], case=r['case'], level='M2', f_Hz=r['f_Hz'], mode=mode,
                unknowns=r['unknowns'], seconds=r['seconds'],
                xt_next_real=xn.real, xt_next_imag=xn.imag,
                xt_fext_real=xf.real, xt_fext_imag=xf.imag,
            ))

    out_csv = P / 'feko_1p5mm_m2_convergence.csv'
    with out_csv.open('w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print(f'ALL 7 FEKO M2 CONVERGENCE SOLVES COMPLETE in {time.time() - t0:.1f} s! Saved {out_csv}', flush=True)


if __name__ == '__main__':
    main()
