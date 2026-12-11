"""Server-side direct FEKO pilot for an ideally joined heterogeneous plate."""
import os
for key in ('OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS', 'OMP_NUM_THREADS'):
    os.environ[key] = '1'
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
import csv
import gzip
import hashlib
import json
import platform
import re
import subprocess
import sys
import time
import numpy as np
import psutil

ROOT = Path(__file__).resolve().parent / 'attempt2'
FIELD = ROOT / 'field'
FEKO = 'E:/software/Altair/2020/feko/bin/runfeko.exe'
POST = 'E:/software/Altair/2020/feko/bin/postfeko.exe'
FREQUENCIES = [1e5, 1e6, 3e6, 1e7, 3e7, 1e8]

def save(path, value):
    temp = path.with_suffix(path.suffix + '.tmp')
    temp.write_text(json.dumps(value, indent=2), encoding='utf-8')
    os.replace(temp, path)

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def mesh(level):
    nx, ny = (30, 30) if level == 'M0' else (40, 40)
    xx = np.linspace(0, .24, nx + 1)
    yy = np.linspace(-.06, .06, ny + 1)
    points = np.array([(x, y) for x in xx for y in yy])
    triangles = []
    for i in range(nx):
        for j in range(ny):
            a = i * (ny + 1) + j
            b = (i + 1) * (ny + 1) + j
            triangles.extend([(a, b, b + 1), (a, b + 1, a + 1)])
    triangles = np.array(triangles)
    centres = points[triangles].mean(axis=1)
    edges = {}
    for tri in triangles:
        for a, b in zip(tri, np.roll(tri, -1)):
            edge = tuple(sorted((int(a), int(b))))
            edges[edge] = edges.get(edge, 0) + 1
    seam = [count for (a, b), count in edges.items()
            if abs(points[a, 0] - .12) < 1e-12 and abs(points[b, 0] - .12) < 1e-12]
    assert len(seam) == ny and all(count == 2 for count in seam)
    assert max(edges.values()) == 2
    return points, triangles, centres

def input_text(job):
    level, kind, frequency = job['level'], job['kind'], job['f_Hz']
    count = 48 if level == 'M0' else 64
    lines = ['** Ideal AL-CFRP joint pilot; frozen assumptions in PROTOCOL.md']
    ys = [-.0111, -.0089, .0089, .0111]
    for conductor, y in enumerate(ys):
        for i in range(count + 1):
            lines.append(f'DP: C{conductor}P{i} : : : : : {.02+.2*i/count:.17g} : {y:.17g} : .004')
        lines.extend(['IP: : : : : : .00055 : 1 : 1', f'LA: {100+conductor}'])
        lines.extend(f'BL: C{conductor}P{i} : C{conductor}P{i+1}' for i in range(count))
    lines.append('IP: : : : : : .000055 : 1 : 1')
    for pair in range(2):
        for side, index in enumerate((0, count)):
            label = 1 + 2 * pair + side
            points = [f'C{2*pair}P{index}']
            for k in (1, 2):
                point = f'B{label}P{k}'
                points.append(point)
                lines.append(f'DP: {point} : : : : : {.02+.2*side:.17g} : {ys[2*pair]+.0022*k/3:.17g} : .004')
            points.append(f'C{2*pair+1}P{index}')
            for k in range(3):
                lines.extend([f'LA: {label if k == 1 else 900+label}', f'BL: {points[k]} : {points[k+1]}'])
    points, triangles, centres = mesh(level)
    surface_lines = ['VV:2', 'ME: 0 : 0']
    for half in (0, 1):
        surface_lines.append(f'LA: {500+half}')
        for tri in triangles[(centres[:, 0] < .12) if half == 0 else (centres[:, 0] > .12)]:
            a, b, c = points[tri]
            surface_lines.extend([f'DR: - : - : - : 0 : : {a[0]:.17g} : {a[1]:.17g} : 0 : 0',
                          f'  : : : : : : {b[0]:.17g} : {b[1]:.17g} : 0',
                          f'  : : : : : : {c[0]:.17g} : {c[1]:.17g} : 0'])
    cfm = FIELD / f'{job["name"]}_ground.cfm'
    cfm.write_bytes(gzip.compress(('\n'.join(surface_lines)+'\n').encode('ascii'), mtime=0))
    lines.append(f'IN   8 1055  "{cfm.name}"')
    lines.extend(['FP: 0 : 2', 'EG: 1 : 0 : 0 : : : 1e-6 : : : : : : : 0',
                  'PS: 0 : 0 : 3 : 1 : : 1', 'CG: -1 : : -1',
                  'DI: 0 : : -1 : : : 1 : : : : 0 : 1000',
                  'DI: Aluminum : -1 : 3 : : : : 1 : 35000000 : 0',
                  'DI: CFRP : -1 : 3 : : : : 1 : 16500 : 0'])
    for half, material in enumerate(kind):
        name = 'Aluminum' if material == 'A' else 'CFRP'
        lines.append(f'SK: {500+half} : 3 : -1 : {name} : : .0013')
    lines.extend(f'LZ: {label} : : : : 0 : 100 : 0' for label in range(1, 5))
    lines.extend(['PW: 0', 'A1: 0 : 1 : 0 : : : 1 : 0 : : : : 100',
                  f'FR: 1 : 0 : : : : {frequency:.17g}', 'DA: : : : : 0', 'OS: 3', 'EN'])
    return '\n'.join(lines) + '\n'

def run_one(job):
    stem = job['name']
    path = FIELD / (stem + '.pre')
    assert not (FIELD / (stem + '_launch.json')).exists()
    path.write_text(input_text(job), encoding='ascii')
    start = time.time()
    with (FIELD / (stem + '.launch.log')).open('w') as log:
        process = subprocess.Popen([FEKO, stem, '--execute-prefeko', '-np', '1', '--use-gpu', '0'],
                                   cwd=FIELD, stdout=log, stderr=subprocess.STDOUT,
                                   creationflags=subprocess.CREATE_NO_WINDOW)
        save(FIELD / (stem + '_launch.json'), dict(pid=process.pid, epoch=start, job=job))
        code = process.wait()
    out = FIELD / (stem + '.out')
    text = out.read_text(errors='replace') if out.exists() else ''
    result = dict(**job, seconds=time.time()-start, returncode=code,
                  finished='Finished:' in text, pre_sha256=sha(path),
                  warnings=[line.strip() for line in text.splitlines() if 'WARNING' in line or 'ERROR' in line])
    save(FIELD / (stem + '_result.json'), result)
    print('FIELD', json.dumps(result), flush=True)
    return result

LUA_HEADER = r'''local app=pf.GetApplication()
function export_one(stem)
 app:NewProject()
 app:OpenFile(stem..'.bof')
 local out=assert(io.open(stem..'_loads.csv','w'))
 out:write('label,frequency_Hz,voltage_real_V,voltage_imag_V,current_real_A,current_imag_A\n')
 for _,config in ipairs(app.Models[1].Configurations:Items()) do
  for _,load in ipairs(config.Loads:Items()) do
   local d=load:GetDataSet()
   for k=1,#d.Axes['Frequency'] do
    local v=d[k].Voltage
    local i=d[k].Current
    out:write(string.format('%s,%.17g,%.17g,%.17g,%.17g,%.17g\n',load.Label,d.Axes['Frequency']:ValueAt(k),v.re,v.im,i.re,i.im))
   end
  end
  for n,current in ipairs(config.SurfaceCurrents:Items()) do
   current:ExportData(stem..'_surface'..n,pf.Enums.CurrentsExportTypeEnum.Both,1)
  end
 end
 out:close()
end
'''

def export(results, tag):
    accepted = [job for job in results if job['finished'] and job['returncode'] == 0]
    if not accepted:
        return
    script = ROOT / ('export_' + tag + '.lua')
    script.write_text(LUA_HEADER + ''.join(f"export_one('field/{job['name']}')\n" for job in accepted), encoding='ascii')
    with (ROOT / ('export_' + tag + '.log')).open('w') as log:
        subprocess.run([POST, '--non-interactive', '--run-script', str(script)], cwd=ROOT,
                       stdout=log, stderr=subprocess.STDOUT, check=True,
                       creationflags=subprocess.CREATE_NO_WINDOW)

def main():
    assert platform.node().upper() == 'DESKTOP-730NDTB'
    ROOT.mkdir(exist_ok=True)
    mode = sys.argv[1]
    if mode == 'pilot':
        assert not (ROOT / 'pilot_results.json').exists()
        FIELD.mkdir(exist_ok=False)
        save(ROOT / 'resources.json', dict(host=platform.node(), available_GiB=psutil.virtual_memory().available/2**30,
                                         cores=psutil.cpu_count(logical=False), python=sys.version))
        jobs = [dict(name=f'{kind}_M0_10000000', kind=kind, level='M0', f_Hz=1e7) for kind in ('AA', 'CC', 'AC')]
        for level in ('M0', 'M1'):
            xy, tri, centre = mesh(level)
            np.savez_compressed(ROOT / f'mesh_{level}.npz', xy_m=xy, triangles=tri, centres_m=centre)
    elif mode == 'sweep':
        old = json.loads((ROOT / 'pilot_results.json').read_text())
        assert all(job['finished'] and job['returncode'] == 0 for job in old)
        assert not (ROOT / 'sweep_results.json').exists()
        jobs = []
        for level in ('M0', 'M1'):
            for kind in ('AA', 'CC', 'AC', 'CA'):
                for frequency in FREQUENCIES:
                    name = f'{kind}_{level}_{int(frequency)}'
                    if not (FIELD / (name + '_result.json')).exists():
                        jobs.append(dict(name=name, kind=kind, level=level, f_Hz=frequency))
    else:
        raise ValueError(mode)
    results = []
    with ThreadPoolExecutor(max_workers=2) as pool:
        futures = [pool.submit(run_one, job) for job in jobs]
        for future in as_completed(futures):
            results.append(future.result())
            save(ROOT / (mode + '_status.json'), results)
    save(ROOT / (mode + '_results.json'), results)
    export(results, mode)
    print('COMPLETE', mode, len(results), flush=True)

if __name__ == '__main__':
    main()
