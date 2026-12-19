"""Audit FEKO M1 vs M2 fine-mesh convergence (and TC-DG-MTL vs both M1 & M2)
across 3 representative topologies x 3 frequencies (10, 100, 300 MHz = 9 points):
  - Case S1 (AC_edge2): 10 & 100 MHz (archived M2) + 300 MHz (new M2)
  - Case S2 (AC_center1): 10, 100, 300 MHz (new M2)
  - Case M3 (M3_double_stagger): 10, 100, 300 MHz (new M2)
"""
from pathlib import Path
import csv, json
import numpy as np

CAMP = Path(__file__).resolve().parent


def dB(z):
    return float(20.0 * np.log10(max(abs(z), 1e-30)))


def deg(z):
    return float(np.degrees(np.angle(z)))


def wrap_deg(d):
    return float((d + 180.0) % 360.0 - 180.0)


def main():
    # Load M1 & archived S1 M2 from feko_1p5mm_responses_dense.csv
    feko_m1 = {}
    feko_m2 = {}
    for r in csv.DictReader((CAMP / 'feko_1p5mm_responses_dense.csv').open()):
        if r['mode'] != 'CM':
            continue
        key = (r['case'], round(float(r['f_Hz']), 1))
        zn = complex(float(r['NEXT_c_real']), float(r['NEXT_c_imag']))
        zf = complex(float(r['FEXT_c_real']), float(r['FEXT_c_imag']))
        if r['level'] == 'M1':
            feko_m1[key] = (zn, zf)
        elif r['level'] == 'M2':
            feko_m2[key] = (zn, zf)

    # Load new 7 M2 solves from feko_1p5mm_m2_convergence.csv
    for r in csv.DictReader((CAMP / 'feko_1p5mm_m2_convergence.csv').open()):
        if r['mode'] != 'CM':
            continue
        # Map case name to dense CSV case name
        c = r['case']
        key = (c, round(float(r['f_Hz']), 1))
        zn = complex(float(r['xt_next_real']), float(r['xt_next_imag']))
        zf = complex(float(r['xt_fext_real']), float(r['xt_fext_imag']))
        feko_m2[key] = (zn, zf)

    # Load TC-DG-MTL unified SK3 results without overwriting primary S1 grid with E6 grid
    tc = {}
    for fname in ('dg_1p5mm_fig2_responses.csv', 'dg_1p5mm_e6_responses.csv'):
        p = CAMP / fname
        if not p.exists():
            continue
        for r in csv.DictReader(p.open()):
            if r.get('method') != 'TC_DG_MTL' or r.get('mode') != 'CM':
                continue
            key = (r['case'], round(float(r['f_Hz']), 1))
            if key in tc:
                continue  # Preserve primary single-seam S1 grid from fig2_responses.csv
            zn = complex(float(r['NEXT_c_real']), float(r['NEXT_c_imag']))
            zf = complex(float(r['FEXT_c_real']), float(r['FEXT_c_imag']))
            tc[key] = (zn, zf)

    # Map M3 case name in feko_1p5mm_responses_dense.csv if needed
    m3_candidates = sorted({k[0] for k in feko_m1 if 'stagger' in k[0].lower() or 'm3' in k[0].lower()})
    m3_name = m3_candidates[0] if m3_candidates else 'M3_double_stagger'
    print('Detected M3 case name in M1 CSV:', m3_name)

    cases = [
        ('Case S1 (Edge)', 'AC_edge2', 'AC_edge2'),
        ('Case S2 (Center)', 'AC_center1', 'AC_center1'),
        ('Case M3 (Stagger)', m3_name, 'M3_double_stagger'),
    ]
    freqs = [10e6, 100e6, 300e6]

    out = {}
    print(f'{"Case":20s} {"f(MHz)":>6s} | {"M1(dB)":>7s} {"M2(dB)":>7s} {"|M2-M1|":>8s} {"dPhi":>6s} | {"TC(dB)":>7s} {"|TC-M1|":>8s} {"|TC-M2|":>8s}')
    print('-' * 95)
    for label, c_m1, c_m2 in cases:
        rows = []
        for f in freqs:
            z1n, z1f = feko_m1[(c_m1, f)]
            z2n, z2f = feko_m2[(c_m2, f)]
            ztn, ztf = tc[(c_m1, f)]
            d_m12_n = abs(dB(z2n) - dB(z1n))
            d_m12_f = abs(dB(z2f) - dB(z1f))
            p_m12 = abs(wrap_deg(deg(z2n) - deg(z1n)))
            d_tc_m1 = abs(dB(ztn) - dB(z1n))
            d_tc_m2 = abs(dB(ztn) - dB(z2n))
            rows.append(dict(
                f_MHz=int(f / 1e6),
                M1_NEXT_dB=round(dB(z1n), 3), M2_NEXT_dB=round(dB(z2n), 3), TC_NEXT_dB=round(dB(ztn), 3),
                diff_M2_M1_NEXT_dB=round(d_m12_n, 3), diff_M2_M1_FEXT_dB=round(d_m12_f, 3),
                diff_M2_M1_deg=round(p_m12, 2),
                err_TC_vs_M1_dB=round(d_tc_m1, 3), err_TC_vs_M2_dB=round(d_tc_m2, 3),
            ))
            print(f'{label:20s} {int(f/1e6):6d} | {dB(z1n):7.3f} {dB(z2n):7.3f} {d_m12_n:7.3f}  {p_m12:5.2f} | {dB(ztn):7.3f} {d_tc_m1:7.3f}  {d_tc_m2:7.3f}')
        out[label] = rows

    (CAMP / 'm2_convergence_audit.json').write_text(json.dumps(out, indent=2), encoding='utf-8')
    print('\nSaved m2_convergence_audit.json!')


if __name__ == '__main__':
    main()
