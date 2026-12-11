"""Analyze Step 1 (FEKO seam pilot) and Step 2 (Legacy DG vs TC-DG-MTL vs TC-DG-noLy)."""
import csv, json
from pathlib import Path
import numpy as np

P = Path(__file__).resolve().parent


def load(name):
    with (P / name).open() as f:
        return list(csv.DictReader(f))


def z(r, k):
    return complex(float(r[k + '_real']), float(r[k + '_imag']))


def dB(v):
    return 20.0 * np.log10(max(abs(v), 1e-30))


def err(a, b):
    return 20.0 * np.log10(abs(a / b)), float(np.angle(a / b, deg=True))


feko = load('feko_seam_responses.csv')
dg = load('dg_seam_responses.csv')

def get_feko(kind, seam, mode, f, level='M1'):
    rows = [r for r in feko if r['kind'] == kind and r['seam'] == seam and r['mode'] == mode and float(r['f_Hz']) == f and r['level'] == level]
    assert len(rows) == 1, (kind, seam, mode, f, level, len(rows))
    return rows[0]

def get_dg(method, kind, seam, mode, f):
    rows = [r for r in dg if r['method'] == method and r['kind'] == kind and r['seam'] == seam and r['mode'] == mode and float(r['f_Hz']) == f]
    assert len(rows) == 1, (method, kind, seam, mode, f, len(rows))
    return rows[0]

print('=== 1. FEKO REFERENCE MESH CONVERGENCE: M1 (7092) -> M2 (20902) on AC_edge2 ===')
for f in (10e6, 100e6):
    for mode in ('CM', 'DM'):
        sfx = '_c' if mode == 'CM' else '_d'
        r1 = get_feko('AC', 'edge2', mode, f, 'M1')
        r2 = get_feko('AC', 'edge2', mode, f, 'M2')
        for ch in ('NEXT', 'FEXT', 'Zin'):
            k = ch if ch == 'Zin' else ch + sfx
            dd, dp = err(z(r2, k), z(r1, k))
            print(f'  f={f/1e6:3.0f}MHz {mode} {ch:4s}: M1->M2 = {dd:+.3f} dB, {dp:+.3f} deg')

print('\n=== 2. FEKO PHYSICS DISCOVERY: SEAM EFFECT (edge2 / center1 vs continuous) ===')
for mode in ('CM', 'DM'):
    sfx = '_c' if mode == 'CM' else '_d'
    print(f'\n--- {mode} NEXT / FEXT (dB) and Delta vs Continuous ---')
    for f in (1e6, 10e6, 100e6, 300e6):
        print(f'  f = {f/1e6:3.0f} MHz:')
        for kind in ('AA', 'CC', 'AC'):
            rc = get_feko(kind, 'continuous', mode, f)
            re2 = get_feko(kind, 'edge2', mode, f)
            nc, fc = dB(z(rc, 'NEXT' + sfx)), dB(z(rc, 'FEXT' + sfx))
            ne, fe = dB(z(re2, 'NEXT' + sfx)), dB(z(re2, 'FEXT' + sfx))
            extra = ''
            if kind == 'AC':
                rc1 = get_feko('AC', 'center1', mode, f)
                n1, f1 = dB(z(rc1, 'NEXT' + sfx)), dB(z(rc1, 'FEXT' + sfx))
                extra = f' | center1: NEXT={n1:6.2f} ({n1-nc:+6.2f}dB), FEXT={f1:6.2f} ({f1-fc:+6.2f}dB)'
            print(f'    {kind}: cont NEXT={nc:6.2f} FEXT={fc:6.2f} | edge2: NEXT={ne:6.2f} ({ne-nc:+6.2f}dB), FEXT={fe:6.2f} ({fe-fc:+6.2f}dB){extra}')

print('\n=== 3. MODEL COMPARISON vs FEKO M1: Legacy_DG vs TC_DG_MTL vs TC_DG_noLy ===')
summary_rows = []
for mode in ('CM', 'DM'):
    sfx = '_c' if mode == 'CM' else '_d'
    print(f'\n================ {mode} NEXT (Model - FEKO M1) ================')
    for kind, seam in [('AA', 'continuous'), ('CC', 'continuous'), ('AC', 'continuous'),
                       ('AA', 'edge2'), ('CC', 'edge2'), ('AC', 'edge2'), ('AC', 'center1')]:
        print(f'\n  Case: {kind}_{seam}')
        for f in (1e6, 10e6, 100e6, 300e6):
            rf = get_feko(kind, seam, mode, f)
            parts = []
            for m in ('Legacy_DG', 'TC_DG_MTL', 'TC_DG_noLy'):
                rm = get_dg(m, kind, seam, mode, f)
                dn, pn = err(z(rm, 'NEXT' + sfx), z(rf, 'NEXT' + sfx))
                df, pf = err(z(rm, 'FEXT' + sfx), z(rf, 'FEXT' + sfx))
                parts.append(f'{m:10s}: NEXT({dn:+6.2f}dB,{pn:+6.1f}deg) FEXT({df:+6.2f}dB,{pf:+6.1f}deg)')
                summary_rows.append(dict(method=m, kind=kind, seam=seam, mode=mode, f_Hz=f,
                                         NEXT_dB=dn, NEXT_deg=pn, FEXT_dB=df, FEXT_deg=pf))
            print(f'    {f/1e6:3.0f}MHz | ' + ' | '.join(parts))

print('\n=== 4. AGGREGATE ERROR SUMMARY (10, 100, 300 MHz — excluding 1MHz FEKO cond=2e10) ===')
for seam_grp, seams in [('ALL_SEAMS (edge2 + center1)', ('edge2', 'center1')), ('CONTINUOUS', ('continuous',))]:
    print(f'\n--- {seam_grp} ---')
    for mode in ('CM', 'DM'):
        for m in ('Legacy_DG', 'TC_DG_MTL', 'TC_DG_noLy'):
            sub = [r for r in summary_rows if r['method'] == m and r['mode'] == mode and r['seam'] in seams and r['f_Hz'] >= 10e6]
            mn = np.mean([abs(r['NEXT_dB']) for r in sub])
            mf = np.mean([abs(r['FEXT_dB']) for r in sub])
            mx = max(max(abs(r['NEXT_dB']), abs(r['FEXT_dB'])) for r in sub)
            mp = np.mean([0.5*(abs(r['NEXT_deg']) + abs(r['FEXT_deg'])) for r in sub])
            print(f'  {mode} {m:10s}: mean|dB| NEXT={mn:5.2f}, FEXT={mf:5.2f}, max|dB|={mx:5.2f}, mean|deg|={mp:5.1f}')

with (P / 'comparison_summary.csv').open('w', newline='') as h:
    w = csv.DictWriter(h, fieldnames=list(summary_rows[0]))
    w.writeheader()
    w.writerows(summary_rows)
