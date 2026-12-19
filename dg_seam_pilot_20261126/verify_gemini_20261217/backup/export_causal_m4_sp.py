from pathlib import Path
import csv, re, subprocess
import numpy as np
import run_feko_1p5mm_all as base

P = Path(__file__).resolve().parent
FIELD = P / 'field_1p5mm_causal_m2m4'

f_list = [0.3e6, 1e6, 3e6, 10e6, 30e6, 60e6, 100e6, 150e6, 200e6, 250e6, 300e6]
items = [(f'ACA_double_shift2_SP_{int(f/1e3)}k' if f < 1e6 else f'ACA_double_shift2_SP_{int(f/1e6)}M', f) for f in f_list]

lua = FIELD / 'export_m4_sp.lua'
lua.write_text(base.LUA_HEADER + ''.join(f'export_one("{name}")\n' for name, _ in items), encoding='ascii')
subprocess.run([base.POST, '--non-interactive', '--run-script', str(lua)],
               cwd=FIELD, check=True, creationflags=subprocess.CREATE_NO_WINDOW)

rows = []
for name, f_Hz in items:
    S = np.zeros((8, 2), complex)
    with (FIELD / f'{name}_sp.csv').open() as h:
        for r in csv.DictReader(h):
            a, b = map(int, re.findall(r'\d+', r['parameter']))
            S[a - 1, b - 1] = complex(float(r['real']), float(r['imag']))
    for mode in ('DM', 'CM'):
        e = np.zeros(8); e[:2] = [-0.5, 0.5] if mode == 'DM' else [0.5, 0.5]
        v = 0.5 * (e + S @ e[:2])
        i = (e - v) / 50.0
        vd = v[1] - v[0]; vc = 0.5 * (v[0] + v[1])
        den = vd if mode == 'DM' else vc
        Zin = den / ((i[1] - i[0]) / 2.0 if mode == 'DM' else (i[0] + i[1]))
        vals = dict(drive_d=vd, drive_c=vc, Zin=Zin)
        for nm, k in [('NEXT', 4), ('FEXT', 6), ('through', 2)]:
            vals[nm + '_d'] = (v[k + 1] - v[k]) / den
            vals[nm + '_c'] = 0.5 * (v[k + 1] + v[k]) / den
        row = dict(method='FEKO_SK', case='ACA_double_shift2', topo='double_shift2',
                   seam='inner2', level='M1', mode=mode, f_Hz=float(f_Hz),
                   wire_h=0.004, R_load=50.0, sigma_L=base.SIG_AL, sigma_R=base.SIG_CF, sigma_B=base.SIG_AL)
        for k, z in vals.items():
            row[k + '_real'] = float(z.real); row[k + '_imag'] = float(z.imag)
        rows.append(row)

with (P / 'feko_1p5mm_causal_m4_sp.csv').open('w', newline='') as h:
    w = csv.DictWriter(h, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)
print('EXPORTED M4 SP CSV:', len(rows), 'rows!', flush=True)
