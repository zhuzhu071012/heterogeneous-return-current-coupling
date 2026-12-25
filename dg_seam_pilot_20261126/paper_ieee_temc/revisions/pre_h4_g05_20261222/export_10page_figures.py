"""Export FINAL submission-grade vector PDF figures for the 10-page IEEE T-EMC manuscript:
  - figures/fig10p_master_validation.pdf : 2x3 validation with FULL 4-stage ablation + CM NEXT
    PHASE panels (S1 phase & M3 phase 0.1-500 MHz) + S2 CM + M1 DM;
  - figures/fig10p_currents_2x2.pdf      : 2x2 UN-NORMALIZED absolute 2D surface return-current
    density |J_s| (A/m) at 100 MHz under identical 50-Ohm all-port terminations & SK3 SIBC
    (from the EXACT SAME saved .npz data as the quantitative bridge/bank tables!);
  - figures/fig5_anisotropy_zc.pdf       : 1x2 20:1 UD CFRP anisotropy (isotropic ref. cases,
    5.47-MHz model crossover) & ISOLATED Lc=0 vs 2 nH toggle on same Al bridge + lumped 0.50 Ohm;
  - figures/fig10p_causal_m2m4.pdf       : 1x3 Pure bridge-position causal control (Aligned M2 vs.
    Shifted M4, fixed 2+2 5-mm Al bridges): CM NEXT mag, CM NEXT phase, and 100-MHz absolute bridge currents!
"""
import csv, json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

import export_ieee_figures_1p5mm_dense as base

DATA = base.DATA
OUT = base.OUT


def deg_arr(zs):
    return np.degrees(np.angle(zs))


def feko_ld50_cell_grid(fk_npz, tag, topo):
    """Exact triangle-to-quad binning onto run_feko_1p5mm_all M1 mesh edges (mm, A/m)."""
    tx = fk_npz[tag + '_x'] * 1e3
    ty = fk_npz[tag + '_y'] * 1e3
    tjx = fk_npz[tag + '_Jx']
    tjy = fk_npz[tag + '_Jy']

    yy = np.round(np.linspace(-60.0, 60.0, 49), 9)
    if topo == 'center120':
        x_left = np.round(np.r_[np.linspace(0.0, 20.0, 5), np.linspace(20.0, 115.0, 20)[1:], 119.0], 9)
        x_right = np.round(np.r_[121.0, np.linspace(125.0, 220.0, 20), np.linspace(220.0, 240.0, 5)[1:]], 9)
        xx = np.r_[x_left, 120.0, x_right]
    elif topo == 'double_stagger':
        xx = np.round(np.r_[
            np.linspace(0.0, 20.0, 5),
            np.linspace(20.0, 75.0, 12)[1:],
            [79.0, 80.0, 81.0],
            np.linspace(85.0, 155.0, 15),
            [159.0, 160.0, 161.0],
            np.linspace(165.0, 220.0, 12),
            np.linspace(220.0, 240.0, 5)[1:],
        ], 9)
    else:
        raise ValueError(topo)

    nx, ny = len(xx) - 1, len(yy) - 1
    Jx_sum = np.zeros((nx, ny), dtype=complex)
    Jy_sum = np.zeros((nx, ny), dtype=complex)
    cnt = np.zeros((nx, ny), dtype=int)
    ix = np.searchsorted(xx, tx, side='right') - 1
    iy = np.searchsorted(yy, ty, side='right') - 1
    ok = (ix >= 0) & (ix < nx) & (iy >= 0) & (iy < ny)
    for k in np.flatnonzero(ok):
        Jx_sum[ix[k], iy[k]] += tjx[k]
        Jy_sum[ix[k], iy[k]] += tjy[k]
        cnt[ix[k], iy[k]] += 1
    Jx = np.where(cnt > 0, Jx_sum / np.maximum(cnt, 1), np.nan + 0j)
    Jy = np.where(cnt > 0, Jy_sum / np.maximum(cnt, 1), np.nan + 0j)
    return xx, yy, 0.5 * (xx[:-1] + xx[1:]), 0.5 * (yy[:-1] + yy[1:]), Jx, Jy


def make_master_validation():
    """2x3 Master Validation: Magnitude + Phase (including 4-stage ablation & 500-MHz boundary)."""
    feko_raw = base.load_csv('feko_1p5mm_responses_dense.csv')
    feko = {(r['case'], r['mode'], float(r['f_Hz'])): r for r in feko_raw if r['level'] == 'M1'}
    dg_fig2 = {(r['method'], r['case'], r['mode'], float(r['f_Hz'])): r for r in base.load_csv('dg_1p5mm_fig2_responses.csv')}
    dg_diag = {(r['case'], r['mode'], float(r['f_Hz'])): r for r in base.load_csv('dg_1p5mm_diag_ly_responses.csv')}
    dg_e6   = {(r['method'], r['case'], r['mode'], float(r['f_Hz'])): r for r in base.load_csv('dg_1p5mm_e6_responses.csv')}

    fig, axes = plt.subplots(2, 3, figsize=(7.16, 4.10))

    # --- (a) Case S1 4-stage CM NEXT Magnitude ---
    ax = axes[0, 0]
    c, mode, key = 'AC_edge2', 'CM', 'NEXT_c'
    f_dg = np.array(sorted(k[3] for k in dg_fig2 if k[0] == 'TC_DG_MTL' and k[1] == c and k[2] == mode and k[3] >= 0.3e6 - 1))
    f_dl = np.array(sorted(k[2] for k in dg_diag if k[0] == c and k[1] == mode and k[2] >= 0.3e6 - 1))
    f_fk = np.array(sorted(k[2] for k in feko if k[0] == c and k[1] == mode and 0.3e6 - 1 <= k[2] <= 300.1e6))

    ax.semilogx(f_dg / 1e6, [base.dB(base.z(dg_fig2[('Legacy_DG', c, mode, f)], key)) for f in f_dg],
                color='#d62728', ls='--', lw=1.25, label='DG (Seg-DG)')
    ax.semilogx(f_dg / 1e6, [base.dB(base.z(dg_fig2[('TC_DG_noLy', c, mode, f)], key)) for f in f_dg],
                color='#984ea3', ls='-.', lw=1.20, label='TC-DG (no $\\mathbf{L}_y$)')
    ax.semilogx(f_dl / 1e6, [base.dB(base.z(dg_diag[(c, mode, f)], key)) for f in f_dl],
                color='#377eb8', ls=':', lw=1.45, label='TC-DG (diag $\\mathbf{L}_y$)')
    ax.semilogx(f_dg / 1e6, [base.dB(base.z(dg_fig2[('TC_DG_MTL', c, mode, f)], key)) for f in f_dg],
                color='#1b9e77', ls='-', lw=1.65, label='TC-DG-MTL (full $\\mathbf{L}_y$)')
    ax.semilogx(f_fk / 1e6, [base.dB(base.z(feko[(c, mode, f)], key)) for f in f_fk],
                'ko', ms=3.1, mfc='white', mew=0.95, ls='none', zorder=6, label='FEKO MoM')
    ax.set_title('(a) Case S1: 4-Stage CM Mag.', fontweight='bold', fontsize=7.8)
    ax.set_xlim(0.28, 330); ax.set_ylabel('|CM NEXT| (dB)', fontsize=7.6)
    ax.grid(True, which='both', ls='--', alpha=0.25)

    # --- (d) Case S1 4-stage CM NEXT Phase ---
    ax = axes[1, 0]
    ax.semilogx(f_dg / 1e6, [np.degrees(np.angle(base.z(dg_fig2[('Legacy_DG', c, mode, f)], key))) for f in f_dg],
                color='#d62728', ls='--', lw=1.25)
    ax.semilogx(f_dg / 1e6, [np.degrees(np.angle(base.z(dg_fig2[('TC_DG_noLy', c, mode, f)], key))) for f in f_dg],
                color='#984ea3', ls='-.', lw=1.20)
    ax.semilogx(f_dl / 1e6, [np.degrees(np.angle(base.z(dg_diag[(c, mode, f)], key))) for f in f_dl],
                color='#377eb8', ls=':', lw=1.45)
    ax.semilogx(f_dg / 1e6, [np.degrees(np.angle(base.z(dg_fig2[('TC_DG_MTL', c, mode, f)], key))) for f in f_dg],
                color='#1b9e77', ls='-', lw=1.65)
    ax.semilogx(f_fk / 1e6, [np.degrees(np.angle(base.z(feko[(c, mode, f)], key))) for f in f_fk],
                'ko', ms=3.1, mfc='white', mew=0.95, ls='none', zorder=6)
    ax.set_title('(d) Case S1: 4-Stage CM Phase', fontweight='bold', fontsize=7.8)
    ax.set_xlim(0.28, 330); ax.set_ylim(-140, 120)
    ax.set_xlabel('Frequency (MHz)', fontsize=7.6); ax.set_ylabel('$\\angle$CM NEXT (deg)', fontsize=7.6)
    ax.grid(True, which='both', ls='--', alpha=0.25)

    # --- (b) Case S2 CM NEXT Magnitude ---
    ax = axes[0, 1]
    c = 'AC_center1'
    f_dg2 = np.array(sorted(k[3] for k in dg_fig2 if k[0] == 'TC_DG_MTL' and k[1] == c and k[2] == 'CM' and k[3] >= 0.3e6 - 1))
    f_fk2 = np.array(sorted(k[2] for k in feko if k[0] == c and k[1] == 'CM' and 0.3e6 - 1 <= k[2] <= 300.1e6))
    ax.semilogx(f_dg2 / 1e6, [base.dB(base.z(dg_fig2[('Legacy_DG', c, 'CM', f)], 'NEXT_c')) for f in f_dg2], color='#d62728', ls='--', lw=1.25)
    ax.semilogx(f_dg2 / 1e6, [base.dB(base.z(dg_fig2[('TC_DG_MTL', c, 'CM', f)], 'NEXT_c')) for f in f_dg2], color='#1b9e77', ls='-', lw=1.65)
    ax.semilogx(f_fk2 / 1e6, [base.dB(base.z(feko[(c, 'CM', f)], 'NEXT_c')) for f in f_fk2], 'ko', ms=3.1, mfc='white', mew=0.95, ls='none', zorder=6)
    ax.set_title('(b) Case S2 (Center): CM Mag.', fontweight='bold', fontsize=7.8)
    ax.set_xlim(0.28, 330); ax.set_ylabel('|CM NEXT| (dB)', fontsize=7.6)
    ax.grid(True, which='both', ls='--', alpha=0.25)

    # --- (c) Case M3 CM NEXT Magnitude (0.3-500 MHz, matching FEKO band, no upper clipping!) ---
    ax = axes[0, 2]
    c = 'ACA_double_stagger'
    f_dg3 = np.array(sorted(k[3] for k in dg_e6 if k[0] == 'TC_DG_MTL' and k[1] == c and k[2] == 'CM' and k[3] >= 0.3e6 - 1))
    f_fk3 = np.array(sorted(k[2] for k in feko if k[0] == c and k[1] == 'CM'))
    ax.axvspan(300, 520, color='#fff3cd', alpha=0.55, zorder=0)
    ax.semilogx(f_dg3 / 1e6, [base.dB(base.z(dg_e6[('Legacy_DG', c, 'CM', f)], 'NEXT_c')) for f in f_dg3], color='#d62728', ls='--', lw=1.25)
    ax.semilogx(f_dg3 / 1e6, [base.dB(base.z(dg_e6[('TC_DG_MTL', c, 'CM', f)], 'NEXT_c')) for f in f_dg3], color='#1b9e77', ls='-', lw=1.65)
    ax.semilogx(f_fk3 / 1e6, [base.dB(base.z(feko[(c, 'CM', f)], 'NEXT_c')) for f in f_fk3], 'ko', ms=3.1, mfc='white', mew=0.95, ls='none', zorder=6)
    ax.text(365, -74, '$f>300$ MHz\n($L\\gtrsim\\lambda/4$)', fontsize=5.3, color='#8a6d00', ha='center', style='italic',
            bbox=dict(fc='#fff3cd', ec='none', alpha=0.85, pad=0.25))
    ax.set_title('(c) Case M3 (Stagger): CM Mag.', fontweight='bold', fontsize=7.8)
    ax.set_xlim(0.28, 520); ax.set_ylim(-82, 4); ax.set_ylabel('|CM NEXT| (dB)', fontsize=7.6)
    ax.grid(True, which='both', ls='--', alpha=0.25)

    # --- (f) Case M3 CM NEXT Phase (0.3-500 MHz) ---
    ax = axes[1, 2]
    ax.axvspan(300, 520, color='#fff3cd', alpha=0.55, zorder=0)
    ax.semilogx(f_dg3 / 1e6, [np.degrees(np.angle(base.z(dg_e6[('Legacy_DG', c, 'CM', f)], 'NEXT_c'))) for f in f_dg3], color='#d62728', ls='--', lw=1.25)
    ax.semilogx(f_dg3 / 1e6, [np.degrees(np.angle(base.z(dg_e6[('TC_DG_MTL', c, 'CM', f)], 'NEXT_c'))) for f in f_dg3], color='#1b9e77', ls='-', lw=1.65)
    ax.semilogx(f_fk3 / 1e6, [np.degrees(np.angle(base.z(feko[(c, 'CM', f)], 'NEXT_c'))) for f in f_fk3], 'ko', ms=3.1, mfc='white', mew=0.95, ls='none', zorder=6)
    ax.set_title('(f) Case M3: CM Phase ($f>300$ MHz)', fontweight='bold', fontsize=7.8)
    ax.set_xlim(0.28, 520); ax.set_ylim(-190, 190)
    ax.set_xlabel('Frequency (MHz)', fontsize=7.6); ax.set_ylabel('$\\angle$CM NEXT (deg)', fontsize=7.6)
    ax.grid(True, which='both', ls='--', alpha=0.25)

    # --- (e) Case M1 DM NEXT Magnitude (0.3-500 MHz) ---
    ax = axes[1, 1]
    c = 'AC_shift70_edge2'
    f_dg4 = np.array(sorted(k[3] for k in dg_e6 if k[0] == 'TC_DG_MTL' and k[1] == c and k[2] == 'DM' and k[3] >= 0.3e6 - 1))
    f_fk4 = np.array(sorted(k[2] for k in feko if k[0] == c and k[1] == 'DM'))
    ax.axvspan(300, 520, color='#fff3cd', alpha=0.55, zorder=0)
    ax.semilogx(f_dg4 / 1e6, [base.dB(base.z(dg_e6[('Legacy_DG', c, 'DM', f)], 'NEXT_d')) for f in f_dg4], color='#d62728', ls='--', lw=1.25)
    ax.semilogx(f_dg4 / 1e6, [base.dB(base.z(dg_e6[('TC_DG_MTL', c, 'DM', f)], 'NEXT_d')) for f in f_dg4], color='#1b9e77', ls='-', lw=1.65)
    ax.semilogx(f_fk4 / 1e6, [base.dB(base.z(feko[(c, 'DM', f)], 'NEXT_d')) for f in f_fk4], 'ko', ms=3.1, mfc='white', mew=0.95, ls='none', zorder=6)
    ax.set_title('(e) Case M1 (Shifted): DM Mag.', fontweight='bold', fontsize=7.8)
    ax.set_xlim(0.28, 520); ax.set_ylim(-122, -25)
    ax.set_xlabel('Frequency (MHz)', fontsize=7.6); ax.set_ylabel('|DM NEXT| (dB)', fontsize=7.6)
    ax.grid(True, which='both', ls='--', alpha=0.25)

    for a in axes.ravel():
        a.tick_params(labelsize=6.8)
    handles, labels = axes[0, 0].get_legend_handles_labels()
    fig.legend(handles, labels, loc='lower center', ncol=5, frameon=True, bbox_to_anchor=(0.5, -0.015),
               fontsize=6.7, columnspacing=1.0, handlelength=2.0)
    fig.tight_layout(rect=[0, 0.06, 1, 1], h_pad=0.65, w_pad=0.65)
    fig.savefig(OUT / 'fig10p_master_validation.pdf', bbox_inches='tight')
    plt.close(fig)


def make_currents_2x2():
    """UN-NORMALIZED absolute surface current density |J_s| (A/m) under identical 50-Ohm terminations
    using the EXACT SAME saved .npz files as audit_unified_fig4_and_fig5.py!
    """
    tc_cur = np.load(DATA / 'dg_1p5mm_current_maps.npz')
    e6_cur = np.load(DATA / 'dg_1p5mm_e6_current_maps.npz')
    fk_cur = np.load(DATA / 'feko_1p5mm_current_maps_ld50.npz')

    fig, axes = plt.subplots(2, 2, figsize=(7.16, 3.65), constrained_layout=True)

    s1_seam = [(119.0, 121.0, [(-42.5, -37.5), (37.5, 42.5)])]
    im = base.plot_current_panel(
        axes[0, 0], *feko_ld50_cell_grid(fk_cur, 'AC_edge2_100M', 'center120'),
        '(a) Full-Wave FEKO MoM ($50\\,\\Omega$): Case S1 @ 100 MHz', s1_seam,
        is_feko=True, vmin=4e-4, vmax=8e-1,
    )
    base.plot_current_panel(
        axes[0, 1], *base.load_tc_current(tc_cur, 'AC_edge2_100M'),
        '(b) Proposed TC-DG-MTL ($50\\,\\Omega$): Case S1 @ 100 MHz', s1_seam,
        is_feko=False, vmin=4e-4, vmax=8e-1,
    )

    m3_seams = [(79.0, 81.0, [(-42.5, -37.5), (37.5, 42.5)]), (159.0, 161.0, [(-2.5, 2.5)])]
    base.plot_current_panel(
        axes[1, 0], *feko_ld50_cell_grid(fk_cur, 'ACA_double_stagger_100M', 'double_stagger'),
        '(c) Full-Wave FEKO MoM ($50\\,\\Omega$): Case M3 @ 100 MHz', m3_seams,
        is_feko=True, vmin=4e-4, vmax=8e-1,
    )
    base.plot_current_panel(
        axes[1, 1], *base.load_tc_current(e6_cur, 'ACA_double_stagger_100M', gap_xs=(80.0, 160.0)),
        '(d) Proposed TC-DG-MTL ($50\\,\\Omega$): Case M3 @ 100 MHz', m3_seams,
        is_feko=False, vmin=4e-4, vmax=8e-1,
    )

    for c in range(2):
        axes[0, c].text(55, 50, 'Al', color='white', fontsize=7.0, weight='bold', ha='center')
        axes[0, c].text(185, 50, 'CFRP', color='white', fontsize=7.0, weight='bold', ha='center')
        axes[1, c].text(40, 50, 'Al', color='white', fontsize=6.8, weight='bold', ha='center')
        axes[1, c].text(120, 50, 'CFRP', color='white', fontsize=6.8, weight='bold', ha='center')
        axes[1, c].text(200, 50, 'Al', color='white', fontsize=6.8, weight='bold', ha='center')
    axes[1, 0].set_xlabel('$x$ (mm)', fontsize=8.0); axes[1, 1].set_xlabel('$x$ (mm)', fontsize=8.0)
    axes[0, 0].set_ylabel('$y$ (mm)', fontsize=8.0); axes[1, 0].set_ylabel('$y$ (mm)', fontsize=8.0)
    axes[0, 0].legend(loc='lower right', fontsize=6.2, facecolor='#111111', labelcolor='white', framealpha=0.80)
    cbar = fig.colorbar(im, ax=axes, shrink=0.92, pad=0.015)
    cbar.set_label('Absolute Surface Current Density $|\\mathbf{J}_s|$ (A/m)', fontsize=8.0)
    fig.savefig(OUT / 'fig10p_currents_2x2.pdf', bbox_inches='tight', dpi=300)
    plt.close(fig)


def make_anisotropy_zc():
    """Fig. 5: Isotropic FEKO reference cases + 5.47-MHz model crossover; ISOLATED Lc=0 vs 2 nH toggle."""
    feko_raw = base.load_csv('feko_1p5mm_responses_dense.csv')
    feko = {(r['case'], r['mode'], float(r['f_Hz'])): r for r in feko_raw if r['level'] == 'M1'}
    aniso = base.load_csv('dg_1p5mm_anisotropy_zc_sweep.csv')
    f_an = sorted({float(r['f_Hz']) for r in aniso})
    fd_MHz = [f / 1e6 for f in f_an]
    an_map = {(r['label'], r['mode'], float(r['f_Hz'])): r for r in aniso}

    ud0 = np.array([base.dB(base.z(an_map[('UD_0deg', 'CM', f)], 'NEXT_c')) for f in f_an])
    ud90 = np.array([base.dB(base.z(an_map[('UD_90deg', 'CM', f)], 'NEXT_c')) for f in f_an])
    diff_ud = ud90 - ud0
    idx_c = int(np.where(diff_ud[:-1] * diff_ud[1:] <= 0)[0][0])
    f_cross_MHz = float(np.exp(np.log(f_an[idx_c]) + (0.0 - diff_ud[idx_c]) / (diff_ud[idx_c + 1] - diff_ud[idx_c]) *
                               (np.log(f_an[idx_c + 1]) - np.log(f_an[idx_c]))) / 1e6)
    y_cross = float(ud0[idx_c] + (0.0 - diff_ud[idx_c]) / (diff_ud[idx_c + 1] - diff_ud[idx_c]) * (ud0[idx_c + 1] - ud0[idx_c]))

    fig, axes = plt.subplots(1, 2, figsize=(7.16, 2.85), constrained_layout=True)
    ax = axes[0]
    for lbl, sty, name in [
        ('Iso_2k',    'b--', 'Iso. 2 kS/m (ref.)'),
        ('UD_90deg',  'c-',  'UD-90$^\\circ$ ($\\sigma_x$=2k, $\\sigma_y$=40k)'),
        ('Iso_16p5k', 'k-',  'Iso. 16.5 kS/m (base)'),
        ('UD_0deg',   'r-',  'UD-0$^\\circ$ ($\\sigma_x$=40k, $\\sigma_y$=2k)'),
        ('Iso_40k',   'g--', 'Iso. 40 kS/m (ref.)'),
    ]:
        ax.semilogx(fd_MHz, [base.dB(base.z(an_map[(lbl, 'CM', f)], 'NEXT_c')) for f in f_an], sty, lw=1.40, label=name)
    for cname, mkr, lbl_m in [
        ('AC_edge2_sig2k',  'bo', 'FEKO MoM (2/16.5/40 kS/m)'),
        ('AC_edge2',        'ko', None),
        ('AC_edge2_sig40k', 'gs', None),
    ]:
        fl = sorted(k[2] for k in feko if k[0] == cname and k[1] == 'CM' and k[2] <= 300.1e6)
        ax.semilogx([f / 1e6 for f in fl], [base.dB(base.z(feko[(cname, 'CM', f)], 'NEXT_c')) for f in fl],
                    mkr, ms=3.5, mfc='none', mew=1.05, ls='none', label=lbl_m)
    ax.annotate(f'Model Crossover\n({f_cross_MHz:.2f} MHz)', xy=(f_cross_MHz, y_cross), xytext=(0.40, -31.5), fontsize=6.8,
                arrowprops=dict(arrowstyle='->', lw=0.8, color='black'),
                bbox=dict(fc='white', ec='#aaaaaa', lw=0.5, pad=1.2))
    ax.set(title='(a) 20:1 Anisotropic CFRP (Model Prediction)', xlabel='Frequency (MHz)', ylabel='|CM NEXT| (dB)')
    ax.grid(True, which='both', ls='--', alpha=0.28)
    ax.legend(fontsize=6.5, loc='lower right')

    ax = axes[1]
    for lbl, sty, name in [
        ('Rc_0mOhm',    'k-',  'Ideal 6061-T6 ($R_c\\approx 0$)'),
        ('Rc_50mOhm',   'b-',  'Sheet $R_c = 50\\,\\mathrm{m}\\Omega$'),
        ('Zc_500m_0nH', 'r-',  'Al + lumped $500\\,\\mathrm{m}\\Omega$ ($L_c=0$)'),
        ('Zc_500m_2nH', 'm--', 'Al + lumped $500\\,\\mathrm{m}\\Omega + j\\omega(2\\,\\mathrm{nH})$'),
    ]:
        ax.semilogx(fd_MHz, [base.dB(base.z(an_map[(lbl, 'CM', f)], 'NEXT_c')) for f in f_an], sty, lw=1.45, label=name)
    for cname, mkr, lbl_m in [
        ('AC_edge2',        'ko', 'FEKO MoM (0, 50, 500 m$\\Omega$)'),
        ('AC_edge2_Rc50m',  'bs', None),
        ('AC_edge2_Rc500m', 'r^', None),
    ]:
        fl = sorted(k[2] for k in feko if k[0] == cname and k[1] == 'CM' and k[2] <= 300.1e6)
        ax.semilogx([f / 1e6 for f in fl], [base.dB(base.z(feko[(cname, 'CM', f)], 'NEXT_c')) for f in fl],
                    mkr, ms=3.5, mfc='none', mew=1.05, ls='none', label=lbl_m)
    ax.set(title='(b) Fastener Contact Impedance (Isolated $L_c$ Toggle)', xlabel='Frequency (MHz)', ylabel='|CM NEXT| (dB)')
    ax.grid(True, which='both', ls='--', alpha=0.28)
    ax.legend(fontsize=6.4, loc='lower right')
    fig.savefig(OUT / 'fig5_anisotropy_zc.pdf', bbox_inches='tight')
    plt.close(fig)


def make_causal_m2m4():
    """Fig. 6: Pure Bridge-Position Causal Double-Seam Control (Aligned M2 vs. Shifted M4)."""
    feko_dense = {(r['case'], r['mode'], float(r['f_Hz'])): r
                  for r in base.load_csv('feko_1p5mm_responses_dense.csv') if r['level'] == 'M1'}
    feko_m4 = {(r['case'], r['mode'], float(r['f_Hz'])): r
               for r in base.load_csv('feko_1p5mm_causal_m4_sp.csv') if r['level'] == 'M1'}
    feko = dict(feko_dense); feko.update(feko_m4)
    dg = {(r['method'], r['case'], r['mode'], float(r['f_Hz'])): r
          for r in base.load_csv('dg_1p5mm_causal_m2m4.csv')}
    audit = json.loads((DATA / 'causal_m2m4_audit.json').read_text(encoding='utf-8'))

    f_dg = np.array(sorted(k[3] for k in dg if k[0] == 'TC_DG_MTL' and k[1] == 'ACA_double_shift2' and k[2] == 'CM'))
    f11 = np.array([0.3e6, 1e6, 3e6, 10e6, 30e6, 60e6, 100e6, 150e6, 200e6, 250e6, 300e6])

    fig, axes = plt.subplots(1, 3, figsize=(7.16, 2.38), constrained_layout=True)

    # (a) CM NEXT Magnitude: M2 (Aligned) vs M4 (Shifted) including BOTH M2 & M4 Seg-DG!
    ax = axes[0]
    ax.semilogx(f_dg / 1e6, [base.dB(base.z(dg[('TC_DG_MTL', 'ACA_double_edge2',  'CM', f)], 'NEXT_c')) for f in f_dg],
                color='#1f77b4', lw=1.65, ls='-', label='M2 TC-DG')
    ax.semilogx(f11 / 1e6,  [base.dB(base.z(feko[('ACA_double_edge2',  'CM', f)], 'NEXT_c')) for f in f11],
                'o', color='#1f77b4', ms=3.4, mfc='white', mew=1.0, ls='none', label='M2 FEKO')
    ax.semilogx(f_dg / 1e6, [base.dB(base.z(dg[('TC_DG_MTL', 'ACA_double_shift2', 'CM', f)], 'NEXT_c')) for f in f_dg],
                color='#d62728', lw=1.65, ls='-', label='M4 TC-DG')
    ax.semilogx(f11 / 1e6,  [base.dB(base.z(feko[('ACA_double_shift2', 'CM', f)], 'NEXT_c')) for f in f11],
                's', color='#d62728', ms=3.3, mfc='white', mew=1.0, ls='none', label='M4 FEKO')
    ax.semilogx(f_dg / 1e6, [base.dB(base.z(dg[('Legacy_DG', 'ACA_double_edge2',  'CM', f)], 'NEXT_c')) for f in f_dg],
                color='#1f77b4', lw=1.0, ls='--', alpha=0.75, label='M2 Seg-DG')
    ax.semilogx(f_dg / 1e6, [base.dB(base.z(dg[('Legacy_DG', 'ACA_double_shift2', 'CM', f)], 'NEXT_c')) for f in f_dg],
                color='#d62728', lw=1.0, ls='--', alpha=0.75, label='M4 Seg-DG')
    ax.set(title='(a) CM NEXT Mag. (2+2 Control)', xlabel='Frequency (MHz)', ylabel='|CM NEXT| (dB)', xlim=(0.28, 330))
    ax.grid(True, which='both', ls='--', alpha=0.25)
    ax.legend(fontsize=5.4, ncol=2, loc='lower right', framealpha=0.92, columnspacing=0.6)

    # (b) Direct Causal Shift Delta_NEXT = M4 - M2 (dB): FEKO vs TC-DG vs Seg-DG (opposite sign!)
    ax = axes[1]
    d_tc = [base.dB(base.z(dg[('TC_DG_MTL', 'ACA_double_shift2', 'CM', f)], 'NEXT_c')) -
            base.dB(base.z(dg[('TC_DG_MTL', 'ACA_double_edge2',  'CM', f)], 'NEXT_c')) for f in f_dg]
    d_sg = [base.dB(base.z(dg[('Legacy_DG', 'ACA_double_shift2', 'CM', f)], 'NEXT_c')) -
            base.dB(base.z(dg[('Legacy_DG', 'ACA_double_edge2',  'CM', f)], 'NEXT_c')) for f in f_dg]
    d_fk = [base.dB(base.z(feko[('ACA_double_shift2', 'CM', f)], 'NEXT_c')) -
            base.dB(base.z(feko[('ACA_double_edge2',  'CM', f)], 'NEXT_c')) for f in f11]
    ax.axhline(0.0, color='black', lw=0.8, ls='-')
    ax.semilogx(f_dg / 1e6, d_sg, color='#d62728', lw=1.2, ls='--', label='Seg-DG (wrong sign!)')
    ax.semilogx(f_dg / 1e6, d_tc, color='#1b9e77', lw=1.7, ls='-', label='TC-DG-MTL')
    ax.semilogx(f11 / 1e6,  d_fk, 'ko', ms=3.4, mfc='white', mew=1.0, ls='none', zorder=6, label='FEKO MoM')
    ax.set(title='(b) Causal Shift $\\Delta$NEXT = M4$-$M2', xlabel='Frequency (MHz)', ylabel='$\\Delta|$CM NEXT$|$ (dB)',
           xlim=(0.28, 330), ylim=(-8, 36))
    ax.grid(True, which='both', ls='--', alpha=0.25)
    ax.legend(fontsize=5.6, loc='upper right', framealpha=0.92)

    # (c) 100-MHz Un-normalized Absolute Bridge Currents (mA) on Seam 2 (and Seam 1)
    ax = axes[2]
    b_m2 = audit['ACA_double_edge2_100M_LD50']['bridges']
    b_m4 = audit['ACA_double_shift2_100M_LD50']['bridges']
    labels = ['M2\nS1-B', 'M2\nS1-T', 'M2\nS2-B', 'M2\nS2-T', 'M4\nS1-B', 'M4\nS1-T', 'M4\nS2-A', 'M4\nS2-V']
    fk_vals = [b['feko_mA'] for b in b_m2] + [b['feko_mA'] for b in b_m4]
    tc_vals = [b['tc_mA']   for b in b_m2] + [b['tc_mA']   for b in b_m4]
    x = np.arange(len(labels))
    w = 0.38
    ax.bar(x - 0.5 * w, fk_vals, width=w, color='#34495e', label='FEKO MoM ($50\\,\\Omega$)')
    ax.bar(x + 0.5 * w, tc_vals, width=w, color='#1b9e77', label='TC-DG-MTL ($50\\,\\Omega$)')
    ax.axvline(3.5, color='#888888', ls=':', lw=0.9)
    ax.set_xticks(x); ax.set_xticklabels(labels, fontsize=5.6)
    ax.set(title='(c) 100-MHz Absolute Bridge $|I_b|$', ylabel='Bridge Current $|I_b|$ (mA)', ylim=(0, 5.95))
    ax.grid(True, axis='y', ls='--', alpha=0.25)
    ax.legend(fontsize=5.5, loc='upper left', framealpha=0.92)

    for a in axes:
        a.tick_params(labelsize=6.6)
    fig.savefig(OUT / 'fig10p_causal_m2m4.pdf', bbox_inches='tight')
    plt.close(fig)


if __name__ == '__main__':
    make_master_validation()
    make_currents_2x2()
    make_anisotropy_zc()
    make_causal_m2m4()
    print('ALL FINAL SUBMISSION-GRADE FIGURES EXPORTED CLEANLY!')
