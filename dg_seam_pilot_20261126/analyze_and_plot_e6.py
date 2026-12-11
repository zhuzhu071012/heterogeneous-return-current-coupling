"""Analyze Experiment E6 (100 kHz - 500 MHz broadband + shifted seam + 3-panel double seam)
and generate publication-grade IEEE T-EMC figures.
"""
import csv
import json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LogNorm

P = Path(__file__).resolve().parent

plt.rcParams.update({
    'font.family': 'DejaVu Sans',
    'font.size': 9.5,
    'axes.titlesize': 10.5,
    'axes.labelsize': 9.5,
    'legend.fontsize': 8.0,
    'xtick.labelsize': 8.5,
    'ytick.labelsize': 8.5,
    'figure.dpi': 220,
})


def load_csv(name):
    with (P / name).open() as f:
        return list(csv.DictReader(f))


def z(r, k):
    return complex(float(r[k + '_real']), float(r[k + '_imag']))


def dB(v):
    return 20.0 * np.log10(max(abs(v), 1e-30))


def err(a, b):
    return 20.0 * np.log10(abs(a / b)), float(np.angle(a / b, deg=True))


def main():
    feko_e6 = load_csv('feko_e6_responses.csv')
    feko_s1 = load_csv('feko_seam_responses.csv')
    dg_e6 = load_csv('dg_e6_responses.csv')

    # Merge Step 1 AC_edge2 (1, 10, 100, 300 MHz) into FEKO E6 dictionary
    feko_by_case = {}
    for r in feko_e6:
        key = (r['case'], r['mode'], round(float(r['f_Hz']), 1))
        feko_by_case[key] = r
    for r in feko_s1:
        if r['kind'] == 'AC' and r['seam'] == 'edge2' and r['level'] == 'M1':
            key = ('AC_edge2', r['mode'], round(float(r['f_Hz']), 1))
            feko_by_case[key] = r

    dg_by_key = {}
    for r in dg_e6:
        key = (r['method'], r['case'], r['mode'], round(float(r['f_Hz']), 1))
        dg_by_key[key] = r

    cases = ['AC_edge2', 'AC_shift70_edge2', 'ACA_double_edge2', 'ACA_double_stagger']
    summary_rows = []

    print('=== E6 QUANTITATIVE COMPARISON vs FEKO M1 (0.3 - 500 MHz) ===')
    for mode in ('CM', 'DM'):
        sfx = '_c' if mode == 'CM' else '_d'
        print(f'\n================ {mode} ================')
        for c in cases:
            f_list = sorted(k[2] for k in feko_by_case if k[0] == c and k[1] == mode)
            print(f'  Case: {c} ({len(f_list)} FEKO pts)')
            for f in f_list:
                rf = feko_by_case[(c, mode, f)]
                rt = dg_by_key[('TC_DG_MTL', c, mode, f)]
                rl = dg_by_key[('Legacy_DG', c, mode, f)]
                tn, tnp = err(z(rt, 'NEXT' + sfx), z(rf, 'NEXT' + sfx))
                tf, tfp = err(z(rt, 'FEXT' + sfx), z(rf, 'FEXT' + sfx))
                ln, lnp = err(z(rl, 'NEXT' + sfx), z(rf, 'NEXT' + sfx))
                lf, lfp = err(z(rl, 'FEXT' + sfx), z(rf, 'FEXT' + sfx))
                print(
                    f'    {f/1e6:6.1f}MHz | Legacy: NEXT({ln:+6.2f}dB) FEXT({lf:+6.2f}dB) '
                    f'| TC-DG: NEXT({tn:+6.2f}dB,{tnp:+5.1f}deg) FEXT({tf:+6.2f}dB,{tfp:+5.1f}deg)'
                )
                summary_rows.append(dict(
                    case=c, mode=mode, f_Hz=f,
                    leg_NEXT_dB=ln, leg_FEXT_dB=lf, leg_NEXT_deg=lnp, leg_FEXT_deg=lfp,
                    tc_NEXT_dB=tn, tc_FEXT_dB=tf, tc_NEXT_deg=tnp, tc_FEXT_deg=tfp,
                ))

    print('\n=== E6 AGGREGATE SUMMARY BY BAND ===')
    agg = {}
    for band_name, fmax in [('<=300 MHz', 300.1e6), ('<=500 MHz (Full E6)', 500.1e6)]:
        print(f'\n--- {band_name} ---')
        for c_grp, clist in [('ALL_4_CASES', cases), ('NEW_3_MULTISEAM_SHIFT', cases[1:])]:
            for mode in ('CM', 'DM'):
                sub = [r for r in summary_rows if r['mode'] == mode and r['case'] in clist and r['f_Hz'] <= fmax]
                l_mn = np.mean([abs(r['leg_NEXT_dB']) for r in sub])
                l_mf = np.mean([abs(r['leg_FEXT_dB']) for r in sub])
                l_mx = max(max(abs(r['leg_NEXT_dB']), abs(r['leg_FEXT_dB'])) for r in sub)
                t_mn = np.mean([abs(r['tc_NEXT_dB']) for r in sub])
                t_mf = np.mean([abs(r['tc_FEXT_dB']) for r in sub])
                t_mx = max(max(abs(r['tc_NEXT_dB']), abs(r['tc_FEXT_dB'])) for r in sub)
                t_mp = np.mean([0.5 * (abs(r['tc_NEXT_deg']) + abs(r['tc_FEXT_deg'])) for r in sub])
                print(
                    f'  {c_grp:22s} {mode} | Legacy mean={l_mn:5.2f}/{l_mf:5.2f} max={l_mx:5.2f} dB '
                    f'| TC-DG mean={t_mn:5.2f}/{t_mf:5.2f} max={t_mx:5.2f} dB, phase={t_mp:4.1f} deg'
                )
                agg[f'{band_name}|{c_grp}|{mode}'] = dict(
                    leg_mean_NEXT=round(float(l_mn), 3), leg_mean_FEXT=round(float(l_mf), 3), leg_max=round(float(l_mx), 3),
                    tc_mean_NEXT=round(float(t_mn), 3), tc_mean_FEXT=round(float(t_mf), 3), tc_max=round(float(t_mx), 3),
                    tc_mean_deg=round(float(t_mp), 2), n_pts=len(sub),
                )

    with (P / 'e6_comparison_summary.csv').open('w', newline='') as h:
        w = csv.DictWriter(h, fieldnames=list(summary_rows[0]))
        w.writeheader()
        w.writerows(summary_rows)
    (P / 'e6_aggregate_metrics.json').write_text(json.dumps(agg, indent=2), encoding='utf-8')

    # --- Figure 1: Broadband 100 kHz - 500 MHz CM Crosstalk across all 4 topologies ---
    fig, axes = plt.subplots(2, 2, figsize=(12.2, 8.2), sharex=True, sharey=True)
    titles = {
        'AC_edge2': '(a) Centered Seam (x = 120 mm, Al–CFRP, edge2)',
        'AC_shift70_edge2': '(b) Shifted Seam (x = 70 mm, Al–CFRP, edge2)',
        'ACA_double_edge2': '(c) Double Seam (x = 80 & 160 mm, Al–CFRP–Al, edge2+edge2)',
        'ACA_double_stagger': '(d) Staggered Double Seam (x = 80 edge2 + x = 160 center1)',
    }

    for ax, c in zip(axes.ravel(), cases):
        f_dg = np.array(sorted(k[3] for k in dg_by_key if k[0] == 'TC_DG_MTL' and k[1] == c and k[2] == 'CM'))
        f_MHz = f_dg / 1e6
        tc_n = [dB(z(dg_by_key[('TC_DG_MTL', c, 'CM', f)], 'NEXT_c')) for f in f_dg]
        tc_f = [dB(z(dg_by_key[('TC_DG_MTL', c, 'CM', f)], 'FEXT_c')) for f in f_dg]
        lg_n = [dB(z(dg_by_key[('Legacy_DG', c, 'CM', f)], 'NEXT_c')) for f in f_dg]

        f_fk = np.array(sorted(k[2] for k in feko_by_case if k[0] == c and k[1] == 'CM'))
        fk_n = [dB(z(feko_by_case[(c, 'CM', f)], 'NEXT_c')) for f in f_fk]
        fk_f = [dB(z(feko_by_case[(c, 'CM', f)], 'FEXT_c')) for f in f_fk]

        ax.semilogx(f_MHz, tc_n, color='#1f77b4', lw=2.0, label='TC-DG-MTL NEXT')
        ax.semilogx(f_MHz, tc_f, color='#d62728', lw=1.8, ls='--', label='TC-DG-MTL FEXT')
        ax.semilogx(f_MHz, lg_n, color='#7f7f7f', lw=1.4, ls=':', label='Legacy DG NEXT')
        ax.scatter(f_fk / 1e6, fk_n, color='#1f77b4', edgecolor='black', s=42, zorder=5, marker='o', label='FEKO M1 NEXT')
        ax.scatter(f_fk / 1e6, fk_f, color='#d62728', edgecolor='black', s=44, zorder=5, marker='^', label='FEKO M1 FEXT')

        # Shade >300 MHz quasi-TEM transition region
        ax.axvspan(300, 500, color='#fff2cc', alpha=0.55, zorder=0)
        if c == 'AC_edge2':
            ax.text(395, -16.5, 'L > λ/4\n(300–500 MHz)', fontsize=7.5, ha='center', va='top', color='#7f6000')

        sub300 = [r for r in summary_rows if r['case'] == c and r['mode'] == 'CM' and r['f_Hz'] <= 300.1e6]
        sub500 = [r for r in summary_rows if r['case'] == c and r['mode'] == 'CM']
        e300 = np.mean([0.5 * (abs(r['tc_NEXT_dB']) + abs(r['tc_FEXT_dB'])) for r in sub300])
        e500 = np.mean([0.5 * (abs(r['tc_NEXT_dB']) + abs(r['tc_FEXT_dB'])) for r in sub500])
        ax.text(
            0.03, 0.94,
            f'Mean |err| (≤300 MHz): {e300:.2f} dB\nMean |err| (≤500 MHz): {e500:.2f} dB',
            transform=ax.transAxes, va='top', fontsize=8.0,
            bbox=dict(boxstyle='round,pad=0.3', fc='white', ec='#cccccc', alpha=0.92),
        )
        ax.set_title(titles[c], fontweight='bold')
        ax.grid(True, which='both', ls='--', alpha=0.35)
        ax.set_xlim(0.1, 550)
        ax.set_ylim(-82, -10)

    axes[0, 0].legend(loc='lower left', framealpha=0.92, ncol=2)
    axes[1, 0].set_xlabel('Frequency (MHz)')
    axes[1, 1].set_xlabel('Frequency (MHz)')
    axes[0, 0].set_ylabel('CM Crosstalk (dB)')
    axes[1, 0].set_ylabel('CM Crosstalk (dB)')
    fig.suptitle('Experiment E6: Broadband (0.1–500 MHz) Centered, Shifted & Multi-Seam CM Validation',
                 fontsize=12, fontweight='bold', y=0.98)
    fig.tight_layout(rect=[0, 0, 1, 0.955])
    fig.savefig(P / 'e6_broadband_multiseam.png', dpi=300)
    plt.close(fig)

    # --- Figure 2: Multi-Seam 2D Current Vector Maps (100 MHz) + Broadband DM Validation ---
    cmap_data = np.load(P / 'dg_e6_current_maps.npz')
    fig2, axes2 = plt.subplots(2, 2, figsize=(12.2, 8.2))

    # Top row: 2D vector maps for AC_shift70_edge2 and ACA_double_stagger
    cur_specs = [
        (axes2[0, 0], 'AC_shift70_edge2', '(a) Shifted Seam (x = 70 mm) @ 100 MHz',
         [(69, 71, [(-42.5, -37.5), (37.5, 42.5)])]),
        (axes2[0, 1], 'ACA_double_stagger', '(b) Staggered Double Seam (80 & 160 mm) @ 100 MHz',
         [(79, 81, [(-42.5, -37.5), (37.5, 42.5)]), (159, 161, [(-2.5, 2.5)])]),
    ]
    for ax, tag, title, seam_draw in cur_specs:
        x_mid = cmap_data[tag + '_x_mid'] * 1e3
        x_nodes = cmap_data[tag + '_x_nodes'] * 1e3
        sy = cmap_data[tag + '_strip_y'] * 1e3
        Jx = cmap_data[tag + '_Jx']           # (n_spans, ng)
        Jy_nodes = cmap_data[tag + '_Jy_nodes']  # (n_nodes, ng-1)

        # Interpolate Jy to (x_mid, sy) for clean magnitude & quiver
        Jy_at_y = np.zeros((len(x_nodes), len(sy)), dtype=complex)
        Jy_at_y[:, 0] = Jy_nodes[:, 0]
        Jy_at_y[:, -1] = Jy_nodes[:, -1]
        Jy_at_y[:, 1:-1] = 0.5 * (Jy_nodes[:, :-1] + Jy_nodes[:, 1:])
        Jy_mid = 0.5 * (Jy_at_y[:-1, :] + Jy_at_y[1:, :])
        # Zero Jy inside seam gaps
        for xL, xR, _ in seam_draw:
            in_g = (x_mid > xL) & (x_mid < xR)
            Jy_mid[in_g, :] = 0.0

        Jmag = np.sqrt(np.abs(Jx)**2 + np.abs(Jy_mid)**2)
        vmax = np.percentile(Jmag, 99.5)
        vmin = max(vmax * 1e-3, 1e-4)

        X, Y = np.meshgrid(x_mid, sy, indexing='ij')
        pc = ax.pcolormesh(X, Y, np.maximum(Jmag, vmin), norm=LogNorm(vmin=vmin, vmax=vmax),
                           cmap='inferno', shading='nearest')
        cbar = fig2.colorbar(pc, ax=ax, pad=0.02)
        cbar.set_label('|J_s| (A/m)', fontsize=8.5)

        # Dominant phase real-part arrows
        ref_phase = np.angle(Jx[len(x_mid)//4, np.argmin(np.abs(sy + 10.0))])
        ux = np.real(Jx * np.exp(-1j * ref_phase))
        uy = np.real(Jy_mid * np.exp(-1j * ref_phase))
        unorm = np.hypot(ux, uy) + 1e-12
        # Subsample cleanly for readable arrows
        ix = np.linspace(0, len(x_mid) - 1, 20, dtype=int)
        iy = np.arange(1, len(sy), 3)
        XX, YY = np.meshgrid(x_mid[ix], sy[iy], indexing='ij')
        J_sub = np.maximum(Jmag[np.ix_(ix, iy)], vmin)
        scale_mag = np.clip(np.log10(J_sub / vmin) / np.log10(vmax / vmin), 0.15, 1.0)
        U = (ux[np.ix_(ix, iy)] / unorm[np.ix_(ix, iy)]) * scale_mag
        V = (uy[np.ix_(ix, iy)] / unorm[np.ix_(ix, iy)]) * scale_mag
        ax.quiver(XX, YY, U, V, color='cyan', alpha=0.88, scale=22, width=0.0045)

        # Draw seam open slots (white) and wire projections (lime dashed)
        for xL, xR, bridges in seam_draw:
            ax.axvspan(xL, xR, color='white', alpha=0.85, zorder=4)
            for lo, hi in bridges:
                ax.fill_between([xL, xR], lo, hi, color='#00e676', alpha=0.95, zorder=5)
        ax.plot([20, 220], [-10, -10], color='#00ff00', ls='--', lw=1.2, zorder=6, label='Aggressor pair')
        ax.plot([20, 220], [10, 10], color='white', ls=':', lw=1.2, zorder=6, label='Victim pair')
        ax.set_title(title, fontweight='bold', fontsize=9.8)
        ax.set_xlabel('x (mm)')
        ax.set_ylabel('y (mm)')
        ax.set_xlim(0, 240)
        ax.set_ylim(-60, 60)

    # Bottom row: Broadband 0.1 - 500 MHz DM crosstalk on AC_shift70_edge2 & ACA_double_edge2
    dm_specs = [
        (axes2[1, 0], 'AC_shift70_edge2', '(c) Shifted Seam (x = 70 mm) Broadband DM Validation'),
        (axes2[1, 1], 'ACA_double_edge2', '(d) Double Seam (Al–CFRP–Al) Broadband DM Validation'),
    ]
    for ax, c, title in dm_specs:
        f_dg = np.array(sorted(k[3] for k in dg_by_key if k[0] == 'TC_DG_MTL' and k[1] == c and k[2] == 'DM'))
        f_MHz = f_dg / 1e6
        tc_n = [dB(z(dg_by_key[('TC_DG_MTL', c, 'DM', f)], 'NEXT_d')) for f in f_dg]
        tc_f = [dB(z(dg_by_key[('TC_DG_MTL', c, 'DM', f)], 'FEXT_d')) for f in f_dg]
        lg_n = [dB(z(dg_by_key[('Legacy_DG', c, 'DM', f)], 'NEXT_d')) for f in f_dg]

        f_fk = np.array(sorted(k[2] for k in feko_by_case if k[0] == c and k[1] == 'DM'))
        fk_n = [dB(z(feko_by_case[(c, 'DM', f)], 'NEXT_d')) for f in f_fk]
        fk_f = [dB(z(feko_by_case[(c, 'DM', f)], 'FEXT_d')) for f in f_fk]

        ax.semilogx(f_MHz, tc_n, color='#1f77b4', lw=2.0, label='TC-DG-MTL NEXT')
        ax.semilogx(f_MHz, tc_f, color='#d62728', lw=1.8, ls='--', label='TC-DG-MTL FEXT')
        ax.semilogx(f_MHz, lg_n, color='#7f7f7f', lw=1.4, ls=':', label='Legacy DG NEXT')
        ax.scatter(f_fk / 1e6, fk_n, color='#1f77b4', edgecolor='black', s=42, zorder=5, marker='o', label='FEKO M1 NEXT')
        ax.scatter(f_fk / 1e6, fk_f, color='#d62728', edgecolor='black', s=44, zorder=5, marker='^', label='FEKO M1 FEXT')
        ax.axvspan(300, 500, color='#fff2cc', alpha=0.55, zorder=0)

        sub500 = [r for r in summary_rows if r['case'] == c and r['mode'] == 'DM']
        en = np.mean([abs(r['tc_NEXT_dB']) for r in sub500])
        ef = np.mean([abs(r['tc_FEXT_dB']) for r in sub500])
        ax.text(
            0.03, 0.94,
            f'Mean |NEXT| err (1–500 MHz): {en:.2f} dB\nMean |FEXT| err (1–500 MHz): {ef:.2f} dB',
            transform=ax.transAxes, va='top', fontsize=8.0,
            bbox=dict(boxstyle='round,pad=0.3', fc='white', ec='#cccccc', alpha=0.92),
        )
        ax.set_title(title, fontweight='bold', fontsize=9.8)
        ax.set_xlabel('Frequency (MHz)')
        ax.set_ylabel('DM Crosstalk (dB)')
        ax.grid(True, which='both', ls='--', alpha=0.35)
        ax.set_xlim(0.1, 550)
        ax.set_ylim(-120, -25)
    axes2[1, 0].legend(loc='lower right', framealpha=0.92, ncol=2)

    fig2.suptitle('Experiment E6: Multi-Seam 2D Return-Current Routing & Broadband DM Validation',
                  fontsize=12, fontweight='bold', y=0.98)
    fig2.tight_layout(rect=[0, 0, 1, 0.955])
    fig2.savefig(P / 'e6_multiseam_currents_and_dm.png', dpi=300)
    plt.close(fig2)
    print('\nSAVED e6_broadband_multiseam.png & e6_multiseam_currents_and_dm.png')


if __name__ == '__main__':
    main()
