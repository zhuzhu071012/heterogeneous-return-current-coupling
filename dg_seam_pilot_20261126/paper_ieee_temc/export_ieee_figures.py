"""Export all 7 IEEE T-EMC publication-grade vector PDF figures (TrueType fonttype 42)
plus the E7 physical VNA test-coupon mechanical fabrication drawing (PDF & PNG).

All numerical curves and points are read directly from verified CSV/NPZ simulation datasets.
"""
import csv
import shutil
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LogNorm
from matplotlib.patches import FancyBboxPatch, Rectangle, Circle, FancyArrowPatch

ROOT = Path(__file__).resolve().parent.parent
OUT = Path(__file__).resolve().parent / 'figures'
OUT.mkdir(parents=True, exist_ok=True)
ART = Path(r'C:\Users\DELL\.gemini\antigravity\brain\a68295b9-e92c-4b4c-a9c4-51d435075c4c')

plt.rcParams.update({
    'pdf.fonttype': 42,
    'ps.fonttype': 42,
    'font.family': 'serif',
    'font.serif': ['Times New Roman', 'DejaVu Serif'],
    'mathtext.fontset': 'stix',
    'font.size': 8.5,
    'axes.titlesize': 9.0,
    'axes.labelsize': 8.5,
    'legend.fontsize': 7.4,
    'xtick.labelsize': 7.8,
    'ytick.labelsize': 7.8,
    'axes.linewidth': 0.75,
})


def load_csv(name):
    with (ROOT / name).open() as f:
        return list(csv.DictReader(f))


def z(r, k):
    return complex(float(r[k + '_real']), float(r[k + '_imag']))


def dB(v):
    return 20.0 * np.log10(max(abs(v), 1e-30))


# ==============================================================================
# FIG 1: Problem Geometry & TC-DG-MTL Orthogonal Architecture (Vector Schematic)
# ==============================================================================
def make_fig1():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.16, 2.85), gridspec_kw={'width_ratios': [1.12, 1.0]})

    # --- Panel (a): Plan-view Al-CFRP seam & differential pairs ---
    ax = ax1
    # Left Al panel [0, 119]
    ax.add_patch(Rectangle((0, -60), 119, 120, fc='#d9e6f2', ec='#2c5985', lw=1.1))
    # Right CFRP panel [121, 240]
    ax.add_patch(Rectangle((121, -60), 119, 120, fc='#d9d9d9', ec='#404040', lw=1.1, hatch='///'))
    # Seam open slot [119, 121]
    ax.add_patch(Rectangle((119, -60), 2, 120, fc='white', ec='#b30000', lw=0.7, ls='--'))
    # Fasteners (edge2 example at y = +/-40mm, 5mm wide)
    for yf in (-42.5, 37.5):
        ax.add_patch(Rectangle((118.2, yf), 3.6, 5.0, fc='#2ca02c', ec='#0b4f0b', lw=0.9, zorder=5))
    # Wire pairs (x in [20, 220], y = -10 +/- 1.1 and +10 +/- 1.1)
    for yw, col in [(-11.8, '#d62728'), (-8.2, '#d62728'), (8.2, '#1f77b4'), (11.8, '#1f77b4')]:
        ax.plot([20, 220], [yw, yw], color=col, lw=1.35, zorder=6)
    # Center-tap grounding nodes & loading arms
    for x0 in (20, 220):
        for cy, col in [(-10, '#d62728'), (10, '#1f77b4')]:
            ax.plot([x0, x0], [cy - 1.8, cy + 1.8], color=col, lw=1.4, zorder=6)
            ax.scatter([x0], [cy], s=20, c='gold', edgecolors='black', lw=0.6, zorder=7)

    # Return current detour schematic arrows (dashed green/orange)
    arr_kw = dict(arrowstyle='-|>', mutation_scale=8, lw=1.1, color='#d95f02', zorder=7)
    ax.annotate('', xy=(114, -10), xytext=(55, -10), arrowprops=arr_kw)
    ax.annotate('', xy=(115, -39), xytext=(115, -13), arrowprops=arr_kw)
    ax.annotate('', xy=(126, -40), xytext=(114, -40), arrowprops=arr_kw)
    ax.annotate('', xy=(125, -13), xytext=(125, -39), arrowprops=arr_kw)
    ax.annotate('', xy=(185, -10), xytext=(127, -10), arrowprops=arr_kw)

    ax.text(56, 47, 'Al Panel\n($\\sigma_L = 35$ MS/m)', ha='center', va='center', fontsize=7.2,
            bbox=dict(fc='white', ec='none', alpha=0.82, pad=1.2))
    ax.text(182, 47, 'CFRP Panel\n($\\sigma_{Rx}, \\sigma_{Ry}$)', ha='center', va='center', fontsize=7.2,
            bbox=dict(fc='white', ec='none', alpha=0.82, pad=1.2))
    ax.text(65, -24, 'Aggressor ($y=-10$ mm)', color='#a50f15', fontsize=6.8, ha='center')
    ax.text(65, 22, 'Victim ($y=+10$ mm)', color='#08519c', fontsize=6.8, ha='center')
    ax.annotate('Fasteners ($w_f=5$ mm,\n$Z_c = R_c + j\\omega L_c$)', xy=(121.8, 40), xytext=(142, 22),
                fontsize=6.5, color='#0b4f0b', ha='left',
                arrowprops=dict(arrowstyle='->', color='#0b4f0b', lw=0.8),
                bbox=dict(fc='white', ec='#2ca02c', lw=0.5, alpha=0.9, pad=1.2))
    ax.annotate('2 mm seam gap', xy=(120, -52), xytext=(138, -54), fontsize=6.5, color='#b30000',
                arrowprops=dict(arrowstyle='->', color='#b30000', lw=0.8))
    ax.text(120, -29, '2D Detour\n($J_y, \\mathbf{L}_y$)', fontsize=6.5, color='#a63603', ha='center',
            bbox=dict(fc='white', ec='none', alpha=0.85, pad=0.8))

    ax.set_xlim(-6, 246)
    ax.set_ylim(-68, 68)
    ax.set_xlabel('$x$ (mm), $L_{\\mathrm{tot}} = 240$ mm ($h = 4$ mm, $t_g = 1.3$ mm)')
    ax.set_ylabel('$y$ (mm), $W = 120$ mm')
    ax.set_title('(a) Heterogeneous Metal–CFRP Seam Benchmark', fontweight='bold')

    # --- Panel (b): Orthogonal TC-DG-MTL Circuit Cell ---
    ax = ax2
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axis('off')
    ax.set_title('(b) Orthogonal TC-DG-MTL Network Discretization', fontweight='bold')

    # Draw 3 longitudinal strip tracks across 3 x-nodes (x_m-1, x_m, x_m+1)
    xs = [1.4, 5.0, 8.6]
    ys_s = [2.0, 4.6, 7.2]
    # Wire track at top
    ax.plot([0.8, 9.2], [9.0, 9.0], color='#d62728', lw=1.6)
    ax.text(5.0, 9.35, 'Overhead Wires ($\\mathbf{L}_x, \\mathbf{C}_x$ exact flat-strip GMD)', ha='center', fontsize=6.8, color='#a50f15')
    # Coupling arrows from wire to strips
    for x0 in (3.2, 6.8):
        ax.annotate('', xy=(x0, 7.35), xytext=(x0, 8.85),
                    arrowprops=dict(arrowstyle='<->', color='#666666', lw=0.75, ls='--'))

    for idx_y, yy in enumerate(ys_s):
        # Left span box & right span box
        for xL, xR in [(xs[0], xs[1]), (xs[1], xs[2])]:
            ax.plot([xL, xR], [yy, yy], color='#1f77b4', lw=1.4)
            bx = 0.5 * (xL + xR)
            if idx_y == 1 and xL == xs[1]:
                # Seam open slot on middle strip!
                ax.add_patch(Rectangle((bx - 0.55, yy - 0.35), 1.1, 0.7, fc='white', ec='#b30000', lw=0.8, ls='--', zorder=4))
                ax.text(bx, yy, 'Gap', ha='center', va='center', fontsize=6.0, color='#b30000', zorder=5)
            elif idx_y == 2 and xL == xs[1]:
                ax.add_patch(FancyBboxPatch((bx - 0.72, yy - 0.34), 1.44, 0.68, boxstyle='round,pad=0.05',
                                            fc='#d9f0d3', ec='#0b4f0b', lw=0.8, zorder=4))
                ax.text(bx, yy, 'Bridge+$Z_c$', ha='center', va='center', fontsize=5.8, color='#0b4f0b', zorder=5)
            else:
                ax.add_patch(FancyBboxPatch((bx - 0.65, yy - 0.32), 1.3, 0.64, boxstyle='round,pad=0.05',
                                            fc='#deebf7', ec='#1f77b4', lw=0.7, zorder=4))
                ax.text(bx, yy, '$\\mathbf{Y}_{\\mathrm{span}}$', ha='center', va='center', fontsize=6.2, color='#08306b', zorder=5)
        ax.text(0.45, yy, f'$k={idx_y+1}$', ha='center', va='center', fontsize=6.6, color='#08306b')

    # Transverse branches at each x_m node (Z_s,y + j*omega*Ly)
    for xm in xs:
        for k in range(2):
            y1, y2 = ys_s[k], ys_s[k + 1]
            yc = 0.5 * (y1 + y2)
            ax.plot([xm, xm], [y1, y2], color='#d95f02', lw=1.3, zorder=3)
            ax.add_patch(FancyBboxPatch((xm - 0.52, yc - 0.33), 1.04, 0.66, boxstyle='round,pad=0.04',
                                        fc='#fee6ce', ec='#d95f02', lw=0.75, zorder=4))
            ax.text(xm, yc, '$Z_{s,y},\\mathbf{L}_y$', ha='center', va='center', fontsize=5.6, color='#8c2d04', zorder=5)
        for yy in ys_s:
            ax.scatter([xm], [yy], s=18, c='black', zorder=6)

    # Mutual coupling arc between transverse Ly branches
    arc = FancyArrowPatch((1.95, 3.3), (4.45, 3.3), connectionstyle='arc3,rad=-0.28',
                          arrowstyle='<->', mutation_scale=7, lw=0.85, ls=':', color='#8c2d04', zorder=6)
    ax.add_patch(arc)
    ax.text(3.2, 2.75, '$M_{y,pq}$', ha='center', fontsize=6.4, color='#8c2d04')

    ax.text(xs[0], 1.15, '$x_{m-1}$', ha='center', fontsize=7.0)
    ax.text(xs[1], 1.15, '$x_{sL}$', ha='center', fontsize=7.0, fontweight='bold')
    ax.text(xs[2], 1.15, '$x_{sR}$', ha='center', fontsize=7.0, fontweight='bold')
    ax.text(5.0, 0.35, 'Orthogonal decoupling ($\\hat{\\mathbf{x}}\\cdot\\hat{\\mathbf{y}}=0 \\Rightarrow M_{xy}=0$); coupled via KCL',
            ha='center', fontsize=6.4, style='italic', color='#333333')

    fig.tight_layout(pad=0.6)
    fig.savefig(OUT / 'fig1_geometry_architecture.pdf', bbox_inches='tight')
    plt.close(fig)


# ==============================================================================
# FIG 2: Step 1+2 Seam Baseline & Ly Ablation (AC_edge2 & AC_center1, CM & DM)
# ==============================================================================
def make_fig2():
    feko = load_csv('feko_seam_responses.csv')
    dg = load_csv('dg_seam_responses.csv')
    freqs = [1e6, 10e6, 100e6, 300e6]
    fx = [f / 1e6 for f in freqs]

    def gf(kind, seam, mode, f, lvl='M1'):
        return [r for r in feko if r['kind'] == kind and r['seam'] == seam and r['mode'] == mode and float(r['f_Hz']) == f and r['level'] == lvl][0]

    def gd(method, kind, seam, mode, f):
        return [r for r in dg if r['method'] == method and r['kind'] == kind and r['seam'] == seam and r['mode'] == mode and float(r['f_Hz']) == f][0]

    fig, axes = plt.subplots(2, 2, figsize=(7.16, 4.9), sharex=True)
    panels = [
        (axes[0, 0], 'AC', 'edge2',   'CM', 'NEXT_c', '(a) AC_edge2: CM NEXT'),
        (axes[0, 1], 'AC', 'center1', 'CM', 'NEXT_c', '(b) AC_center1: CM NEXT'),
        (axes[1, 0], 'AC', 'edge2',   'DM', 'NEXT_d', '(c) AC_edge2: DM NEXT'),
        (axes[1, 1], 'AC', 'center1', 'DM', 'NEXT_d', '(d) AC_center1: DM NEXT'),
    ]
    for ax, kind, seam, mode, key, title in panels:
        ax.semilogx(fx, [dB(z(gf(kind, 'continuous', mode, f), key)) for f in freqs],
                    'k:', lw=1.1, alpha=0.65, label='FEKO continuous (ref)')
        ax.semilogx(fx, [dB(z(gf(kind, seam, mode, f), key)) for f in freqs],
                    'ko-', lw=1.7, ms=5.5, label='FEKO M1 (7.1k unks)')
        if seam == 'edge2':
            ax.semilogx([10, 100], [dB(z(gf('AC', 'edge2', mode, f, 'M2'), key)) for f in (10e6, 100e6)],
                        'ks', ms=7.2, mfc='none', mew=1.3, ls='none', label='FEKO M2 (20.9k unks)')
        ax.semilogx(fx, [dB(z(gd('Legacy_DG', kind, seam, mode, f), key)) for f in freqs],
                    'r^--', lw=1.3, ms=4.8, label='Legacy DG (no transv.)')
        ax.semilogx(fx, [dB(z(gd('TC_DG_noLy', kind, seam, mode, f), key)) for f in freqs],
                    'ms-.', lw=1.3, ms=4.5, label='TC-DG w/o $\\mathbf{L}_y$ (ablation)')
        ax.semilogx(fx, [dB(z(gd('TC_DG_MTL', kind, seam, mode, f), key)) for f in freqs],
                    'gD-', lw=1.6, ms=4.8, label='TC-DG-MTL (full, zero fit)')
        ax.set_title(title, fontweight='bold')
        ax.grid(True, which='both', ls='--', alpha=0.3)
        ax.set_ylabel('|NEXT| (dB)')

    axes[1, 0].set_xlabel('Frequency (MHz)')
    axes[1, 1].set_xlabel('Frequency (MHz)')
    handles, labels = axes[0, 0].get_legend_handles_labels()
    fig.legend(handles, labels, loc='lower center', ncol=3, frameon=True, bbox_to_anchor=(0.5, -0.02))
    fig.tight_layout(rect=[0, 0.08, 1, 1])
    fig.savefig(OUT / 'fig2_seam_ablation.pdf', bbox_inches='tight')
    plt.close(fig)


# ==============================================================================
# FIG 3: 2D Return-Current Vector Maps (100 MHz CM, 4 panels)
# ==============================================================================
def make_fig3():
    cur = np.load(ROOT / 'dg_current_maps.npz')
    fig, axes = plt.subplots(2, 2, figsize=(7.16, 4.65), constrained_layout=True)

    def plot_cur(ax, tag, title, bridges_mm):
        x_mid = cur[tag + '_x_mid'] * 1e3
        x_nodes = cur[tag + '_x_nodes'] * 1e3
        sy = cur[tag + '_strip_y'] * 1e3
        Jx = cur[tag + '_Jx']
        Jy_n = cur[tag + '_Jy_nodes']
        Jy_s = np.zeros((len(x_nodes), len(sy)), dtype=complex)
        Jy_s[:, 0] = 0.5 * Jy_n[:, 0]
        Jy_s[:, 1:-1] = 0.5 * (Jy_n[:, :-1] + Jy_n[:, 1:])
        Jy_s[:, -1] = 0.5 * Jy_n[:, -1]
        Jy_mid = 0.5 * (Jy_s[:-1, :] + Jy_s[1:, :])
        gap_idx = int(np.argmin(np.abs(x_mid - 120.0)))
        Jy_mid[gap_idx, :] = 0.0
        Jmag = np.sqrt(np.abs(Jx)**2 + np.abs(Jy_mid)**2)
        dy = sy[1] - sy[0]
        y_edges = np.r_[sy - 0.5 * dy, sy[-1] + 0.5 * dy]
        Jplot = np.ma.masked_where(Jmag < 1e-6, Jmag)
        im = ax.pcolormesh(x_nodes, y_edges, Jplot.T, shading='flat', cmap='inferno',
                           norm=LogNorm(vmin=3e-4, vmax=3e-1), rasterized=True)

        ref_phase = np.angle(np.sum(Jx[len(x_mid)//4, :]))
        u_vec = np.real(Jx * np.exp(-1j * ref_phase))
        v_vec = np.real(Jy_mid * np.exp(-1j * ref_phase))
        sx_idx = [i for i in range(len(x_mid)) if i != gap_idx]
        sy_idx = np.arange(1, len(sy), 3)
        X_q, Y_q = np.meshgrid(x_mid[sx_idx], sy[sy_idx], indexing='ij')
        U_q, V_q = u_vec[np.ix_(sx_idx, sy_idx)], v_vec[np.ix_(sx_idx, sy_idx)]
        M_q = np.hypot(U_q, V_q)
        scale_q = np.where(M_q > 1e-4, np.power(M_q / (M_q.max() + 1e-30), 0.38) / (M_q + 1e-30), 0.0)
        ax.quiver(X_q, Y_q, U_q * scale_q, V_q * scale_q, color='cyan', alpha=0.88,
                  scale=25, width=0.0038, headwidth=3.6, headlength=4.2)

        ax.axvline(120, color='white', ls=':', lw=0.6, alpha=0.6)
        if bridges_mm is not None:
            y_pts = [-60.0]
            for lo, hi in bridges_mm:
                y_pts.extend([lo, hi])
            y_pts.append(60.0)
            for k in range(0, len(y_pts), 2):
                if y_pts[k + 1] > y_pts[k]:
                    ax.fill_between([119, 121], y_pts[k], y_pts[k + 1], color='#222222', edgecolor='white', lw=0.4, zorder=4)
            for lo, hi in bridges_mm:
                ax.fill_between([119, 121], lo, hi, color='#00ff88', alpha=0.55, edgecolor='#00ff88', lw=0.9, zorder=5)
        ax.plot([20, 220], [-10, -10], color='#ffee33', lw=1.4, label='Aggressor')
        ax.plot([20, 220], [+10, +10], color='#66ccff', lw=1.3, ls='--', label='Victim')
        ax.scatter([20, 220, 20, 220], [-10, -10, 10, 10], c=['#ffee33', '#ffee33', '#66ccff', '#66ccff'],
                   edgecolors='black', s=18, lw=0.5, zorder=6)
        ax.text(55, 50, 'Al', color='white', fontsize=7.5, weight='bold', ha='center')
        ax.text(185, 50, 'CFRP', color='white', fontsize=7.5, weight='bold', ha='center')
        ax.set(xlim=(0, 240), ylim=(-60, 60), title=title)
        return im

    plot_cur(axes[0, 0], 'AC_continuous_100M', '(a) Continuous Al–CFRP', None)
    im1 = plot_cur(axes[0, 1], 'AC_edge2_100M', '(b) Two Edge Fasteners (Detour)', [(-42.5, -37.5), (37.5, 42.5)])
    plot_cur(axes[1, 0], 'AC_asym3_100M', '(c) Three Asymmetric Fasteners', [(-47.5, -42.5), (7.5, 12.5), (42.5, 47.5)])
    plot_cur(axes[1, 1], 'AC_edge2_leg_100M', '(d) Legacy DG ($J_y = 0$ Failure)', [(-42.5, -37.5), (37.5, 42.5)])

    for ax in axes[1, :]:
        ax.set_xlabel('$x$ (mm)')
    for ax in axes[:, 0]:
        ax.set_ylabel('$y$ (mm)')
    axes[0, 0].legend(loc='lower right', fontsize=6.5, facecolor='#111111', labelcolor='white', framealpha=0.78)
    cbar = fig.colorbar(im1, ax=axes, shrink=0.90, pad=0.015)
    cbar.set_label('Plate Return Current $|\\mathbf{J}_s|$ (A/m)')
    fig.savefig(OUT / 'fig3_return_current_2d.pdf', bbox_inches='tight', dpi=300)
    plt.close(fig)


# ==============================================================================
# FIG 4: 7 Blind Holdouts Validation (6-panel IEEE double-column)
# ==============================================================================
def make_fig4():
    feko_h = load_csv('feko_holdout_responses.csv')
    dg_h = load_csv('dg_holdout_responses.csv')
    h_sum = load_csv('holdout_comparison_summary.csv')
    freqs = [1e6, 10e6, 100e6, 300e6]
    fx = [f / 1e6 for f in freqs]
    cases = ['AC_edge2_Rc50m', 'AC_edge2_Rc500m', 'AC_asym3', 'AC_edge2_h8mm', 'AC_edge2_R200', 'AC_edge2_sig2k', 'AC_edge2_sig40k']

    def gfh(case, mode, f):
        return [r for r in feko_h if r['case'] == case and r['mode'] == mode and float(r['f_Hz']) == f][0]

    def gdh(method, case, mode, f):
        return [r for r in dg_h if r['method'] == method and r['case'] == case and r['mode'] == mode and float(r['f_Hz']) == f][0]

    fig, axes = plt.subplots(2, 3, figsize=(7.16, 4.35), constrained_layout=True)
    h_panels = [
        (axes[0, 0], 'AC_edge2_Rc50m',  '(a) $R_c = 50\\,\\mathrm{m}\\Omega$'),
        (axes[0, 1], 'AC_edge2_Rc500m', '(b) $R_c = 500\\,\\mathrm{m}\\Omega$'),
        (axes[0, 2], 'AC_asym3',        '(c) 3 Asym. Fasteners'),
        (axes[1, 0], 'AC_edge2_h8mm',   '(d) Wire Height $h=8$ mm'),
        (axes[1, 1], 'AC_edge2_R200',   '(e) Load $R_L = 200\\,\\Omega$'),
    ]
    for ax, case, title in h_panels:
        ax.semilogx(fx, [dB(z(gfh(case, 'CM', f), 'NEXT_c')) for f in freqs], 'ko-', lw=1.6, ms=5.0, label='FEKO M1')
        ax.semilogx(fx, [dB(z(gdh('Legacy_DG', case, 'CM', f), 'NEXT_c')) for f in freqs], 'r^--', lw=1.2, ms=4.5, label='Legacy DG')
        ax.semilogx(fx, [dB(z(gdh('TC_DG_MTL', case, 'CM', f), 'NEXT_c')) for f in freqs], 'gD-', lw=1.5, ms=4.4, label='TC-DG-MTL')
        ax.set_title(title, fontweight='bold')
        ax.grid(True, which='both', ls='--', alpha=0.3)
    axes[0, 0].legend(loc='lower right', fontsize=6.6)
    axes[0, 0].set_ylabel('|CM NEXT| (dB)')
    axes[1, 0].set_ylabel('|CM NEXT| (dB)')
    axes[1, 0].set_xlabel('Frequency (MHz)')
    axes[1, 1].set_xlabel('Frequency (MHz)')

    ax = axes[1, 2]
    short_lbl = ['Rc50m', 'Rc500m', 'asym3', 'h=8', 'R=200', '2k', '40k']
    x = np.arange(len(cases)); w = 0.36
    leg_e = [np.mean([abs(float(r['leg_NEXT_dB'])) for r in h_sum if r['case'] == c and r['mode'] == 'CM']) for c in cases]
    tc_e = [np.mean([abs(float(r['tc_NEXT_dB'])) for r in h_sum if r['case'] == c and r['mode'] == 'CM']) for c in cases]
    ax.bar(x - w/2, leg_e, width=w, color='#d62728', label='Legacy DG')
    ax.bar(x + w/2, tc_e, width=w, color='#2ca02c', label='TC-DG-MTL')
    ax.set_xticks(x); ax.set_xticklabels(short_lbl, rotation=32, ha='right', fontsize=6.8)
    ax.set_title('(f) Mean |Error| (All 7)', fontweight='bold')
    ax.set_ylabel('Mean |Err| (dB)')
    ax.grid(True, axis='y', ls='--', alpha=0.3)
    ax.legend(fontsize=6.5, loc='upper right')

    fig.savefig(OUT / 'fig4_holdout_validation.pdf', bbox_inches='tight')
    plt.close(fig)


# ==============================================================================
# FIG 5: CFRP Anisotropy Crossover & Fastener Contact Impedance Zc
# ==============================================================================
def make_fig5():
    feko_h = load_csv('feko_holdout_responses.csv')
    feko_s1 = load_csv('feko_seam_responses.csv')
    aniso = load_csv('dg_anisotropy_zc_sweep.csv')
    freqs = [1e6, 10e6, 100e6, 300e6]
    fx = [f / 1e6 for f in freqs]
    f_dense = sorted({float(r['f_Hz']) for r in aniso})
    fd_MHz = [f / 1e6 for f in f_dense]

    def gan(lbl, mode, f):
        return [r for r in aniso if r['label'] == lbl and r['mode'] == mode and float(r['f_Hz']) == f][0]

    def gfh(case, mode, f):
        return [r for r in feko_h if r['case'] == case and r['mode'] == mode and float(r['f_Hz']) == f][0]

    fig, axes = plt.subplots(1, 2, figsize=(7.16, 2.95), constrained_layout=True)

    ax = axes[0]
    for lbl, sty, name in [
        ('Iso_2k',    'b--', 'Iso 2 kS/m (lower)'),
        ('UD_90deg',  'c-',  'UD-90$^\\circ$ ($\\sigma_x$=2k, $\\sigma_y$=40k)'),
        ('Iso_16p5k', 'k-',  'Iso 16.5 kS/m (base)'),
        ('UD_0deg',   'r-',  'UD-0$^\\circ$ ($\\sigma_x$=40k, $\\sigma_y$=2k)'),
        ('Iso_40k',   'g--', 'Iso 40 kS/m (upper)'),
    ]:
        ax.semilogx(fd_MHz, [dB(z(gan(lbl, 'CM', f), 'NEXT_c')) for f in f_dense], sty, lw=1.45, label=name)
    ax.semilogx(fx, [dB(z(gfh('AC_edge2_sig2k', 'CM', f), 'NEXT_c')) for f in freqs], 'bo', ms=4.8, mfc='none', mew=1.2, ls='none', label='FEKO 2k/16.5k/40k')
    ax.semilogx(fx, [dB(z([r for r in feko_s1 if r['kind']=='AC' and r['seam']=='edge2' and r['mode']=='CM' and r['level']=='M1' and float(r['f_Hz'])==f][0], 'NEXT_c')) for f in freqs], 'ko', ms=4.8, mfc='none', mew=1.2, ls='none')
    ax.semilogx(fx, [dB(z(gfh('AC_edge2_sig40k', 'CM', f), 'NEXT_c')) for f in freqs], 'gs', ms=4.8, mfc='none', mew=1.2, ls='none')
    ax.annotate('Crossover\n(~6 MHz)', xy=(6.0, -42.5), xytext=(1.0, -32.0), fontsize=6.8,
                arrowprops=dict(arrowstyle='->', lw=0.8, color='black'),
                bbox=dict(fc='white', ec='#aaaaaa', lw=0.5, pad=1.2))
    ax.set(title='(a) 20:1 Anisotropic CFRP Ply Orientation', xlabel='Frequency (MHz)', ylabel='|CM NEXT| (dB)')
    ax.grid(True, which='both', ls='--', alpha=0.3)
    ax.legend(fontsize=6.2, loc='lower right')

    ax = axes[1]
    for lbl, sty, name in [
        ('Rc_0mOhm',    'k-',  'Ideal Al ($R_c\\approx 0$)'),
        ('Rc_50mOhm',   'b-',  '$R_c = 50\\,\\mathrm{m}\\Omega$'),
        ('Rc_500mOhm',  'r-',  '$R_c = 500\\,\\mathrm{m}\\Omega$'),
        ('Zc_500m_2nH', 'm--', '$500\\,\\mathrm{m}\\Omega + j\\omega(2\\,\\mathrm{nH})$'),
    ]:
        ax.semilogx(fd_MHz, [dB(z(gan(lbl, 'CM', f), 'NEXT_c')) for f in f_dense], sty, lw=1.5, label=name)
    ax.semilogx(fx, [dB(z([r for r in feko_s1 if r['kind']=='AC' and r['seam']=='edge2' and r['mode']=='CM' and r['level']=='M1' and float(r['f_Hz'])==f][0], 'NEXT_c')) for f in freqs], 'ko', ms=4.8, mfc='none', mew=1.2, ls='none', label='FEKO M1 ($0, 50, 500\\,\\mathrm{m}\\Omega$)')
    ax.semilogx(fx, [dB(z(gfh('AC_edge2_Rc50m', 'CM', f), 'NEXT_c')) for f in freqs], 'bs', ms=4.8, mfc='none', mew=1.2, ls='none')
    ax.semilogx(fx, [dB(z(gfh('AC_edge2_Rc500m', 'CM', f), 'NEXT_c')) for f in freqs], 'r^', ms=5.2, mfc='none', mew=1.2, ls='none')
    ax.set(title='(b) Fastener Contact Impedance $Z_c = R_c + j\\omega L_c$', xlabel='Frequency (MHz)', ylabel='|CM NEXT| (dB)')
    ax.grid(True, which='both', ls='--', alpha=0.3)
    ax.legend(fontsize=6.4, loc='lower right')

    fig.savefig(OUT / 'fig5_anisotropy_zc.pdf', bbox_inches='tight')
    plt.close(fig)


# ==============================================================================
# FIG 6 & FIG 7: Experiment E6 Broadband (0.1-500 MHz) & Multi-Seam Vector PDFs
# ==============================================================================
def make_fig6_fig7():
    feko_e6 = load_csv('feko_e6_responses.csv')
    feko_s1 = load_csv('feko_seam_responses.csv')
    dg_e6 = load_csv('dg_e6_responses.csv')
    e6_sum = load_csv('e6_comparison_summary.csv')

    feko_by_case = {(r['case'], r['mode'], round(float(r['f_Hz']), 1)): r for r in feko_e6}
    for r in feko_s1:
        if r['kind'] == 'AC' and r['seam'] == 'edge2' and r['level'] == 'M1':
            feko_by_case[('AC_edge2', r['mode'], round(float(r['f_Hz']), 1))] = r
    dg_by_key = {(r['method'], r['case'], r['mode'], round(float(r['f_Hz']), 1)): r for r in dg_e6}

    cases = ['AC_edge2', 'AC_shift70_edge2', 'ACA_double_edge2', 'ACA_double_stagger']
    titles = {
        'AC_edge2': '(a) Centered Seam ($x=120$ mm, edge2)',
        'AC_shift70_edge2': '(b) Shifted Seam ($x=70$ mm, edge2)',
        'ACA_double_edge2': '(c) Double Seam ($x=80,160$ mm, Al–CFRP–Al)',
        'ACA_double_stagger': '(d) Staggered Double (edge2 + center1)',
    }

    fig, axes = plt.subplots(2, 2, figsize=(7.16, 4.95), sharex=True, sharey=True)
    for ax, c in zip(axes.ravel(), cases):
        f_dg = np.array(sorted(k[3] for k in dg_by_key if k[0] == 'TC_DG_MTL' and k[1] == c and k[2] == 'CM'))
        f_MHz = f_dg / 1e6
        tc_n = [dB(z(dg_by_key[('TC_DG_MTL', c, 'CM', f)], 'NEXT_c')) for f in f_dg]
        tc_f = [dB(z(dg_by_key[('TC_DG_MTL', c, 'CM', f)], 'FEXT_c')) for f in f_dg]
        lg_n = [dB(z(dg_by_key[('Legacy_DG', c, 'CM', f)], 'NEXT_c')) for f in f_dg]
        f_fk = np.array(sorted(k[2] for k in feko_by_case if k[0] == c and k[1] == 'CM'))
        fk_n = [dB(z(feko_by_case[(c, 'CM', f)], 'NEXT_c')) for f in f_fk]
        fk_f = [dB(z(feko_by_case[(c, 'CM', f)], 'FEXT_c')) for f in f_fk]

        ax.semilogx(f_MHz, tc_n, color='#1f77b4', lw=1.6, label='TC-DG-MTL NEXT')
        ax.semilogx(f_MHz, tc_f, color='#d62728', lw=1.45, ls='--', label='TC-DG-MTL FEXT')
        ax.semilogx(f_MHz, lg_n, color='#7f7f7f', lw=1.1, ls=':', label='Legacy DG NEXT')
        ax.scatter(f_fk / 1e6, fk_n, color='#1f77b4', edgecolor='black', s=24, lw=0.6, zorder=5, marker='o', label='FEKO M1 NEXT')
        ax.scatter(f_fk / 1e6, fk_f, color='#d62728', edgecolor='black', s=26, lw=0.6, zorder=5, marker='^', label='FEKO M1 FEXT')
        ax.axvspan(300, 500, color='#fff2cc', alpha=0.55, zorder=0)
        if c == 'AC_edge2':
            ax.text(370, -15.5, '$L>\\lambda/4$', fontsize=6.4, ha='center', va='top', color='#7f6000')
        sub300 = [r for r in e6_sum if r['case'] == c and r['mode'] == 'CM' and float(r['f_Hz']) <= 300.1e6]
        sub500 = [r for r in e6_sum if r['case'] == c and r['mode'] == 'CM']
        e300 = np.mean([0.5 * (abs(float(r['tc_NEXT_dB'])) + abs(float(r['tc_FEXT_dB']))) for r in sub300])
        e500 = np.mean([0.5 * (abs(float(r['tc_NEXT_dB'])) + abs(float(r['tc_FEXT_dB']))) for r in sub500])
        ax.text(0.03, 0.94, f'$\\leq 300$ MHz: {e300:.2f} dB\n$\\leq 500$ MHz: {e500:.2f} dB',
                transform=ax.transAxes, va='top', fontsize=6.7,
                bbox=dict(boxstyle='round,pad=0.25', fc='white', ec='#bbbbbb', alpha=0.92))
        ax.set_title(titles[c], fontweight='bold')
        ax.grid(True, which='both', ls='--', alpha=0.3)
        ax.set_xlim(0.1, 550); ax.set_ylim(-82, -10)
    axes[0, 0].legend(loc='lower left', fontsize=6.3, ncol=2, framealpha=0.92)
    axes[1, 0].set_xlabel('Frequency (MHz)'); axes[1, 1].set_xlabel('Frequency (MHz)')
    axes[0, 0].set_ylabel('CM Crosstalk (dB)'); axes[1, 0].set_ylabel('CM Crosstalk (dB)')
    fig.tight_layout(pad=0.6)
    fig.savefig(OUT / 'fig6_e6_broadband_multiseam.pdf', bbox_inches='tight')
    plt.close(fig)

    # --- Fig 7: Multi-Seam 2D Current Maps + Broadband DM ---
    cmap_data = np.load(ROOT / 'dg_e6_current_maps.npz')
    fig2, axes2 = plt.subplots(2, 2, figsize=(7.16, 4.95))
    cur_specs = [
        (axes2[0, 0], 'AC_shift70_edge2', '(a) Shifted Seam ($x=70$ mm) @ 100 MHz',
         [(69, 71, [(-42.5, -37.5), (37.5, 42.5)])]),
        (axes2[0, 1], 'ACA_double_stagger', '(b) Staggered Double ($80,160$ mm) @ 100 MHz',
         [(79, 81, [(-42.5, -37.5), (37.5, 42.5)]), (159, 161, [(-2.5, 2.5)])]),
    ]
    for ax, tag, title, seam_draw in cur_specs:
        x_mid = cmap_data[tag + '_x_mid'] * 1e3
        x_nodes = cmap_data[tag + '_x_nodes'] * 1e3
        sy = cmap_data[tag + '_strip_y'] * 1e3
        Jx = cmap_data[tag + '_Jx']
        Jy_nodes = cmap_data[tag + '_Jy_nodes']
        Jy_at_y = np.zeros((len(x_nodes), len(sy)), dtype=complex)
        Jy_at_y[:, 0] = Jy_nodes[:, 0]; Jy_at_y[:, -1] = Jy_nodes[:, -1]
        Jy_at_y[:, 1:-1] = 0.5 * (Jy_nodes[:, :-1] + Jy_nodes[:, 1:])
        Jy_mid = 0.5 * (Jy_at_y[:-1, :] + Jy_at_y[1:, :])
        for xL, xR, _ in seam_draw:
            Jy_mid[(x_mid > xL) & (x_mid < xR), :] = 0.0
        Jmag = np.sqrt(np.abs(Jx)**2 + np.abs(Jy_mid)**2)
        vmax = np.percentile(Jmag, 99.5)
        vmin = max(vmax * 1e-3, 1e-4)
        X, Y = np.meshgrid(x_mid, sy, indexing='ij')
        pc = ax.pcolormesh(X, Y, np.maximum(Jmag, vmin), norm=LogNorm(vmin=vmin, vmax=vmax),
                           cmap='inferno', shading='nearest', rasterized=True)
        cbar = fig2.colorbar(pc, ax=ax, pad=0.02)
        cbar.set_label('$|\\mathbf{J}_s|$ (A/m)', fontsize=7.5)
        ref_phase = np.angle(Jx[len(x_mid)//4, np.argmin(np.abs(sy + 10.0))])
        ux = np.real(Jx * np.exp(-1j * ref_phase))
        uy = np.real(Jy_mid * np.exp(-1j * ref_phase))
        unorm = np.hypot(ux, uy) + 1e-12
        ix = np.linspace(0, len(x_mid) - 1, 18, dtype=int)
        iy = np.arange(1, len(sy), 3)
        XX, YY = np.meshgrid(x_mid[ix], sy[iy], indexing='ij')
        J_sub = np.maximum(Jmag[np.ix_(ix, iy)], vmin)
        scale_mag = np.clip(np.log10(J_sub / vmin) / np.log10(vmax / vmin), 0.15, 1.0)
        ax.quiver(XX, YY, (ux[np.ix_(ix, iy)] / unorm[np.ix_(ix, iy)]) * scale_mag,
                  (uy[np.ix_(ix, iy)] / unorm[np.ix_(ix, iy)]) * scale_mag,
                  color='cyan', alpha=0.88, scale=22, width=0.0048)
        for xL, xR, bridges in seam_draw:
            ax.axvspan(xL, xR, color='white', alpha=0.85, zorder=4)
            for lo, hi in bridges:
                ax.fill_between([xL, xR], lo, hi, color='#00e676', alpha=0.95, zorder=5)
        ax.plot([20, 220], [-10, -10], color='#00ff00', ls='--', lw=1.0, zorder=6)
        ax.plot([20, 220], [10, 10], color='white', ls=':', lw=1.0, zorder=6)
        ax.set(title=title, xlabel='$x$ (mm)', ylabel='$y$ (mm)', xlim=(0, 240), ylim=(-60, 60))
        ax.set_title(title, fontweight='bold')

    dm_specs = [
        (axes2[1, 0], 'AC_shift70_edge2', '(c) Shifted Seam DM (0.1–500 MHz)'),
        (axes2[1, 1], 'ACA_double_edge2', '(d) Double Seam DM (0.1–500 MHz)'),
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
        ax.semilogx(f_MHz, tc_n, color='#1f77b4', lw=1.6, label='TC-DG NEXT')
        ax.semilogx(f_MHz, tc_f, color='#d62728', lw=1.45, ls='--', label='TC-DG FEXT')
        ax.semilogx(f_MHz, lg_n, color='#7f7f7f', lw=1.1, ls=':', label='Legacy NEXT')
        ax.scatter(f_fk / 1e6, fk_n, color='#1f77b4', edgecolor='black', s=24, lw=0.6, zorder=5, marker='o', label='FEKO NEXT')
        ax.scatter(f_fk / 1e6, fk_f, color='#d62728', edgecolor='black', s=26, lw=0.6, zorder=5, marker='^', label='FEKO FEXT')
        ax.axvspan(300, 500, color='#fff2cc', alpha=0.55, zorder=0)
        sub500 = [r for r in e6_sum if r['case'] == c and r['mode'] == 'DM']
        en = np.mean([abs(float(r['tc_NEXT_dB'])) for r in sub500])
        ef = np.mean([abs(float(r['tc_FEXT_dB'])) for r in sub500])
        ax.text(0.03, 0.94, f'Mean |NEXT|: {en:.2f} dB\nMean |FEXT|: {ef:.2f} dB',
                transform=ax.transAxes, va='top', fontsize=6.7,
                bbox=dict(boxstyle='round,pad=0.25', fc='white', ec='#bbbbbb', alpha=0.92))
        ax.set(title=title, xlabel='Frequency (MHz)', ylabel='DM Crosstalk (dB)', xlim=(0.1, 550), ylim=(-120, -25))
        ax.set_title(title, fontweight='bold')
        ax.grid(True, which='both', ls='--', alpha=0.3)
    axes2[1, 0].legend(loc='lower right', fontsize=6.2, ncol=2, framealpha=0.92)
    fig2.tight_layout(pad=0.6)
    fig2.savefig(OUT / 'fig7_e6_currents_dm.pdf', bbox_inches='tight', dpi=300)
    plt.close(fig2)


# ==============================================================================
# E7 Mechanical Fabrication Drawing (Top View + Side Cross-Section + SMA Launch)
# ==============================================================================
def make_e7_drawing():
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(9.5, 6.2), gridspec_kw={'height_ratios': [1.65, 1.0]})

    # --- Top view: Al-CFRP coupon with replaceable fastener straps & 4 SMA launchers ---
    ax = ax1
    # Dielectric base fixture (FR4 / POM jig underneath, dashed outline)
    ax.add_patch(Rectangle((-8, -68), 256, 136, fc='#f7f7f7', ec='#999999', lw=0.8, ls='--'))
    # Al panel [0, 119]
    ax.add_patch(Rectangle((0, -60), 119, 120, fc='#d9e6f2', ec='#1f4e79', lw=1.3))
    # CFRP panel [121, 240]
    ax.add_patch(Rectangle((121, -60), 119, 120, fc='#d9d9d9', ec='#333333', lw=1.3, hatch='///'))
    # 2.0 mm air gap [119, 121]
    ax.add_patch(Rectangle((119, -60), 2, 120, fc='white', ec='#b30000', lw=0.9))

    # Replaceable M3 fastener bridge straps (edge2 + optional center1/asym3 tapped holes)
    for yf, active in [(-40, True), (40, True), (0, False), (10, False)]:
        col = '#2ca02c' if active else '#bbbbbb'
        ls = '-' if active else ':'
        ax.add_patch(Rectangle((113, yf - 2.5), 14, 5.0, fc=col, alpha=0.45 if active else 0.2, ec='#0b4f0b' if active else '#777777', lw=1.0, ls=ls, zorder=4))
        for xb in (115.5, 124.5):
            ax.add_patch(Circle((xb, yf), 1.6, fc='white', ec='black', lw=0.8, zorder=5))

    # Two parallel wire pairs (Cu enamel AWG18, d=1.1mm)
    for yw, col in [(-11.1, '#d62728'), (-8.9, '#d62728'), (8.9, '#1f77b4'), (11.1, '#1f77b4')]:
        ax.plot([20, 220], [yw, yw], color=col, lw=1.5, zorder=6)

    # PTFE / Rohacell foam spacers (eps_r ~ 1.05) at x=60, 180 mm
    for xs in (60, 180):
        ax.add_patch(Rectangle((xs - 2.5, -16), 5.0, 32, fc='#fff2cc', ec='#bf9000', lw=0.8, alpha=0.85, zorder=5))

    # 8 Bulkhead SMA vertical launchers (through-plate from bottom, 4-port VNA or 8-port sequential)
    for x0, lbl_s in [(20, 'Near End (x=20)'), (220, 'Far End (x=220)')]:
        for cy, col, ptag in [(-10, '#d62728', 'Agg'), (10, '#1f77b4', 'Vic')]:
            ax.add_patch(Rectangle((x0 - 3.2, cy - 3.2), 6.4, 6.4, fc='#ffd966', ec='#7f6000', lw=0.9, zorder=7))
            ax.add_patch(Circle((x0, cy), 1.1, fc='black', zorder=8))

    # Dimension lines
    def dim_h(x1, x2, y, text, above=True):
        ax.annotate('', xy=(x2, y), xytext=(x1, y), arrowprops=dict(arrowstyle='<->', color='black', lw=0.8))
        va = 'bottom' if above else 'top'
        dy = 1.8 if above else -1.8
        ax.text(0.5 * (x1 + x2), y + dy, text, ha='center', va=va, fontsize=7.6,
                bbox=dict(fc='white', ec='none', alpha=0.88, pad=0.8))

    dim_h(0, 240, 64, '240.0 ± 0.2 mm (Panel Total Length)', above=True)
    dim_h(0, 119, -65, '119.0 mm (6061-T6 Al)', above=False)
    dim_h(121, 240, -65, '119.0 mm (CFRP t = 1.3 mm)', above=False)
    dim_h(20, 220, 49, 'Active Wire Span Lw = 200.0 mm', above=True)
    ax.annotate('', xy=(245, 60), xytext=(245, -60), arrowprops=dict(arrowstyle='<->', color='black', lw=0.8))
    ax.text(248, 0, 'W = 120.0 mm', rotation=90, va='center', ha='left', fontsize=8.0)

    ax.annotate('2.0 ± 0.1 mm\nAir Seam', xy=(120, -24), xytext=(136, -34), fontsize=7.3, color='#b30000',
                arrowprops=dict(arrowstyle='->', color='#b30000', lw=0.9),
                bbox=dict(fc='white', ec='#b30000', lw=0.5, alpha=0.92, pad=1.4))
    ax.annotate('Bolted Al Strap (5×14×1.3 mm)\nM3 + Belleville Washer (4-wire Rc)', xy=(124.5, 40), xytext=(142, 32),
                fontsize=7.2, color='#0b4f0b', arrowprops=dict(arrowstyle='->', color='#0b4f0b', lw=0.9),
                bbox=dict(fc='white', ec='#2ca02c', lw=0.6, pad=1.8))
    ax.annotate('Rohacell 51HF\nFoam Supports\n($\\varepsilon_r \\approx 1.05$)', xy=(60, -16), xytext=(30, -45),
                fontsize=7.2, color='#7f6000', arrowprops=dict(arrowstyle='->', color='#7f6000', lw=0.9),
                bbox=dict(fc='white', ec='#bf9000', lw=0.6, pad=1.5))
    ax.annotate('SMA / 0402 50 $\\Omega$\nCenter-Tap Launch\n(4x Pairs)', xy=(20, 13.2), xytext=(-5, 36),
                fontsize=7.2, color='#1f4e79', arrowprops=dict(arrowstyle='->', color='#1f4e79', lw=0.9),
                bbox=dict(fc='white', ec='#1f4e79', lw=0.6, pad=1.5))

    ax.set_xlim(-14, 260)
    ax.set_ylim(-76, 76)
    ax.set_aspect('equal')
    ax.set_title('(a) E7 Physical VNA Test Coupon — Top Mechanical Layout (All Units in mm)', fontweight='bold', fontsize=9.8)
    ax.set_xlabel('$x$ (mm)'); ax.set_ylabel('$y$ (mm)')

    # --- Bottom view: Side cross-section along x at y = -10 mm (showing SMA launch & Kelvin Rc) ---
    ax = ax2
    # POM dielectric baseplate
    ax.add_patch(Rectangle((0, -10), 240, 8.7, fc='#f0f0f0', ec='#888888', lw=0.9))
    # Al & CFRP plates (z in [-1.3, 0])
    ax.add_patch(Rectangle((0, -1.3), 119, 1.3, fc='#d9e6f2', ec='#1f4e79', lw=1.1))
    ax.add_patch(Rectangle((121, -1.3), 119, 1.3, fc='#cccccc', ec='#333333', lw=1.1, hatch='///'))
    # Fastener strap on top at seam (dashed to show out-of-plane y=+/-40mm)
    ax.add_patch(Rectangle((113, 0.0), 14, 1.3, fc='#2ca02c', alpha=0.5, ec='#0b4f0b', lw=0.9, ls='--'))
    # Wire at z = +4.0 mm (r = 0.55 mm)
    ax.plot([20, 220], [4.0, 4.0], color='#d62728', lw=2.2)
    # Rohacell spacers
    for xs in (60, 180):
        ax.add_patch(Rectangle((xs - 2.5, 0.0), 5.0, 3.45, fc='#fff2cc', ec='#bf9000', lw=0.8))
    # Vertical ground pins & bottom-fed SMA connectors at x=20 and x=220
    for x0 in (20, 220):
        ax.plot([x0, x0], [0.0, 4.0], color='black', lw=1.4)
        ax.add_patch(Rectangle((x0 - 3.5, -18), 7.0, 16.7, fc='#ffd966', ec='#7f6000', lw=0.9))
        ax.text(x0, -14.5, 'SMA', ha='center', va='center', fontsize=7.0, fontweight='bold')
    # Kelvin 4-wire Rc probe arrows at seam
    ax.annotate('4-Wire Kelvin $R_c$ Probes\n(DC Milliohmmeter)', xy=(120, 1.4), xytext=(120, 10.0),
                ha='center', fontsize=7.5, color='#0b4f0b',
                arrowprops=dict(arrowstyle='->', color='#0b4f0b', lw=0.9),
                bbox=dict(fc='white', ec='#2ca02c', lw=0.6, pad=1.5))

    ax.annotate('', xy=(10, 4.0), xytext=(10, 0.0), arrowprops=dict(arrowstyle='<->', color='black', lw=0.8))
    ax.text(8, 2.0, '$h=4.0$ mm', ha='right', va='center', fontsize=7.8)
    ax.text(58, -6.0, 'POM / Delrin Non-Conductive Jig ($t=8.7$ mm, $\\varepsilon_r\\approx 3.7$, below ground plane)',
            ha='left', va='center', fontsize=7.3, color='#444444')
    ax.text(120, -15, 'Bottom-Fed Bulkhead SMA Launchers + 4-Port VNA (100 kHz – 500 MHz, SOLT Calibrated)',
            ha='center', va='center', fontsize=7.6, style='italic', color='#1f4e79')

    ax.set_xlim(-14, 254)
    ax.set_ylim(-21, 16)
    ax.set_title('(b) Side Cross-Section View (Not to Vertical Scale; Shows Bottom-Fed SMA Launch & Grounding)', fontweight='bold', fontsize=9.8)
    ax.set_xlabel('$x$ (mm)'); ax.set_ylabel('$z$ (mm)')

    fig.tight_layout(pad=0.7)
    fig.savefig(OUT / 'fig_e7_coupon_drawing.pdf', bbox_inches='tight')
    fig.savefig(ROOT / 'e7_coupon_drawing.png', dpi=260, bbox_inches='tight')
    shutil.copy(ROOT / 'e7_coupon_drawing.png', ART / 'e7_coupon_drawing.png')
    plt.close(fig)


if __name__ == '__main__':
    make_fig1()
    make_fig2()
    make_fig3()
    make_fig4()
    make_fig5()
    make_fig6_fig7()
    make_e7_drawing()
    print('ALL 7 IEEE VECTOR PDFS + E7 MECHANICAL DRAWING EXPORTED SUCCESSFULLY')
