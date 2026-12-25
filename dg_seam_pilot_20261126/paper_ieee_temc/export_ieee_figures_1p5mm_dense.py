"""Export upgraded IEEE T-EMC vector PDF figures with:
1. Clean 3-series validation curves ONLY: DG (Seg-DG), TC-DG-MTL, and FEKO MoM (single baseline mesh);
2. Dense full-wave FEKO frequency sampling (15-30 FEKO points per curve, 265 solves total);
3. Side-by-side full-wave FEKO MoM vs. TC-DG-MTL 2D surface return-current maps at 100 MHz
   on identical A/m logarithmic color scales (zero rescaling!).
"""
import csv
import json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LogNorm

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / 'campaign_1p5mm_al6061'
OUT = Path(__file__).resolve().parent / 'figures'
OUT.mkdir(parents=True, exist_ok=True)

plt.rcParams.update({
    'pdf.fonttype': 42,
    'ps.fonttype': 42,
    'font.family': 'serif',
    'font.serif': ['Times New Roman', 'DejaVu Serif'],
    'mathtext.fontset': 'stix',
    'font.size': 8.5,
    'axes.titlesize': 8.8,
    'axes.labelsize': 8.4,
    'legend.fontsize': 7.2,
    'xtick.labelsize': 7.6,
    'ytick.labelsize': 7.6,
    'axes.linewidth': 0.75,
})


def load_csv(name):
    with (DATA / name).open() as f:
        return list(csv.DictReader(f))


def z(r, k):
    return complex(float(r[k + '_real']), float(r[k + '_imag']))


def dB(v):
    return 20.0 * np.log10(max(abs(v), 1e-30))


def err_db_deg(zm, zf):
    dd = dB(zm) - dB(zf)
    dp = (np.degrees(np.angle(zm / zf)) + 180.0) % 360.0 - 180.0
    return dd, dp


def feko_cell_grid(feko_cur, tag, topo):
    """Map FEKO RWG triangle-pair averaged currents onto the exact rectangular mesh (x_edges, y_edges)."""
    x_tri = feko_cur[tag + '_x'] * 1e3
    y_tri = feko_cur[tag + '_y'] * 1e3
    jx_tri = feko_cur[tag + '_Jx']
    jy_tri = feko_cur[tag + '_Jy']

    xc = 0.5 * (x_tri[0::2] + x_tri[1::2])
    yc = 0.5 * (y_tri[0::2] + y_tri[1::2])
    jxc = 0.5 * (jx_tri[0::2] + jx_tri[1::2])
    jyc = 0.5 * (jy_tri[0::2] + jy_tri[1::2])

    # Exact M1 mesh edges from run_feko_1p5mm_all.build_plate_mesh_unified
    yy = np.round(np.linspace(-60.0, 60.0, 49), 9)
    if topo == 'center120':
        x_left = np.round(np.r_[np.linspace(0.0, 20.0, 5), np.linspace(20.0, 115.0, 20)[1:], 119.0], 9)
        x_right = np.round(np.r_[121.0, np.linspace(125.0, 220.0, 20), np.linspace(220.0, 240.0, 5)[1:]], 9)
        xx = np.r_[x_left, 120.0, x_right]
    elif topo == 'shift70':
        xx = np.round(np.r_[
            np.linspace(0.0, 20.0, 5),
            np.linspace(20.0, 65.0, 10)[1:],
            [69.0, 70.0, 71.0],
            np.linspace(75.0, 220.0, 30),
            np.linspace(220.0, 240.0, 5)[1:],
        ], 9)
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
    Jx_grid = np.full((nx, ny), np.nan + 0j, dtype=complex)
    Jy_grid = np.full((nx, ny), np.nan + 0j, dtype=complex)
    x_mid = 0.5 * (xx[:-1] + xx[1:])
    y_mid = 0.5 * (yy[:-1] + yy[1:])

    for k in range(len(xc)):
        ix = int(np.argmin(np.abs(x_mid - xc[k])))
        iy = int(np.argmin(np.abs(y_mid - yc[k])))
        Jx_grid[ix, iy] = jxc[k]
        Jy_grid[ix, iy] = jyc[k]
    return xx, yy, x_mid, y_mid, Jx_grid, Jy_grid


def plot_current_panel(ax, x_nodes, y_edges, x_mid, sy, Jx, Jy, title, seams_mm, is_feko=False, vmin=3e-4, vmax=4e-1):
    Jmag = np.sqrt(np.abs(Jx)**2 + np.abs(Jy)**2)
    Jplot = np.ma.masked_where(np.isnan(Jmag) | (Jmag < 1e-6), Jmag)
    im = ax.pcolormesh(x_nodes, y_edges, Jplot.T, shading='flat', cmap='inferno',
                       norm=LogNorm(vmin=vmin, vmax=vmax), rasterized=True)

    # Reference phase aligned with aggregate longitudinal current in left Al panel (x ~ 60 mm)
    ref_ix = int(np.argmin(np.abs(x_mid - 55.0)))
    ref_slice = Jx[ref_ix, :]
    ref_phase = np.angle(np.nansum(ref_slice))
    u_vec = np.real(Jx * np.exp(-1j * ref_phase))
    v_vec = np.real(Jy * np.exp(-1j * ref_phase))
    u_vec = np.nan_to_num(u_vec, nan=0.0)
    v_vec = np.nan_to_num(v_vec, nan=0.0)

    # Sample the original piecewise-constant field on a common physical lattice.
    # A 20 mm pitch puts the nearest columns 7.5 mm from either seam centre.
    # Rows clear the wires at +/-10 mm, and leave the upper band for labels.
    xx = np.r_[np.arange(12.5, 120, 20), np.arange(127.5, 240, 20)]
    if len(seams_mm or []) == 2:
        xx = np.r_[12.5, 32.5, 52.5, 72.5, 87.5, 107.5, 132.5, 152.5, 167.5, 187.5, 207.5, 227.5]
    yy = np.array([-48.75, -33.75, -18.75, -1.25, 18.75, 33.75, 48.75])
    X, Y = np.meshgrid(xx, yy, indexing='ij')
    ij = (np.searchsorted(x_nodes, X, side='right') - 1,
          np.searchsorted(y_edges, Y, side='right') - 1)
    U, V = u_vec[ij], v_vec[ij]
    strength = Jmag[ij] / np.nanmax(Jmag)
    projected = np.hypot(U, V)
    keep = (strength >= 0.015) & (projected > 1e-12)
    # Protect all material labels and the open gaps, including bridge symbols.
    for x_label in ([40, 120, 200] if len(seams_mm or []) == 2 else [55, 185]):
        keep &= (Y < 42) | (abs(X - x_label) > 20)
    for left, right, _ in seams_mm or []:
        keep &= (X < left - 6) | (X > right + 6)
    length = 5.8 + 8.0 * strength[keep] ** 0.35  # mm, monotonically increasing
    factor = length / projected[keep]
    ax.quiver(X[keep], Y[keep], U[keep] * factor, V[keep] * factor,
              angles='xy', scale_units='xy', scale=1, pivot='middle',
              color='white', edgecolor='#291927', linewidth=0.28,
              width=0.00465, headwidth=3.1, headlength=3.20,
              headaxislength=2.68, minshaft=1.0, joinstyle='round', zorder=5)

    if seams_mm:
        for xL, xR, bridges in seams_mm:
            ax.axvline(0.5 * (xL + xR), color='white', ls=':', lw=0.55, alpha=0.55)
            y_pts = [-60.0]
            for lo, hi in bridges:
                y_pts.extend([lo, hi])
            y_pts.append(60.0)
            for k in range(0, len(y_pts), 2):
                if y_pts[k + 1] > y_pts[k]:
                    ax.fill_between([xL, xR], y_pts[k], y_pts[k + 1], color='#222222', edgecolor='white', lw=0.35, zorder=4)
            for lo, hi in bridges:
                ax.fill_between([xL, xR], lo, hi, color='#00ff88', alpha=0.58, edgecolor='#00ff88', lw=0.85, zorder=5)
    else:
        ax.axvline(120.0, color='white', ls=':', lw=0.6, alpha=0.65)

    # Hairline casing separates the yellow wire from high-current cells.
    ax.plot([20, 220], [-10, -10], color='#51222b', lw=1.72, zorder=5.5)
    ax.plot([20, 220], [-10, -10], color='#fde047', lw=1.12, label='Aggressor pair', zorder=6)
    ax.plot([20, 220], [+10, +10], color='#38bdf8', lw=1.40, ls='--', label='Victim pair', zorder=6)
    ax.scatter([20, 220, 20, 220], [-10, -10, 10, 10], c=['#fde047', '#fde047', '#38bdf8', '#38bdf8'],
               edgecolors='black', s=16, lw=0.5, zorder=7)
    ax.set(xlim=(0, 240), ylim=(-60, 60))
    ax.set_title(title, fontsize=8.8, fontweight='normal')
    return im


def load_tc_current(cur_npz, tag, gap_xs=(120.0,)):
    x_mid = cur_npz[tag + '_x_mid'] * 1e3
    x_nodes = cur_npz[tag + '_x_nodes'] * 1e3
    sy = cur_npz[tag + '_strip_y'] * 1e3
    Jx = cur_npz[tag + '_Jx']
    Jy_n = cur_npz[tag + '_Jy_nodes']
    Jy_s = np.zeros((len(x_nodes), len(sy)), dtype=complex)
    Jy_s[:, 0] = 0.5 * Jy_n[:, 0]
    Jy_s[:, 1:-1] = 0.5 * (Jy_n[:, :-1] + Jy_n[:, 1:])
    Jy_s[:, -1] = 0.5 * Jy_n[:, -1]
    Jy_mid = 0.5 * (Jy_s[:-1, :] + Jy_s[1:, :])
    for gx in gap_xs:
        gap_idx = int(np.argmin(np.abs(x_mid - gx)))
        Jy_mid[gap_idx, :] = 0.0
    dy = sy[1] - sy[0]
    y_edges = np.r_[sy - 0.5 * dy, sy[-1] + 0.5 * dy]
    return x_nodes, y_edges, x_mid, sy, Jx, Jy_mid


def make_fig3_currents():
    """Fig. 4 (fig3_return_current_2d.pdf): 3x2 Full-Wave FEKO MoM vs. TC-DG-MTL & DG @ 100 MHz."""
    tc_cur = np.load(DATA / 'dg_1p5mm_current_maps.npz')
    fk_cur = np.load(DATA / 'feko_1p5mm_current_maps.npz')

    fig, axes = plt.subplots(3, 2, figsize=(7.16, 6.25), constrained_layout=True)

    # Row 1: Case S1 (Edge-Bonded Seam) — FEKO vs. TC-DG-MTL
    s1_seam = [(119.0, 121.0, [(-42.5, -37.5), (37.5, 42.5)])]
    im = plot_current_panel(axes[0, 0], *feko_cell_grid(fk_cur, 'AC_edge2_100M', 'center120'),
                            '(a) Full-Wave FEKO MoM: Case S1 (Edge Seam)', s1_seam, is_feko=True)
    plot_current_panel(axes[0, 1], *load_tc_current(tc_cur, 'AC_edge2_100M'),
                       '(b) Proposed TC-DG-MTL: Case S1 (Edge Seam)', s1_seam, is_feko=False)

    # Row 2: Case S3 (Asymmetric 3-Fastener Seam) — FEKO vs. TC-DG-MTL
    s3_seam = [(119.0, 121.0, [(-47.5, -42.5), (7.5, 12.5), (42.5, 47.5)])]
    plot_current_panel(axes[1, 0], *feko_cell_grid(fk_cur, 'AC_asym3_100M', 'center120'),
                       '(c) Full-Wave FEKO MoM: Case S3 (Asym. Seam)', s3_seam, is_feko=True)
    plot_current_panel(axes[1, 1], *load_tc_current(tc_cur, 'AC_asym3_100M'),
                       '(d) Proposed TC-DG-MTL: Case S3 (Asym. Seam)', s3_seam, is_feko=False)

    # Row 3: Unbroken FEKO Reference vs. Conventional DG (Seg-DG) Failure on Case S1
    plot_current_panel(axes[2, 0], *feko_cell_grid(fk_cur, 'AC_continuous_100M', 'center120'),
                       '(e) Full-Wave FEKO MoM: Unbroken Reference', None, is_feko=True)
    plot_current_panel(axes[2, 1], *load_tc_current(tc_cur, 'AC_edge2_leg_100M'),
                       '(f) Conventional DG (Seg-DG): Case S1 ($J_y = 0$)', s1_seam, is_feko=False)

    for r in range(3):
        for c in range(2):
            axes[r, c].text(55, 50, 'Al', color='white', fontsize=7.2, weight='bold', ha='center')
            axes[r, c].text(185, 50, 'CFRP', color='white', fontsize=7.2, weight='bold', ha='center')
    for ax in axes[2, :]:
        ax.set_xlabel('$x$ (mm)')
    for ax in axes[:, 0]:
        ax.set_ylabel('$y$ (mm)')
    axes[0, 0].legend(loc='lower right', fontsize=6.4, facecolor='#111111', labelcolor='white', framealpha=0.80)
    cbar = fig.colorbar(im, ax=axes, shrink=0.92, pad=0.015)
    cbar.set_label('Plate Return Current $|\\mathbf{J}_s|$ (A/m)')
    fig.savefig(OUT / 'fig3_return_current_2d.pdf', bbox_inches='tight', dpi=300)
    plt.close(fig)


def main():
    make_fig3_currents()

    feko_csv = 'feko_1p5mm_responses_dense.csv' if (DATA / 'feko_1p5mm_responses_dense.csv').exists() else 'feko_1p5mm_responses.csv'
    print('Using FEKO dataset:', feko_csv)
    feko_raw = load_csv(feko_csv)
    feko = {}
    for r in feko_raw:
        if r['level'] == 'M1':
            feko[(r['case'], r['mode'], float(r['f_Hz']))] = r

    dg_fig2 = {(r['method'], r['case'], r['mode'], float(r['f_Hz'])): r for r in load_csv('dg_1p5mm_fig2_responses.csv')}
    dg_hold = {(r['method'], r['case'], r['mode'], float(r['f_Hz'])): r for r in load_csv('dg_1p5mm_holdout_responses.csv')}
    dg_e6   = {(r['method'], r['case'], r['mode'], float(r['f_Hz'])): r for r in load_csv('dg_1p5mm_e6_responses.csv')}
    aniso   = load_csv('dg_1p5mm_anisotropy_zc_sweep.csv')

    # ==========================================================================
    # FIG 3 (fig2_seam_ablation.pdf): Clean 3-Series Comparison (DG, TC-DG, FEKO)
    # ==========================================================================
    fig, axes = plt.subplots(2, 2, figsize=(7.16, 4.75), sharex=True)
    panels = [
        (axes[0, 0], 'AC_edge2',   'CM', 'NEXT_c', '(a) Case S1 (Edge-Bonded): CM NEXT'),
        (axes[0, 1], 'AC_center1', 'CM', 'NEXT_c', '(b) Case S2 (Center-Bonded): CM NEXT'),
        (axes[1, 0], 'AC_edge2',   'DM', 'NEXT_d', '(c) Case S1 (Edge-Bonded): DM NEXT'),
        (axes[1, 1], 'AC_center1', 'DM', 'NEXT_d', '(d) Case S2 (Center-Bonded): DM NEXT'),
    ]
    for ax, c, mode, key, title in panels:
        f_dg = np.array(sorted(k[3] for k in dg_fig2 if k[0] == 'TC_DG_MTL' and k[1] == c and k[2] == mode and k[3] >= 0.3e6 - 1))
        f_fk = np.array(sorted(k[2] for k in feko if k[0] == c and k[1] == mode and 0.3e6 - 1 <= k[2] <= 300.1e6))

        ax.semilogx(f_dg / 1e6, [dB(z(dg_fig2[('Legacy_DG', c, mode, f)], key)) for f in f_dg],
                    color='#d62728', ls='--', lw=1.45, label='DG (Seg-DG)')
        ax.semilogx(f_dg / 1e6, [dB(z(dg_fig2[('TC_DG_MTL', c, mode, f)], key)) for f in f_dg],
                    color='#1b9e77', ls='-', lw=1.85, label='TC-DG-MTL (proposed)')
        ax.semilogx(f_fk / 1e6, [dB(z(feko[(c, mode, f)], key)) for f in f_fk],
                    'ko', ms=3.8, mfc='white', mew=1.15, ls='none', zorder=6, label='FEKO MoM')
        ax.set_title(title, fontweight='bold')
        ax.grid(True, which='both', ls='--', alpha=0.28)
        ax.set_ylabel('|NEXT| (dB)')
        ax.set_xlim(0.28, 330)

    axes[1, 0].set_xlabel('Frequency (MHz)')
    axes[1, 1].set_xlabel('Frequency (MHz)')
    handles, labels = axes[0, 0].get_legend_handles_labels()
    fig.legend(handles, labels, loc='lower center', ncol=3, frameon=True, bbox_to_anchor=(0.5, -0.01))
    fig.tight_layout(rect=[0, 0.06, 1, 1])
    fig.savefig(OUT / 'fig2_seam_ablation.pdf', bbox_inches='tight')
    plt.close(fig)

    # ==========================================================================
    # FIG 5 (fig4_holdout_validation.pdf): 7 Unseen Extrapolation Cases (Dense FEKO)
    # ==========================================================================
    hold_cases = ['AC_edge2_Rc50m', 'AC_edge2_Rc500m', 'AC_asym3', 'AC_edge2_h8mm', 'AC_edge2_R200', 'AC_edge2_sig2k', 'AC_edge2_sig40k']
    # Compute bar chart errors against original matched grid in dg_hold (exact frequency match)
    hold_err_leg, hold_err_tc = [], []
    for c in hold_cases:
        fl = sorted(k[2] for k in feko if k[0] == c and k[1] == 'CM' and ('TC_DG_MTL', c, 'CM', k[2]) in dg_hold)
        le, te = [], []
        for f in fl:
            rf = feko[(c, 'CM', f)]
            rt = dg_hold[('TC_DG_MTL', c, 'CM', f)]
            rl = dg_hold[('Legacy_DG', c, 'CM', f)]
            tn, _ = err_db_deg(z(rt, 'NEXT_c'), z(rf, 'NEXT_c'))
            ln, _ = err_db_deg(z(rl, 'NEXT_c'), z(rf, 'NEXT_c'))
            te.append(abs(tn)); le.append(abs(ln))
        hold_err_leg.append(float(np.mean(le)))
        hold_err_tc.append(float(np.mean(te)))

    fig, axes = plt.subplots(2, 3, figsize=(7.16, 4.45), constrained_layout=True)
    h_panels = [
        (axes[0, 0], 'AC_edge2_Rc50m',  '(a) $R_c = 50\\,\\mathrm{m}\\Omega$'),
        (axes[0, 1], 'AC_edge2_Rc500m', '(b) $R_c = 500\\,\\mathrm{m}\\Omega$'),
        (axes[0, 2], 'AC_asym3',        '(c) Case S3: Asym. 3-Fastener'),
        (axes[1, 0], 'AC_edge2_h8mm',   '(d) Wire Height $h=8$ mm'),
        (axes[1, 1], 'AC_edge2_R200',   '(e) Load $R_L = 200\\,\\Omega$'),
    ]
    for ax, c, title in h_panels:
        f_fk = np.array(sorted(k[2] for k in feko if k[0] == c and k[1] == 'CM' and k[2] <= 300.1e6))
        fmin = f_fk[0]
        f_dg = np.array(sorted(k[3] for k in dg_hold if k[0] == 'TC_DG_MTL' and k[1] == c and k[2] == 'CM' and k[3] >= fmin - 1))
        ax.semilogx(f_dg / 1e6, [dB(z(dg_hold[('Legacy_DG', c, 'CM', f)], 'NEXT_c')) for f in f_dg], color='#d62728', ls='--', lw=1.35, label='DG (Seg-DG)')
        ax.semilogx(f_dg / 1e6, [dB(z(dg_hold[('TC_DG_MTL', c, 'CM', f)], 'NEXT_c')) for f in f_dg], color='#1b9e77', lw=1.75, label='TC-DG-MTL')
        ax.semilogx(f_fk / 1e6, [dB(z(feko[(c, 'CM', f)], 'NEXT_c')) for f in f_fk], 'ko', ms=3.7, mfc='white', mew=1.1, ls='none', zorder=6, label='FEKO MoM')
        ax.set_title(title, fontweight='bold')
        ax.grid(True, which='both', ls='--', alpha=0.28)
    axes[0, 0].legend(loc='lower right', fontsize=6.4)
    axes[0, 0].set_ylabel('|CM NEXT| (dB)')
    axes[1, 0].set_ylabel('|CM NEXT| (dB)')
    axes[1, 0].set_xlabel('Frequency (MHz)')
    axes[1, 1].set_xlabel('Frequency (MHz)')

    ax = axes[1, 2]
    short_lbl = ['50mΩ', '500mΩ', 'Asym3', 'h=8mm', '200Ω', '2kS/m', '40kS/m']
    x = np.arange(len(hold_cases)); w = 0.36
    ax.bar(x - w/2, hold_err_leg, width=w, color='#d62728', label='DG (Seg-DG)')
    ax.bar(x + w/2, hold_err_tc, width=w, color='#1b9e77', label='TC-DG-MTL')
    ax.set_xticks(x); ax.set_xticklabels(short_lbl, rotation=32, ha='right', fontsize=6.6)
    ax.set_title('(f) Mean |Error| Across 7 Cases', fontweight='bold')
    ax.set_ylabel('Mean |Err| (dB)')
    ax.set_ylim(0, 20.5)
    ax.grid(True, axis='y', ls='--', alpha=0.28)
    ax.legend(fontsize=6.4, loc='upper right')
    fig.savefig(OUT / 'fig4_holdout_validation.pdf', bbox_inches='tight')
    plt.close(fig)

    # ==========================================================================
    # FIG 6 (fig5_anisotropy_zc.pdf): Anisotropy & Contact Impedance (Dense FEKO)
    # ==========================================================================
    f_an = sorted({float(r['f_Hz']) for r in aniso})
    fd_MHz = [f / 1e6 for f in f_an]
    def gan(lbl, mode, f):
        return [r for r in aniso if r['label'] == lbl and r['mode'] == mode and float(r['f_Hz']) == f][0]
    ud0  = np.array([dB(z(gan('UD_0deg', 'CM', f), 'NEXT_c')) for f in f_an])
    ud90 = np.array([dB(z(gan('UD_90deg', 'CM', f), 'NEXT_c')) for f in f_an])
    cross_idx = int(np.where(ud0 - ud90 > 0)[0][0])
    f_cross_MHz = 0.5 * (f_an[cross_idx - 1] + f_an[cross_idx]) / 1e6

    fig, axes = plt.subplots(1, 2, figsize=(7.16, 2.95), constrained_layout=True)
    ax = axes[0]
    for lbl, sty, name in [
        ('Iso_2k',    'b--', 'Iso. 2 kS/m (bound)'),
        ('UD_90deg',  'c-',  'UD-90$^\\circ$ ($\\sigma_x$=2k, $\\sigma_y$=40k)'),
        ('Iso_16p5k', 'k-',  'Iso. 16.5 kS/m (base)'),
        ('UD_0deg',   'r-',  'UD-0$^\\circ$ ($\\sigma_x$=40k, $\\sigma_y$=2k)'),
        ('Iso_40k',   'g--', 'Iso. 40 kS/m (bound)'),
    ]:
        ax.semilogx(fd_MHz, [dB(z(gan(lbl, 'CM', f), 'NEXT_c')) for f in f_an], sty, lw=1.45, label=name)
    for cname, mkr, lbl_m in [
        ('AC_edge2_sig2k',  'bo', 'FEKO MoM (2/16.5/40 kS/m)'),
        ('AC_edge2',        'ko', None),
        ('AC_edge2_sig40k', 'gs', None),
    ]:
        fl = sorted(k[2] for k in feko if k[0] == cname and k[1] == 'CM' and k[2] <= 300.1e6)
        ax.semilogx([f / 1e6 for f in fl], [dB(z(feko[(cname, 'CM', f)], 'NEXT_c')) for f in fl],
                    mkr, ms=3.8, mfc='none', mew=1.1, ls='none', label=lbl_m)
    ax.annotate(f'Crossover\n(~{f_cross_MHz:.0f} MHz)', xy=(f_cross_MHz, -42.5), xytext=(0.75, -32.0), fontsize=6.8,
                arrowprops=dict(arrowstyle='->', lw=0.8, color='black'),
                bbox=dict(fc='white', ec='#aaaaaa', lw=0.5, pad=1.2))
    ax.set(title='(a) 20:1 Anisotropic CFRP Ply Orientation', xlabel='Frequency (MHz)', ylabel='|CM NEXT| (dB)')
    ax.grid(True, which='both', ls='--', alpha=0.28)
    ax.legend(fontsize=6.0, loc='lower right')

    ax = axes[1]
    for lbl, sty, name in [
        ('Rc_0mOhm',    'k-',  'Ideal 6061-T6 ($R_c\\approx 0$)'),
        ('Rc_50mOhm',   'b-',  '$R_c = 50\\,\\mathrm{m}\\Omega$'),
        ('Rc_500mOhm',  'r-',  '$R_c = 500\\,\\mathrm{m}\\Omega$'),
        ('Zc_500m_2nH', 'm--', '$500\\,\\mathrm{m}\\Omega + j\\omega(2\\,\\mathrm{nH})$'),
    ]:
        ax.semilogx(fd_MHz, [dB(z(gan(lbl, 'CM', f), 'NEXT_c')) for f in f_an], sty, lw=1.5, label=name)
    for cname, mkr, lbl_m in [
        ('AC_edge2',        'ko', 'FEKO MoM (0, 50, 500 m$\\Omega$)'),
        ('AC_edge2_Rc50m',  'bs', None),
        ('AC_edge2_Rc500m', 'r^', None),
    ]:
        fl = sorted(k[2] for k in feko if k[0] == cname and k[1] == 'CM' and k[2] <= 300.1e6)
        ax.semilogx([f / 1e6 for f in fl], [dB(z(feko[(cname, 'CM', f)], 'NEXT_c')) for f in fl],
                    mkr, ms=3.8, mfc='none', mew=1.1, ls='none', label=lbl_m)
    ax.set(title='(b) Fastener Contact Impedance $Z_c = R_c + j\\omega L_c$', xlabel='Frequency (MHz)', ylabel='|CM NEXT| (dB)')
    ax.grid(True, which='both', ls='--', alpha=0.28)
    ax.legend(fontsize=6.1, loc='lower right')
    fig.savefig(OUT / 'fig5_anisotropy_zc.pdf', bbox_inches='tight')
    plt.close(fig)

    # ==========================================================================
    # FIG 7 (fig6_e6_broadband_multiseam.pdf): Clean 3-Series CM NEXT (0.1-500 MHz, 28-30 FEKO pts!)
    # ==========================================================================
    e6_cases = ['AC_edge2', 'AC_shift70_edge2', 'ACA_double_edge2', 'ACA_double_stagger']
    titles = {
        'AC_edge2': '(a) Case S1: Centered Seam ($x_s=120$ mm)',
        'AC_shift70_edge2': '(b) Case M1: Shifted Seam ($x_s=70$ mm)',
        'ACA_double_edge2': '(c) Case M2: Aligned Double Seam (Al–CFRP–Al)',
        'ACA_double_stagger': '(d) Case M3: Staggered Double Seam',
    }
    fig, axes = plt.subplots(2, 2, figsize=(7.16, 4.75), sharex=True, sharey=True)
    for ax, c in zip(axes.ravel(), e6_cases):
        f_dg = np.array(sorted(k[3] for k in dg_e6 if k[0] == 'TC_DG_MTL' and k[1] == c and k[2] == 'CM'))
        f_fk = np.array(sorted(k[2] for k in feko if k[0] == c and k[1] == 'CM'))
        ax.axvspan(300, 520, color='#fff3cd', alpha=0.55, zorder=0)
        ax.semilogx(f_dg / 1e6, [dB(z(dg_e6[('Legacy_DG', c, 'CM', f)], 'NEXT_c')) for f in f_dg],
                    color='#d62728', lw=1.35, ls='--', label='DG (Seg-DG)')
        ax.semilogx(f_dg / 1e6, [dB(z(dg_e6[('TC_DG_MTL', c, 'CM', f)], 'NEXT_c')) for f in f_dg],
                    color='#1b9e77', lw=1.80, ls='-', label='TC-DG-MTL')
        ax.semilogx(f_fk / 1e6, [dB(z(feko[(c, 'CM', f)], 'NEXT_c')) for f in f_fk],
                    'ko', ms=3.7, mfc='white', mew=1.1, ls='none', zorder=6, label='FEKO MoM')
        ax.set_title(titles[c], fontweight='bold')
        ax.set_xlim(0.1, 520); ax.set_ylim(-82, -10)
        ax.grid(True, which='both', ls='--', alpha=0.28)
    axes[0, 0].text(395, -17, '$L > \\lambda/4$', fontsize=6.2, color='#8a6d00', ha='center', style='italic',
                    bbox=dict(fc='#fff3cd', ec='none', alpha=0.7, pad=0.4))
    axes[0, 0].set_ylabel('|CM NEXT| (dB)'); axes[1, 0].set_ylabel('|CM NEXT| (dB)')
    axes[1, 0].set_xlabel('Frequency (MHz)'); axes[1, 1].set_xlabel('Frequency (MHz)')
    handles, labels = axes[0, 0].get_legend_handles_labels()
    fig.legend(handles, labels, loc='lower center', ncol=3, frameon=True, bbox_to_anchor=(0.5, -0.01))
    fig.tight_layout(rect=[0, 0.06, 1, 1])
    fig.savefig(OUT / 'fig6_e6_broadband_multiseam.pdf', bbox_inches='tight')
    plt.close(fig)

    # ==========================================================================
    # FIG 8 (fig7_e6_currents_dm.pdf): Case M3 FEKO vs. TC-DG 2D Currents + Clean 3-Series DM NEXT
    # ==========================================================================
    e6_cur = np.load(DATA / 'dg_1p5mm_e6_current_maps.npz')
    fk_cur = np.load(DATA / 'feko_1p5mm_current_maps.npz')
    fig = plt.figure(figsize=(7.16, 4.95), constrained_layout=True)
    gs = fig.add_gridspec(2, 2, height_ratios=[1.05, 1.0])

    m3_seams = [(79.0, 81.0, [(-42.5, -37.5), (37.5, 42.5)]), (159.0, 161.0, [(-2.5, 2.5)])]
    ax_a = fig.add_subplot(gs[0, 0])
    im_m3 = plot_current_panel(ax_a, *feko_cell_grid(fk_cur, 'ACA_double_stagger_100M', 'double_stagger'),
                               '(a) Full-Wave FEKO MoM: Case M3 @ 100 MHz', m3_seams, is_feko=True)
    ax_a.set_ylabel('$y$ (mm)'); ax_a.set_xlabel('$x$ (mm)')
    ax_a.text(40, 50, 'Al', color='white', fontsize=7.0, weight='bold', ha='center')
    ax_a.text(120, 50, 'CFRP', color='white', fontsize=7.0, weight='bold', ha='center')
    ax_a.text(200, 50, 'Al', color='white', fontsize=7.0, weight='bold', ha='center')

    ax_b = fig.add_subplot(gs[0, 1])
    plot_current_panel(ax_b, *load_tc_current(e6_cur, 'ACA_double_stagger_100M', gap_xs=(80.0, 160.0)),
                       '(b) Proposed TC-DG-MTL: Case M3 @ 100 MHz', m3_seams, is_feko=False)
    ax_b.set_xlabel('$x$ (mm)')
    ax_b.text(40, 50, 'Al', color='white', fontsize=7.0, weight='bold', ha='center')
    ax_b.text(120, 50, 'CFRP', color='white', fontsize=7.0, weight='bold', ha='center')
    ax_b.text(200, 50, 'Al', color='white', fontsize=7.0, weight='bold', ha='center')
    cbar = fig.colorbar(im_m3, ax=[ax_a, ax_b], shrink=0.92, pad=0.015)
    cbar.set_label('$|\\mathbf{J}_s|$ (A/m)')

    for col_i, (c, title) in enumerate([
        ('AC_shift70_edge2', '(c) Case M1: DM NEXT (0.1–500 MHz)'),
        ('ACA_double_edge2', '(d) Case M2: DM NEXT (0.1–500 MHz)'),
    ]):
        ax = fig.add_subplot(gs[1, col_i])
        f_dg = np.array(sorted(k[3] for k in dg_e6 if k[0] == 'TC_DG_MTL' and k[1] == c and k[2] == 'DM'))
        f_fk = np.array(sorted(k[2] for k in feko if k[0] == c and k[1] == 'DM'))
        ax.axvspan(300, 520, color='#fff3cd', alpha=0.55, zorder=0)
        ax.semilogx(f_dg / 1e6, [dB(z(dg_e6[('Legacy_DG', c, 'DM', f)], 'NEXT_d')) for f in f_dg],
                    color='#d62728', lw=1.35, ls='--', label='DG (Seg-DG)')
        ax.semilogx(f_dg / 1e6, [dB(z(dg_e6[('TC_DG_MTL', c, 'DM', f)], 'NEXT_d')) for f in f_dg],
                    color='#1b9e77', lw=1.75, ls='-', label='TC-DG-MTL')
        ax.semilogx(f_fk / 1e6, [dB(z(feko[(c, 'DM', f)], 'NEXT_d')) for f in f_fk],
                    'ko', ms=3.7, mfc='white', mew=1.1, ls='none', zorder=6, label='FEKO MoM')
        ax.set(xlim=(0.1, 520), ylim=(-122, -25), title=title, xlabel='Frequency (MHz)')
        if col_i == 0:
            ax.set_ylabel('|DM NEXT| (dB)')
            ax.legend(loc='lower right', fontsize=6.5)
        ax.grid(True, which='both', ls='--', alpha=0.28)

    fig.savefig(OUT / 'fig7_e6_currents_dm.pdf', bbox_inches='tight', dpi=300)
    plt.close(fig)
    print('ALL DENSE 3-SERIES + FEKO-CURRENT IEEE FIGURES EXPORTED CLEANLY!')


if __name__ == '__main__':
    main()
