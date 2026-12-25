"""Export FINAL submission-grade vector PDF figures for the IEEE T-EMC manuscript:
  - figures/fig10p_master_validation.pdf (Fig. 3)
  - figures/fig10p_currents_2x2.pdf      (Fig. 4)
  - figures/fig10p_causal_m2m4.pdf       (Fig. 5)
  - figures/fig5_anisotropy_zc.pdf       (Fig. 6)
"""
import csv, json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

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
    """Fig. 3: 2x3 Master Validation with standardized model names, non-bold titles, and unclipped 500-MHz markers."""
    feko_raw = base.load_csv('feko_1p5mm_responses_dense.csv')
    feko = {(r['case'], r['mode'], float(r['f_Hz'])): r for r in feko_raw if r['level'] == 'M1'}
    dg_fig2 = {(r['method'], r['case'], r['mode'], float(r['f_Hz'])): r for r in base.load_csv('dg_1p5mm_fig2_responses.csv')}
    dg_diag = {(r['case'], r['mode'], float(r['f_Hz'])): r for r in base.load_csv('dg_1p5mm_diag_ly_responses.csv')}
    dg_e6   = {(r['method'], r['case'], r['mode'], float(r['f_Hz'])): r for r in base.load_csv('dg_1p5mm_e6_responses.csv')}

    fig, axes = plt.subplots(2, 3, figsize=(7.16, 4.15))

    # --- (a) Case S1 4-stage CM NEXT Magnitude ---
    ax = axes[0, 0]
    c, mode, key = 'AC_edge2', 'CM', 'NEXT_c'
    f_dg = np.array(sorted(k[3] for k in dg_fig2 if k[0] == 'TC_DG_MTL' and k[1] == c and k[2] == mode and k[3] >= 0.3e6 - 1))
    f_dl = np.array(sorted(k[2] for k in dg_diag if k[0] == c and k[1] == mode and k[2] >= 0.3e6 - 1))
    f_fk = np.array(sorted(k[2] for k in feko if k[0] == c and k[1] == mode and 0.3e6 - 1 <= k[2] <= 300.1e6))

    ax.semilogx(f_dg / 1e6, [base.dB(base.z(dg_fig2[('Legacy_DG', c, mode, f)], key)) for f in f_dg],
                color='#d62728', ls='--', lw=1.25, label='Seg-DG')
    ax.semilogx(f_dg / 1e6, [base.dB(base.z(dg_fig2[('TC_DG_noLy', c, mode, f)], key)) for f in f_dg],
                color='#984ea3', ls='-.', lw=1.25, label='Sheet impedance only')
    ax.semilogx(f_dl / 1e6, [base.dB(base.z(dg_diag[(c, mode, f)], key)) for f in f_dl],
                color='#377eb8', ls=':', lw=1.50, label='Self-inductance only')
    ax.semilogx(f_dg / 1e6, [base.dB(base.z(dg_fig2[('TC_DG_MTL', c, mode, f)], key)) for f in f_dg],
                color='#1b9e77', ls='-', lw=1.65, label='Full TC-DG-MTL')
    ax.semilogx(f_fk / 1e6, [base.dB(base.z(feko[(c, mode, f)], key)) for f in f_fk],
                'ko', ms=3.2, mfc='white', mew=0.95, ls='none', zorder=6, label='FEKO MoM')
    ax.set_title('(a) S1 CM magnitude', fontweight='normal', fontsize=8.2)
    ax.set_xlim(0.27, 340); ax.set_ylabel('|CM NEXT| (dB)', fontsize=8.0)
    ax.grid(True, which='both', ls='--', alpha=0.25)

    # --- (d) Case S1 4-stage CM NEXT Phase ---
    ax = axes[1, 0]
    ax.semilogx(f_dg / 1e6, [np.degrees(np.angle(base.z(dg_fig2[('Legacy_DG', c, mode, f)], key))) for f in f_dg],
                color='#d62728', ls='--', lw=1.25)
    ax.semilogx(f_dg / 1e6, [np.degrees(np.angle(base.z(dg_fig2[('TC_DG_noLy', c, mode, f)], key))) for f in f_dg],
                color='#984ea3', ls='-.', lw=1.25)
    ax.semilogx(f_dl / 1e6, [np.degrees(np.angle(base.z(dg_diag[(c, mode, f)], key))) for f in f_dl],
                color='#377eb8', ls=':', lw=1.50)
    ax.semilogx(f_dg / 1e6, [np.degrees(np.angle(base.z(dg_fig2[('TC_DG_MTL', c, mode, f)], key))) for f in f_dg],
                color='#1b9e77', ls='-', lw=1.65)
    ax.semilogx(f_fk / 1e6, [np.degrees(np.angle(base.z(feko[(c, mode, f)], key))) for f in f_fk],
                'ko', ms=3.2, mfc='white', mew=0.95, ls='none', zorder=6)
    ax.set_title('(d) S1 CM phase', fontweight='normal', fontsize=8.2)
    ax.set_xlim(0.27, 340); ax.set_ylim(-140, 120)
    ax.set_xlabel('Frequency (MHz)', fontsize=8.0); ax.set_ylabel('$\\angle$CM NEXT (deg)', fontsize=8.0)
    ax.grid(True, which='both', ls='--', alpha=0.25)

    # --- (b) Case S2 CM NEXT Magnitude ---
    ax = axes[0, 1]
    c = 'AC_center1'
    f_dg2 = np.array(sorted(k[3] for k in dg_fig2 if k[0] == 'TC_DG_MTL' and k[1] == c and k[2] == 'CM' and k[3] >= 0.3e6 - 1))
    f_fk2 = np.array(sorted(k[2] for k in feko if k[0] == c and k[1] == 'CM' and 0.3e6 - 1 <= k[2] <= 300.1e6))
    ax.semilogx(f_dg2 / 1e6, [base.dB(base.z(dg_fig2[('Legacy_DG', c, 'CM', f)], 'NEXT_c')) for f in f_dg2], color='#d62728', ls='--', lw=1.25)
    ax.semilogx(f_dg2 / 1e6, [base.dB(base.z(dg_fig2[('TC_DG_MTL', c, 'CM', f)], 'NEXT_c')) for f in f_dg2], color='#1b9e77', ls='-', lw=1.65)
    ax.semilogx(f_fk2 / 1e6, [base.dB(base.z(feko[(c, 'CM', f)], 'NEXT_c')) for f in f_fk2], 'ko', ms=3.2, mfc='white', mew=0.95, ls='none', zorder=6)
    ax.set_title('(b) S2 CM magnitude', fontweight='normal', fontsize=8.2)
    ax.set_xlim(0.27, 340); ax.set_ylabel('|CM NEXT| (dB)', fontsize=8.0)
    ax.grid(True, which='both', ls='--', alpha=0.25)

    # --- (c) Case M3 CM NEXT Magnitude (0.3-500 MHz, unclipped right margin) ---
    ax = axes[0, 2]
    c = 'ACA_double_stagger'
    f_dg3 = np.array(sorted(k[3] for k in dg_e6 if k[0] == 'TC_DG_MTL' and k[1] == c and k[2] == 'CM' and k[3] >= 0.3e6 - 1))
    f_fk3 = np.array(sorted(k[2] for k in feko if k[0] == c and k[1] == 'CM'))
    ax.axvspan(300, 575, color='#fff3cd', alpha=0.55, zorder=0)
    ax.semilogx(f_dg3 / 1e6, [base.dB(base.z(dg_e6[('Legacy_DG', c, 'CM', f)], 'NEXT_c')) for f in f_dg3], color='#d62728', ls='--', lw=1.25)
    ax.semilogx(f_dg3 / 1e6, [base.dB(base.z(dg_e6[('TC_DG_MTL', c, 'CM', f)], 'NEXT_c')) for f in f_dg3], color='#1b9e77', ls='-', lw=1.65)
    ax.semilogx(f_fk3 / 1e6, [base.dB(base.z(feko[(c, 'CM', f)], 'NEXT_c')) for f in f_fk3], 'ko', ms=3.2, mfc='white', mew=0.95, ls='none', zorder=6)
    ax.set_title('(c) M3 CM magnitude', fontweight='normal', fontsize=8.2)
    ax.set_xlim(0.27, 575); ax.set_ylim(-82, 4); ax.set_ylabel('|CM NEXT| (dB)', fontsize=8.0)
    ax.grid(True, which='both', ls='--', alpha=0.25)

    # --- (f) Case M3 CM NEXT Phase (0.3-500 MHz) ---
    ax = axes[1, 2]
    ax.axvspan(300, 575, color='#fff3cd', alpha=0.55, zorder=0)
    ax.semilogx(f_dg3 / 1e6, [np.degrees(np.angle(base.z(dg_e6[('Legacy_DG', c, 'CM', f)], 'NEXT_c'))) for f in f_dg3], color='#d62728', ls='--', lw=1.25)
    ax.semilogx(f_dg3 / 1e6, [np.degrees(np.angle(base.z(dg_e6[('TC_DG_MTL', c, 'CM', f)], 'NEXT_c'))) for f in f_dg3], color='#1b9e77', ls='-', lw=1.65)
    ax.semilogx(f_fk3 / 1e6, [np.degrees(np.angle(base.z(feko[(c, 'CM', f)], 'NEXT_c'))) for f in f_fk3], 'ko', ms=3.2, mfc='white', mew=0.95, ls='none', zorder=6)
    ax.set_title('(f) M3 CM phase', fontweight='normal', fontsize=8.2)
    ax.set_xlim(0.27, 575); ax.set_ylim(-190, 190)
    ax.set_xlabel('Frequency (MHz)', fontsize=8.0); ax.set_ylabel('$\\angle$CM NEXT (deg)', fontsize=8.0)
    ax.grid(True, which='both', ls='--', alpha=0.25)

    # --- (e) Case M1 DM NEXT Magnitude (0.3-500 MHz) ---
    ax = axes[1, 1]
    c = 'AC_shift70_edge2'
    f_dg4 = np.array(sorted(k[3] for k in dg_e6 if k[0] == 'TC_DG_MTL' and k[1] == c and k[2] == 'DM' and k[3] >= 0.3e6 - 1))
    f_fk4 = np.array(sorted(k[2] for k in feko if k[0] == c and k[1] == 'DM'))
    ax.axvspan(300, 575, color='#fff3cd', alpha=0.55, zorder=0)
    ax.semilogx(f_dg4 / 1e6, [base.dB(base.z(dg_e6[('Legacy_DG', c, 'DM', f)], 'NEXT_d')) for f in f_dg4], color='#d62728', ls='--', lw=1.25)
    ax.semilogx(f_dg4 / 1e6, [base.dB(base.z(dg_e6[('TC_DG_MTL', c, 'DM', f)], 'NEXT_d')) for f in f_dg4], color='#1b9e77', ls='-', lw=1.65)
    ax.semilogx(f_fk4 / 1e6, [base.dB(base.z(feko[(c, 'DM', f)], 'NEXT_d')) for f in f_fk4], 'ko', ms=3.2, mfc='white', mew=0.95, ls='none', zorder=6)
    ax.set_title('(e) M1 DM magnitude', fontweight='normal', fontsize=8.2)
    ax.set_xlim(0.27, 575); ax.set_ylim(-122, -25)
    ax.set_xlabel('Frequency (MHz)', fontsize=8.0); ax.set_ylabel('|DM NEXT| (dB)', fontsize=8.0)
    ax.grid(True, which='both', ls='--', alpha=0.25)

    for a in axes.ravel():
        a.tick_params(labelsize=7.4)
    handles, labels = axes[0, 0].get_legend_handles_labels()
    fig.legend(handles, labels, loc='lower center', ncol=5, frameon=True, bbox_to_anchor=(0.5, -0.015),
               fontsize=7.6, columnspacing=0.95, handlelength=2.0)
    fig.tight_layout(rect=[0, 0.06, 1, 1], h_pad=0.65, w_pad=0.65)
    fig.savefig(OUT / 'fig10p_master_validation.pdf', bbox_inches='tight')
    plt.close(fig)


def make_currents_2x2():
    """Fig. 4: Surface current density |J_s| (A/m) with top external legend, sparse white arrows with dark edges, and non-bold titles."""
    tc_cur = np.load(DATA / 'dg_1p5mm_current_maps.npz')
    e6_cur = np.load(DATA / 'dg_1p5mm_e6_current_maps.npz')
    fk_cur = np.load(DATA / 'feko_1p5mm_current_maps_ld50.npz')

    fig, axes = plt.subplots(2, 2, figsize=(7.16, 3.82), constrained_layout=True)

    s1_seam = [(119.0, 121.0, [(-42.5, -37.5), (37.5, 42.5)])]
    im = base.plot_current_panel(
        axes[0, 0], *feko_ld50_cell_grid(fk_cur, 'AC_edge2_100M', 'center120'),
        '(a) FEKO MoM ($50\\,\\Omega$): S1 at 100 MHz', s1_seam,
        is_feko=True, vmin=4e-4, vmax=8e-1,
    )
    base.plot_current_panel(
        axes[0, 1], *base.load_tc_current(tc_cur, 'AC_edge2_100M'),
        '(b) Full TC-DG-MTL ($50\\,\\Omega$): S1 at 100 MHz', s1_seam,
        is_feko=False, vmin=4e-4, vmax=8e-1,
    )

    m3_seams = [(79.0, 81.0, [(-42.5, -37.5), (37.5, 42.5)]), (159.0, 161.0, [(-2.5, 2.5)])]
    base.plot_current_panel(
        axes[1, 0], *feko_ld50_cell_grid(fk_cur, 'ACA_double_stagger_100M', 'double_stagger'),
        '(c) FEKO MoM ($50\\,\\Omega$): M3 at 100 MHz', m3_seams,
        is_feko=True, vmin=4e-4, vmax=8e-1,
    )
    base.plot_current_panel(
        axes[1, 1], *base.load_tc_current(e6_cur, 'ACA_double_stagger_100M', gap_xs=(80.0, 160.0)),
        '(d) Full TC-DG-MTL ($50\\,\\Omega$): M3 at 100 MHz', m3_seams,
        is_feko=False, vmin=4e-4, vmax=8e-1,
    )

    for c in range(2):
        axes[0, c].text(55, 50, 'Al', color='white', fontsize=7.8, ha='center')
        axes[0, c].text(185, 50, 'CFRP', color='white', fontsize=7.8, ha='center')
        axes[1, c].text(40, 50, 'Al', color='white', fontsize=7.6, ha='center')
        axes[1, c].text(120, 50, 'CFRP', color='white', fontsize=7.6, ha='center')
        axes[1, c].text(200, 50, 'Al', color='white', fontsize=7.6, ha='center')
    for a in axes.ravel():
        a.tick_params(labelsize=7.8)
    axes[1, 0].set_xlabel('$x$ (mm)', fontsize=8.6); axes[1, 1].set_xlabel('$x$ (mm)', fontsize=8.6)
    axes[0, 0].set_ylabel('$y$ (mm)', fontsize=8.6); axes[1, 0].set_ylabel('$y$ (mm)', fontsize=8.6)

    handles, labels = axes[0, 0].get_legend_handles_labels()
    from matplotlib.patches import FancyArrow
    from matplotlib.legend_handler import HandlerPatch

    def legend_arrow(legend, orig_handle, xdescent, ydescent, width, height, fontsize):
        return FancyArrow(width * .12, height * .50, width * .76, 0,
                          width=height * .16, head_width=height * .70,
                          head_length=height * .70, length_includes_head=True)

    arrow_proxy = FancyArrow(0, 0, 1, 0, facecolor='white', edgecolor='none',
                             label=r'Phase-aligned $\mathbf{J}_s$ direction ($|\mathbf{J}_s|\geq 1.5\%$ of peak)')
    fig.legend(handles + [arrow_proxy], labels + [arrow_proxy.get_label()],
               handler_map={arrow_proxy: HandlerPatch(patch_func=legend_arrow)},
               loc='outside upper center', ncol=3, fontsize=8.0,
               facecolor='#1e293b', labelcolor='white', edgecolor='#475569', framealpha=0.95,
               columnspacing=1.3, handlelength=2.2)

    cbar = fig.colorbar(im, ax=axes, shrink=0.92, pad=0.015)
    cbar.ax.tick_params(labelsize=8.0)
    cbar.set_label('Surface Current Density $|\\mathbf{J}_s|$ (A/m)', fontsize=8.6)
    fig.savefig(OUT / 'fig10p_currents_2x2.pdf', bbox_inches='tight', dpi=300)
    plt.close(fig)


def make_anisotropy_zc():
    """Fig. 6: Unidirectional vs. isotropic CFRP and bridge contact impedance with matched legend markers and 1:1 print font sizing."""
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

    fig, axes = plt.subplots(1, 2, figsize=(6.36, 2.76), constrained_layout=True)

    # Panel (a): Anisotropy
    ax = axes[0]
    series_a = [
        ('Iso_2k',    '#1d4ed8', '--', 'AC_edge2_sig2k',  'o', 'Iso. $2\\,\\mathrm{kS/m}$ (markers: FEKO)'),
        ('UD_90deg',  '#0891b2', '-',  None,              None, 'UD-$90^\\circ$ ($\\sigma_x=2$, $\\sigma_y=40\\,\\mathrm{kS/m}$)'),
        ('Iso_16p5k', '#111827', '-',  'AC_edge2',        'o', 'Iso. $16.5\\,\\mathrm{kS/m}$ (markers: FEKO)'),
        ('UD_0deg',   '#dc2626', '-',  None,              None, 'UD-$0^\\circ$ ($\\sigma_x=40$, $\\sigma_y=2\\,\\mathrm{kS/m}$)'),
        ('Iso_40k',   '#15803d', '--', 'AC_edge2_sig40k', 's', 'Iso. $40\\,\\mathrm{kS/m}$ (markers: FEKO)'),
    ]
    handles_a = []
    for lbl, col, ls, fk_case, mkr, leg_txt in series_a:
        ax.semilogx(fd_MHz, [base.dB(base.z(an_map[(lbl, 'CM', f)], 'NEXT_c')) for f in f_an],
                    color=col, ls=ls, lw=1.45)
        if fk_case is not None:
            fl = sorted(k[2] for k in feko if k[0] == fk_case and k[1] == 'CM' and k[2] <= 300.1e6)
            ax.semilogx([f / 1e6 for f in fl], [base.dB(base.z(feko[(fk_case, 'CM', f)], 'NEXT_c')) for f in fl],
                        marker=mkr, color=col, ms=3.7, mfc='none', mew=1.0, ls='none', zorder=6)
            handles_a.append(Line2D([], [], color=col, ls=ls, lw=1.45, marker=mkr, ms=3.7, mfc='none', mew=1.0, label=leg_txt))
        else:
            handles_a.append(Line2D([], [], color=col, ls=ls, lw=1.45, label=leg_txt))

    ax.annotate(f'Model crossover\n({f_cross_MHz:.2f} MHz)', xy=(f_cross_MHz, y_cross), xytext=(0.24, -32.2), fontsize=7.0,
                arrowprops=dict(arrowstyle='->', lw=0.85, color='black'),
                bbox=dict(fc='white', ec='#aaaaaa', lw=0.5, pad=1.4))
    ax.set_title('(a) Unidirectional (UD) vs. isotropic CFRP', fontsize=8.1, fontweight='normal')
    ax.set_xlabel('Frequency (MHz)', fontsize=8.0); ax.set_ylabel('|CM NEXT| (dB)', fontsize=8.0)
    ax.tick_params(labelsize=7.4)
    ax.grid(True, which='both', ls='--', alpha=0.28)
    ax.legend(handles=handles_a, fontsize=6.7, loc='lower right', framealpha=0.93, handlelength=2.1, labelspacing=0.28)

    # Panel (b): Fastener Contact Impedance
    ax = axes[1]
    series_b = [
        ('Rc_0mOhm',    '#111827', '-',  'AC_edge2',        'o', '6061-T6 Al, $R_c\\approx 0$ (markers: FEKO)'),
        ('Rc_50mOhm',   '#1d4ed8', '-',  'AC_edge2_Rc50m',  's', 'Sheet $R_c=50\\,\\mathrm{m}\\Omega$ (markers: FEKO)'),
        ('Zc_500m_0nH', '#dc2626', '-',  'AC_edge2_Rc500m', '^', 'Lumped $500\\,\\mathrm{m}\\Omega$, $L_c=0$ (FEKO sheet)'),
        ('Zc_500m_2nH', '#a21caf', '--', None,              None, 'Lumped $500\\,\\mathrm{m}\\Omega + j\\omega(2\\,\\mathrm{nH})$ (model)'),
    ]
    handles_b = []
    for lbl, col, ls, fk_case, mkr, leg_txt in series_b:
        ax.semilogx(fd_MHz, [base.dB(base.z(an_map[(lbl, 'CM', f)], 'NEXT_c')) for f in f_an],
                    color=col, ls=ls, lw=1.45)
        if fk_case is not None:
            fl = sorted(k[2] for k in feko if k[0] == fk_case and k[1] == 'CM' and k[2] <= 300.1e6)
            ax.semilogx([f / 1e6 for f in fl], [base.dB(base.z(feko[(fk_case, 'CM', f)], 'NEXT_c')) for f in fl],
                        marker=mkr, color=col, ms=3.8, mfc='none', mew=1.0, ls='none', zorder=6)
            handles_b.append(Line2D([], [], color=col, ls=ls, lw=1.45, marker=mkr, ms=3.8, mfc='none', mew=1.0, label=leg_txt))
        else:
            handles_b.append(Line2D([], [], color=col, ls=ls, lw=1.45, label=leg_txt))

    ax.set_title('(b) Bridge contact impedance ($R_c$ and $L_c$)', fontsize=8.1, fontweight='normal')
    ax.set_xlabel('Frequency (MHz)', fontsize=8.0); ax.set_ylabel('|CM NEXT| (dB)', fontsize=8.0)
    ax.tick_params(labelsize=7.4)
    ax.grid(True, which='both', ls='--', alpha=0.28)
    ax.legend(handles=handles_b, fontsize=6.7, loc='lower right', framealpha=0.93, handlelength=2.1, labelspacing=0.30)
    fig.savefig(OUT / 'fig5_anisotropy_zc.pdf', bbox_inches='tight')
    plt.close(fig)


def make_causal_m2m4():
    """Fig. 5: Fixed-area bridge relocation M2 vs. M4 with legible >=6.5 pt printed legends, decoupled case colors, and seam-grouped bars."""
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

    fig, axes = plt.subplots(1, 3, figsize=(7.16, 2.68), constrained_layout=True)

    # (a) CM NEXT Magnitude: M2 (navy) vs M4 (burnt-orange), decoupled from Seg-DG red / TC-DG teal in (b)
    ax = axes[0]
    c_m2, c_m4 = '#2b5c8f', '#c85a17'
    ax.semilogx(f_dg / 1e6, [base.dB(base.z(dg[('TC_DG_MTL', 'ACA_double_edge2',  'CM', f)], 'NEXT_c')) for f in f_dg],
                color=c_m2, lw=1.60, ls='-', label='M2 Full TC-DG')
    ax.semilogx(f11 / 1e6,  [base.dB(base.z(feko[('ACA_double_edge2',  'CM', f)], 'NEXT_c')) for f in f11],
                'o', color=c_m2, ms=3.4, mfc='white', mew=1.0, ls='none', label='M2 FEKO')
    ax.semilogx(f_dg / 1e6, [base.dB(base.z(dg[('TC_DG_MTL', 'ACA_double_shift2', 'CM', f)], 'NEXT_c')) for f in f_dg],
                color=c_m4, lw=1.60, ls='-', label='M4 Full TC-DG')
    ax.semilogx(f11 / 1e6,  [base.dB(base.z(feko[('ACA_double_shift2', 'CM', f)], 'NEXT_c')) for f in f11],
                's', color=c_m4, ms=3.3, mfc='white', mew=1.0, ls='none', label='M4 FEKO')
    ax.semilogx(f_dg / 1e6, [base.dB(base.z(dg[('Legacy_DG', 'ACA_double_edge2',  'CM', f)], 'NEXT_c')) for f in f_dg],
                color=c_m2, lw=1.05, ls='--', alpha=0.80, label='M2 Seg-DG')
    ax.semilogx(f_dg / 1e6, [base.dB(base.z(dg[('Legacy_DG', 'ACA_double_shift2', 'CM', f)], 'NEXT_c')) for f in f_dg],
                color=c_m4, lw=1.05, ls='--', alpha=0.80, label='M4 Seg-DG')
    ax.set_title('(a) CM NEXT magnitude', fontsize=8.1, fontweight='normal')
    ax.set_xlabel('Frequency (MHz)', fontsize=7.9); ax.set_ylabel('|CM NEXT| (dB)', fontsize=7.9)
    ax.set_xlim(0.27, 340); ax.set_ylim(-63, -7)
    ax.grid(True, which='both', ls='--', alpha=0.25)
    ax.legend(fontsize=6.5, ncol=2, loc='lower right', framealpha=0.93, columnspacing=0.55, handlelength=1.65, labelspacing=0.25)

    # (b) Direct Causal Shift Delta_NEXT = M4 - M2 (dB)
    ax = axes[1]
    d_tc = [base.dB(base.z(dg[('TC_DG_MTL', 'ACA_double_shift2', 'CM', f)], 'NEXT_c')) -
            base.dB(base.z(dg[('TC_DG_MTL', 'ACA_double_edge2',  'CM', f)], 'NEXT_c')) for f in f_dg]
    d_sg = [base.dB(base.z(dg[('Legacy_DG', 'ACA_double_shift2', 'CM', f)], 'NEXT_c')) -
            base.dB(base.z(dg[('Legacy_DG', 'ACA_double_edge2',  'CM', f)], 'NEXT_c')) for f in f_dg]
    d_fk = [base.dB(base.z(feko[('ACA_double_shift2', 'CM', f)], 'NEXT_c')) -
            base.dB(base.z(feko[('ACA_double_edge2',  'CM', f)], 'NEXT_c')) for f in f11]
    ax.axhline(0.0, color='black', lw=0.8, ls='-')
    ax.semilogx(f_dg / 1e6, d_sg, color='#d62728', lw=1.25, ls='--', label='Seg-DG')
    ax.semilogx(f_dg / 1e6, d_tc, color='#1b9e77', lw=1.70, ls='-', label='Full TC-DG-MTL')
    ax.semilogx(f11 / 1e6,  d_fk, 'ko', ms=3.4, mfc='white', mew=1.0, ls='none', zorder=6, label='FEKO MoM')
    ax.set_title('(b) $\\Delta$NEXT (M4 minus M2)', fontsize=8.1, fontweight='normal')
    ax.set_xlabel('Frequency (MHz)', fontsize=7.9); ax.set_ylabel('$\\Delta|$CM NEXT$|$ (dB)', fontsize=7.9)
    ax.set_xlim(0.27, 340); ax.set_ylim(-8, 36)
    ax.grid(True, which='both', ls='--', alpha=0.25)
    ax.legend(fontsize=6.8, loc='upper right', framealpha=0.93, labelspacing=0.28)

    # (c) 100-MHz Absolute Bridge Currents (mA) grouped explicitly by Case and Seam 1 / Seam 2
    ax = axes[2]
    b_m2 = audit['ACA_double_edge2_100M_LD50']['bridges']
    b_m4 = audit['ACA_double_shift2_100M_LD50']['bridges']
    y_ticks_txt = ['$-40$', '$+40$', '$-40$', '$+40$', '$-40$', '$+40$', '$-10$', '$+10$']
    fk_vals = [b['feko_mA'] for b in b_m2] + [b['feko_mA'] for b in b_m4]
    tc_vals = [b['tc_mA']   for b in b_m2] + [b['tc_mA']   for b in b_m4]
    x = np.arange(len(y_ticks_txt))
    w = 0.38
    ax.bar(x - 0.5 * w, fk_vals, width=w, color='#34495e', label='FEKO MoM ($50\\,\\Omega$)')
    ax.bar(x + 0.5 * w, tc_vals, width=w, color='#1b9e77', label='Full TC-DG-MTL ($50\\,\\Omega$)')
    ax.axvline(3.5, color='#555555', ls='--', lw=0.85)
    ax.axvline(1.5, color='#bbbbbb', ls=':', lw=0.75)
    ax.axvline(5.5, color='#bbbbbb', ls=':', lw=0.75)
    ax.set_xticks(x)
    ax.set_xticklabels(y_ticks_txt, fontsize=6.8)
    for xc_grp, grp_lbl in [(0.5, 'M2, S1'), (2.5, 'M2, S2'), (4.5, 'M4, S1'), (6.5, 'M4, S2')]:
        ax.text(xc_grp, -0.13, grp_lbl, transform=ax.get_xaxis_transform(),
                ha='center', va='top', fontsize=6.6, color='#222222')
    ax.set_xlabel('Bridge $y$ (mm) by case and seam', fontsize=7.9, labelpad=18.0)
    ax.set_title('(c) Bridge currents at 100 MHz', fontsize=8.1, fontweight='normal')
    ax.set_ylabel('Bridge Current $|I_b|$ (mA)', fontsize=7.9)
    ax.set_ylim(0, 6.15)
    ax.grid(True, axis='y', ls='--', alpha=0.25)
    ax.legend(fontsize=6.6, loc='upper left', framealpha=0.93, labelspacing=0.25)

    for a in axes:
        a.tick_params(axis='y', labelsize=7.2)
    axes[0].tick_params(axis='x', labelsize=7.2)
    axes[1].tick_params(axis='x', labelsize=7.2)
    fig.savefig(OUT / 'fig10p_causal_m2m4.pdf', bbox_inches='tight')
    plt.close(fig)


if __name__ == '__main__':
    make_master_validation()
    make_currents_2x2()
    make_anisotropy_zc()
    make_causal_m2m4()
    print('ALL FINAL SUBMISSION-GRADE FIGURES EXPORTED CLEANLY!')
