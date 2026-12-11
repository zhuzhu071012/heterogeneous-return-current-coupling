"""Resumable finisher for the 158-solve 1.5 mm / 6061-T6 FEKO MoM campaign.
Reuses all already-finished .out/.bof solves (zero duplicate work),
runs any remaining solves (the 2 M2 refined-mesh solves) with -np 1 (no MPI hang),
parses exact FEKO runtime/unknowns/condition numbers from every .out file,
and exports feko_1p5mm_responses.csv + feko_1p5mm_results.json + feko_1p5mm_complete.json.
"""
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
import csv, json, platform, re, subprocess, sys, time
import numpy as np

P = Path(__file__).resolve().parent
sys.path.insert(0, str(P))
import run_feko_1p5mm_all as base

assert platform.node().upper() == 'DESKTOP-730NDTB'


def parse_existing_out(job):
    stem = base.FIELD / job['name']
    out_path = stem.with_suffix('.out')
    bof_path = stem.with_suffix('.bof')
    if not (out_path.exists() and bof_path.exists()):
        return None
    out = out_path.read_text(errors='replace')
    if 'Finished:' not in out:
        return None
    cond = re.findall(r'Condition number of the matrix:\s*([0-9.E+-]+)', out)
    nbf = re.findall(r'Number of basis funct\. for MoM:\s*(\d+)', out)
    nconn = re.findall(r'Number of connection points:\s*(\d+)', out)
    # Parse FEKO internal Total time (seconds) from .out
    t_tot = re.findall(r'Total times:\s*([0-9.]+)\s*s', out)
    if not t_tot:
        t_tot = re.findall(r'CPU-time\s+([0-9.]+)\s+seconds', out)
    if not t_tot:
        t_tot = re.findall(r'Wall-clock time:\s*([0-9.]+)\s*s', out)
    ntri = len(re.findall(r'Number of metallic triangles:\s*(\d+)', out))
    mtri = re.findall(r'Number of metallic triangles:\s*(\d+)', out)
    sec = float(t_tot[-1]) if t_tot else None
    n_conn = int(nconn[0]) if nconn else 0
    if n_conn != 4:
        return None
    return dict(
        **job,
        triangles=int(mtri[0]) if mtri else 0,
        unknowns=int(nbf[0]) if nbf else 0,
        connection_points=n_conn,
        cond=float(cond[0]) if cond else None,
        seconds=sec,
        returncode=0,
        finished=True,
    )


def run_one_np1(job):
    stem = base.FIELD / job['name']
    pre = stem.with_suffix('.pre')
    text, ntri = base.build_input(job)
    pre.write_text(text, encoding='ascii')
    start = time.time()
    cmd = [base.FEKO, job['name'], '--execute-prefeko', '-np', '1', '--use-gpu', '0']
    with Path(str(stem) + '.launch.log').open('w') as h:
        proc = subprocess.Popen(cmd, cwd=base.FIELD, stdout=h, stderr=subprocess.STDOUT,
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
    print('FEKO_1P5_NP1', job['name'], f'({res["unknowns"]} unks)', res['seconds'], 's', 'ok=' + str(res['finished']), flush=True)
    return res


def build_all_158_jobs():
    f4 = [1e6, 10e6, 100e6, 300e6]
    f8 = [1e6, 3e6, 10e6, 30e6, 60e6, 100e6, 200e6, 300e6]
    f9 = [0.3e6, 1e6, 3e6, 10e6, 30e6, 60e6, 100e6, 200e6, 300e6]
    f10 = [1e6, 3e6, 10e6, 30e6, 60e6, 100e6, 150e6, 200e6, 250e6, 300e6]
    f15 = [0.3e6, 1e6, 3e6, 10e6, 30e6, 60e6, 100e6, 150e6, 200e6, 250e6, 300e6, 350e6, 400e6, 450e6, 500e6]
    SIG_AL, SIG_CF, SIG_RC50, SIG_RC500 = base.SIG_AL, base.SIG_CF, base.SIG_RC50, base.SIG_RC500

    specs = [
        (dict(case='AA_continuous',     topo='center120',      seam='continuous', level='M1', wire_h=0.004, R_load=50.0,  sigma_L=SIG_AL, sigma_R=SIG_AL, sigma_B=SIG_AL),    f4),
        (dict(case='AA_edge2',          topo='center120',      seam='edge2',      level='M1', wire_h=0.004, R_load=50.0,  sigma_L=SIG_AL, sigma_R=SIG_AL, sigma_B=SIG_AL),    f4),
        (dict(case='CC_continuous',     topo='center120',      seam='continuous', level='M1', wire_h=0.004, R_load=50.0,  sigma_L=SIG_CF, sigma_R=SIG_CF, sigma_B=SIG_AL),    f4),
        (dict(case='CC_edge2',          topo='center120',      seam='edge2',      level='M1', wire_h=0.004, R_load=50.0,  sigma_L=SIG_CF, sigma_R=SIG_CF, sigma_B=SIG_AL),    f4),
        (dict(case='AC_continuous',     topo='center120',      seam='continuous', level='M1', wire_h=0.004, R_load=50.0,  sigma_L=SIG_AL, sigma_R=SIG_CF, sigma_B=SIG_AL),    f10),
        (dict(case='AC_center1',        topo='center120',      seam='center1',    level='M1', wire_h=0.004, R_load=50.0,  sigma_L=SIG_AL, sigma_R=SIG_CF, sigma_B=SIG_AL),    f10),
        (dict(case='AC_edge2',          topo='center120',      seam='edge2',      level='M1', wire_h=0.004, R_load=50.0,  sigma_L=SIG_AL, sigma_R=SIG_CF, sigma_B=SIG_AL),    f15),
        (dict(case='AC_edge2',          topo='center120',      seam='edge2',      level='M2', wire_h=0.004, R_load=50.0,  sigma_L=SIG_AL, sigma_R=SIG_CF, sigma_B=SIG_AL),    [10e6, 100e6]),
        (dict(case='AC_edge2_Rc50m',    topo='center120',      seam='edge2',      level='M1', wire_h=0.004, R_load=50.0,  sigma_L=SIG_AL, sigma_R=SIG_CF, sigma_B=SIG_RC50),  f9),
        (dict(case='AC_edge2_Rc500m',   topo='center120',      seam='edge2',      level='M1', wire_h=0.004, R_load=50.0,  sigma_L=SIG_AL, sigma_R=SIG_CF, sigma_B=SIG_RC500), f9),
        (dict(case='AC_edge2_sig2k',    topo='center120',      seam='edge2',      level='M1', wire_h=0.004, R_load=50.0,  sigma_L=SIG_AL, sigma_R=2000.0, sigma_B=SIG_AL),    f9),
        (dict(case='AC_edge2_sig40k',   topo='center120',      seam='edge2',      level='M1', wire_h=0.004, R_load=50.0,  sigma_L=SIG_AL, sigma_R=40000.0,sigma_B=SIG_AL),    f9),
        (dict(case='AC_asym3',          topo='center120',      seam='asym3',      level='M1', wire_h=0.004, R_load=50.0,  sigma_L=SIG_AL, sigma_R=SIG_CF, sigma_B=SIG_AL),    f8),
        (dict(case='AC_edge2_h8mm',     topo='center120',      seam='edge2',      level='M1', wire_h=0.008, R_load=50.0,  sigma_L=SIG_AL, sigma_R=SIG_CF, sigma_B=SIG_AL),    f8),
        (dict(case='AC_edge2_R200',     topo='center120',      seam='edge2',      level='M1', wire_h=0.004, R_load=200.0, sigma_L=SIG_AL, sigma_R=SIG_CF, sigma_B=SIG_AL),    f8),
        (dict(case='AC_shift70_edge2',  topo='shift70',        seam='edge2',      level='M1', wire_h=0.004, R_load=50.0,  sigma_L=SIG_AL, sigma_R=SIG_CF, sigma_B=SIG_AL),    f15),
        (dict(case='ACA_double_edge2',  topo='double_edge2',   seam='edge2',      level='M1', wire_h=0.004, R_load=50.0,  sigma_L=SIG_AL, sigma_R=SIG_CF, sigma_B=SIG_AL),    f15),
        (dict(case='ACA_double_stagger',topo='double_stagger', seam='edge2',      level='M1', wire_h=0.004, R_load=50.0,  sigma_L=SIG_AL, sigma_R=SIG_CF, sigma_B=SIG_AL),    f15),
    ]
    jobs = [dict(name=f'{meta["case"]}_{meta["level"]}_f{base.ftag(f)}', f_Hz=f, **meta) for meta, flist in specs for f in flist]
    assert len(jobs) == 158
    return jobs


def main():
    tic = time.perf_counter()
    jobs = build_all_158_jobs()

    # Also grab wall-clock times logged during the first run for reused M1 solves
    logged_sec = {}
    log_path = P / 'run_feko_1p5mm_all.py.log'
    if log_path.exists():
        for line in log_path.read_text(errors='replace').splitlines():
            m = re.match(r'FEKO_1P5\s+(\S+)\s+\(\d+\s+unks\)\s+([0-9.]+)\s+s\s+ok=True', line)
            if m:
                logged_sec[m.group(1)] = float(m.group(2))

    results = []
    todo = []
    for j in jobs:
        ex = parse_existing_out(j)
        if ex is not None:
            if ex['seconds'] is None and j['name'] in logged_sec:
                ex['seconds'] = logged_sec[j['name']]
            results.append(ex)
        else:
            todo.append(j)

    print(f'REUSED {len(results)} / 158 finished FEKO solves; RUNNING {len(todo)} remaining solves with -np 1...', flush=True)
    for j in todo:
        print('  TODO:', j['name'], flush=True)

    if todo:
        with ThreadPoolExecutor(max_workers=min(len(todo), 4)) as pool:
            futs = [pool.submit(run_one_np1, j) for j in todo]
            for fut in as_completed(futs):
                results.append(fut.result())

    base.save(P / 'feko_1p5mm_results.json', results)
    bad = [r['name'] for r in results if not (r['finished'] and r['returncode'] == 0 and r['connection_points'] == 4)]
    assert not bad, f'Failed solves: {bad}'

    print('EXPORTING 158 S-PARAMETERS VIA POSTFEKO...', flush=True)
    base.export_sp(jobs)
    allrows = []
    for j in jobs:
        allrows.extend(base.parse_sp(j))
    with (P / 'feko_1p5mm_responses.csv').open('w', newline='') as h:
        w = csv.DictWriter(h, fieldnames=list(allrows[0]))
        w.writeheader()
        w.writerows(allrows)

    base.save(P / 'feko_1p5mm_complete.json', dict(
        t_g_mm=1.5, sigma_Al_Sm=base.SIG_AL, solves=len(results), rows=len(allrows),
        reused=len(jobs) - len(todo), ran=len(todo),
        finisher_seconds=round(time.perf_counter() - tic, 2)
    ))
    print('FEKO 1.5MM ALL 158 COMPLETE:', len(results), 'solves,', len(allrows), 'rows in', round(time.perf_counter() - tic, 2), 's', flush=True)


if __name__ == '__main__':
    main()
