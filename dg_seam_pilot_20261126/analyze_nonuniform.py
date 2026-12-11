"""Compare TC_DG_NonUnif (64 graded strips, n_sub_half=10) vs Uniform TC_DG_MTL (48 strips, n_sub_half=6) vs FEKO M1."""
import csv
import json
from pathlib import Path
import numpy as np

P = Path(__file__).resolve().parent


def load(name):
    with (P / name).open() as f:
        return list(csv.DictReader(f))


def z(r, k):
    return complex(float(r[k + '_real']), float(r[k + '_imag']))


def err(a, b):
    return 20.0 * np.log10(abs(a / b)), float(np.angle(a / b, deg=True))


feko = load('feko_seam_responses.csv')
unif = load('dg_seam_responses.csv')
nonu = load('dg_nonuniform_responses.csv')


def get_feko(kind, seam, mode, f):
    rows = [r for r in feko if r['kind'] == kind and r['seam'] == seam and r['mode'] == mode and float(r['f_Hz']) == f and r['level'] == 'M1']
    assert len(rows) == 1
    return rows[0]


def get_row(rows, method, kind, seam, mode, f):
    sub = [r for r in rows if r['method'] == method and r['kind'] == kind and r['seam'] == seam and r['mode'] == mode and float(r['f_Hz']) == f]
    assert len(sub) == 1
    return sub[0]


cases = [
    ('AA', 'continuous'), ('CC', 'continuous'), ('AC', 'continuous'),
    ('AA', 'edge2'), ('CC', 'edge2'), ('AC', 'edge2'), ('AC', 'center1'),
]
freqs = [1e6, 10e6, 100e6, 300e6]

out_rows = []
for mode in ('CM', 'DM'):
    sfx = '_c' if mode == 'CM' else '_d'
    print(f'\n================ {mode} Uniform (48) vs NonUniform (64) vs FEKO M1 ================')
    for kind, seam in cases:
        print(f'  Case: {kind}_{seam}')
        for f in freqs:
            rf = get_feko(kind, seam, mode, f)
            ru = get_row(unif, 'TC_DG_MTL', kind, seam, mode, f)
            rn = get_row(nonu, 'TC_DG_NonUnif', kind, seam, mode, f)
            un_dn, un_pn = err(z(ru, 'NEXT' + sfx), z(rf, 'NEXT' + sfx))
            un_df, un_pf = err(z(ru, 'FEXT' + sfx), z(rf, 'FEXT' + sfx))
            nu_dn, nu_pn = err(z(rn, 'NEXT' + sfx), z(rf, 'NEXT' + sfx))
            nu_df, nu_pf = err(z(rn, 'FEXT' + sfx), z(rf, 'FEXT' + sfx))
            print(
                f'    {f/1e6:3.0f}MHz | Unif48: NEXT({un_dn:+6.2f}dB,{un_pn:+5.1f}deg) FEXT({un_df:+6.2f}dB,{un_pf:+5.1f}deg) '
                f'| NonUnif64: NEXT({nu_dn:+6.2f}dB,{nu_pn:+5.1f}deg) FEXT({nu_df:+6.2f}dB,{nu_pf:+5.1f}deg)'
            )
            out_rows.append(dict(
                kind=kind, seam=seam, mode=mode, f_Hz=f,
                unif_NEXT_dB=un_dn, unif_NEXT_deg=un_pn, unif_FEXT_dB=un_df, unif_FEXT_deg=un_pf,
                nonu_NEXT_dB=nu_dn, nonu_NEXT_deg=nu_pn, nonu_FEXT_dB=nu_df, nonu_FEXT_deg=nu_pf,
            ))

print('\n=== AGGREGATE SUMMARY (All 1-300 MHz AND 10-300 MHz) ===')
for label, fmin in [('1-300 MHz', 1e6), ('10-300 MHz', 10e6)]:
    print(f'\n--- {label} ---')
    for grp, seams in [('ALL_7_CASES', ('continuous', 'edge2', 'center1')),
                       ('SEAMS_ONLY (edge2+center1)', ('edge2', 'center1')),
                       ('AC_center1_ONLY', ('center1',))]:
        print(f'  [{grp}]')
        for mode in ('CM', 'DM'):
            sub = [r for r in out_rows if r['mode'] == mode and r['seam'] in seams and r['f_Hz'] >= fmin]
            for tag, pfx in [('Unif48   ', 'unif'), ('NonUnif64', 'nonu')]:
                mn = np.mean([abs(r[pfx + '_NEXT_dB']) for r in sub])
                mf = np.mean([abs(r[pfx + '_FEXT_dB']) for r in sub])
                mx = max(max(abs(r[pfx + '_NEXT_dB']), abs(r[pfx + '_FEXT_dB'])) for r in sub)
                mp = np.mean([0.5 * (abs(r[pfx + '_NEXT_deg']) + abs(r[pfx + '_FEXT_deg'])) for r in sub])
                print(f'    {mode} {tag}: mean|NEXT|={mn:5.2f} dB, mean|FEXT|={mf:5.2f} dB, max|dB|={mx:5.2f} dB, mean|deg|={mp:5.1f}')

with (P / 'nonuniform_comparison_summary.csv').open('w', newline='') as h:
    w = csv.DictWriter(h, fieldnames=list(out_rows[0]))
    w.writeheader()
    w.writerows(out_rows)
