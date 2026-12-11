"""Export all 7 IEEE T-EMC publication-grade vector PDF figures (TrueType fonttype 42)
strictly from the 158-solve t_g = 1.5 mm, 6061-T6 Aluminum (24 MS/m) dataset.

All titles, legends, and annotations use clean academic IEEE T-EMC terminology
(no internal script keys such as Legacy_DG, AC_edge2, M1/M2, or E0-E6).
Also computes and saves metrics_1p5mm_al6061.json for exact manuscript synchronization.
"""
import csv
import json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LogNorm
from matplotlib.patches import FancyBboxPatch, Rectangle, FancyArrowPatch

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
    'axes.titlesize': 9.0,
    'axes.labelsize': 8.5,
    'legend.fontsize': 7.2,
    'xtick.labelsize': 7.8,
    'ytick.labelsize': 7.8,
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


def make_fig1():
    fig = plt.figure(figsize=(7.16, 4.45), constrained_layout=True)
    gs = fig.add_gridspec(2, 2, height_ratios=[1.02, 1.10], width_ratios=[1.05, 1.0])
    ax1 = fig.add_subplot(gs[0, 0])
    ax2 = fig.add_subplot(gs[0, 1])
    ax3 = fig.add_subplot(gs[1, :])

    # --- (a) Physical Metal-CFRP Seam Benchmark ---
    ax = ax1
    ax.add_patch(Rectangle((0, -60), 119, 120, fc='#d9e6f2', ec='#2c5985', lw=1.0))
    ax.add_patch(Rectangle((121, -60), 119, 120, fc='#e0e0e0', ec='#404040', lw=1.0, hatch='///'))
    ax.add_patch(Rectangle((119, -60), 2, 120, fc='white', ec='#b30000', lw=0.7, ls='--'))
    for yf in (-42.5, 37.5):
        ax.add_patch(Rectangle((118.0, yf), 4.0, 5.0, fc='#2ca02c', ec='#0b4f0b', lw=0.85, zorder=5))
    for yw, col in [(-12.0, '#d62728'), (-8.0, '#d62728'), (8.0, '#1f77b4'), (12.0, '#1f77b4')]:
        ax.plot([20, 220], [yw, yw], color=col, lw=1.25, zorder=6)
    for x0 in (20, 220):
        for cy, col in [(-10, '#d62728'), (10, '#1f77b4')]:
            ax.plot([x0, x0], [cy - 2.0, cy + 2.0], color=col, lw=1.3, zorder=6)
            ax.scatter([x0], [cy], s=16, c='gold', edgecolors='black', lw=0.55, zorder=7)

    arr_kw = dict(arrowstyle='-|>', mutation_scale=7.5, lw=1.05, color='#d95f02', zorder=7)
    ax.annotate('', xy=(114, -10), xytext=(52, -10), arrowprops=arr_kw)
    ax.annotate('', xy=(115, -39), xytext=(115, -13), arrowprops=arr_kw)
    ax.annotate('', xy=(126, -40), xytext=(114, -40), arrowprops=arr_kw)
    ax.annotate('', xy=(125, -13), xytext=(125, -39), arrowprops=arr_kw)
    ax.annotate('', xy=(188, -10), xytext=(127, -10), arrowprops=arr_kw)

    ax.text(56, 46, '6061-T6 Al\n($\\sigma_L=24$ MS/m)', ha='center', va='center', fontsize=6.6,
            bbox=dict(fc='white', ec='none', alpha=0.86, pad=1.0))
    ax.text(182, 46, 'CFRP Panel\n($\\sigma_{Rx},\\sigma_{Ry}$)', ha='center', va='center', fontsize=6.6,
            bbox=dict(fc='white', ec='none', alpha=0.86, pad=1.0))
    ax.text(64, -24, 'Aggressor ($y=-10$ mm)', color='#a50f15', fontsize=6.2, ha='center')
    ax.text(64, 21, 'Victim ($y=+10$ mm)', color='#08519c', fontsize=6.2, ha='center')
    ax.annotate('Fasteners ($w_f=5$ mm,\n$Z_c=R_c+j\\omega L_c$)', xy=(122.0, 40), xytext=(136, 17),
                fontsize=5.9, color='#0b4f0b', ha='left',
                arrowprops=dict(arrowstyle='->', color='#0b4f0b', lw=0.75),
                bbox=dict(fc='white', ec='#2ca02c', lw=0.5, alpha=0.92, pad=1.0))
    ax.annotate('2 mm gap', xy=(120, -52), xytext=(142, -55), fontsize=6.0, color='#b30000',
                arrowprops=dict(arrowstyle='->', color='#b30000', lw=0.75))
    ax.text(120, -29, '2D Detour\n($J_y,\\mathbf{L}_y$)', fontsize=6.0, color='#a63603', ha='center',
            bbox=dict(fc='white', ec='none', alpha=0.86, pad=0.7))
    ax.set_xlim(-6, 246); ax.set_ylim(-68, 68)
    ax.set_xlabel('$x$ (mm), $L_{\\mathrm{tot}}=240$ mm ($h=4$, $t_g=1.5$ mm)', fontsize=7.5)
    ax.set_ylabel('$y$ (mm), $W=120$ mm', fontsize=7.5)
    ax.set_title('(a) Physical Metal–CFRP Fastener Seam', fontweight='bold', fontsize=8.4)

    # --- (b) Conventional Seg-DG Circuit (Rotgerink 2021) ---
    ax = ax2
    ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis('off')
    ax.set_title('(b) Conventional Seg-DG Circuit ($\\Delta\\mathbf{Y}_\\perp = \\mathbf{0}$)', fontweight='bold', fontsize=8.4)

    # Overhead wires
    ax.plot([1.0, 9.0], [9.0, 9.0], color='#d62728', lw=1.45)
    ax.text(5.0, 9.45, 'Overhead Cylindrical Wires ($r_w$, $\\mathbf{L}_{\\mathrm{DG}},\\mathbf{C}_{\\mathrm{DG}}$)',
            ha='center', fontsize=6.4, color='#a50f15')
    for x0 in (3.0, 7.0):
        ax.annotate('', xy=(x0, 7.55), xytext=(x0, 8.85),
                    arrowprops=dict(arrowstyle='<->', color='#777777', lw=0.7, ls='--'))

    ys_b = [2.4, 4.9, 7.2]
    # End floating star ties Y_g at x=0 and x=L_tot
    for x_end, lbl_x in [(0.95, '$x=0$'), (9.05, '$x=L_{\\mathrm{tot}}$')]:
        ax.plot([x_end, x_end], [ys_b[0], ys_b[-1]], color='#636363', lw=1.2, ls='-.')
        for yy in ys_b:
            ax.scatter([x_end], [yy], s=14, c='#525252', zorder=6)
        ax.text(x_end, 1.35, f'End $\\mathbf{{Y}}_g$\n{lbl_x}', ha='center', va='top', fontsize=5.8, color='#444444')

    # Isolated 1D cylinder MTL spans + open seam gaps
    for idx_y, yy in enumerate(ys_b):
        # Left panel span
        ax.plot([0.95, 4.45], [yy, yy], color='#1f77b4', lw=1.35)
        ax.add_patch(FancyBboxPatch((1.95, yy - 0.36), 1.55, 0.72, boxstyle='round,pad=0.04',
                                    fc='#deebf7', ec='#1f77b4', lw=0.75, zorder=4))
        ax.text(2.725, yy, '1D MTL ($z_{\\mathrm{cyl}}$)', ha='center', va='center', fontsize=5.4, color='#08306b', zorder=5)
        # Right panel span
        ax.plot([5.55, 9.05], [yy, yy], color='#1f77b4', lw=1.35)
        ax.add_patch(FancyBboxPatch((6.50, yy - 0.36), 1.55, 0.72, boxstyle='round,pad=0.04',
                                    fc='#deebf7', ec='#1f77b4', lw=0.75, zorder=4))
        ax.text(7.275, yy, '1D MTL ($z_{\\mathrm{cyl}}$)', ha='center', va='center', fontsize=5.4, color='#08306b', zorder=5)
        # Seam region
        if idx_y == 2:
            ax.plot([4.45, 5.55], [yy, yy], color='#2ca02c', lw=1.5)
            ax.add_patch(FancyBboxPatch((4.52, yy - 0.33), 0.96, 0.66, boxstyle='round,pad=0.03',
                                        fc='#d9f0d3', ec='#0b4f0b', lw=0.75, zorder=4))
            ax.text(5.0, yy, 'Fastener', ha='center', va='center', fontsize=5.3, color='#0b4f0b', zorder=5)
        else:
            ax.add_patch(Rectangle((4.55, yy - 0.34), 0.90, 0.68, fc='#fff5f5', ec='#cb181d', lw=0.8, ls='--', zorder=4))
            ax.text(5.0, yy, 'OPEN', ha='center', va='center', fontsize=5.6, color='#cb181d', fontweight='bold', zorder=5)
            ax.scatter([4.45, 5.55], [yy, yy], s=14, fc='white', ec='#cb181d', lw=0.8, zorder=6)

    ax.text(5.0, 3.65, 'No interior transverse paths\n(currents trapped to far ends)',
            ha='center', va='center', fontsize=6.0, color='#a50f15', style='italic',
            bbox=dict(fc='#fff5f5', ec='#fcae91', lw=0.6, pad=1.6))
    ax.text(5.0, 0.35, 'Buried cylinders ($d_g=t_g$, $\\sigma_{gd}=4\\sigma_g/\\pi$); end-only star ties',
            ha='center', fontsize=5.9, color='#333333')

    # --- (c) Proposed TC-DG-MTL Circuit & 4-Stage Transverse Evolution ---
    ax = ax3
    ax.set_xlim(0, 20); ax.set_ylim(0, 8.8); ax.axis('off')
    ax.set_title('(c) Proposed TC-DG-MTL Circuit: Coplanar Flat-Strip MTL + Orthogonal Transverse Network ($\\Delta\\mathbf{Y}_\\perp = \\mathbf{A}_y^T\\mathbf{Z}_y^{-1}\\mathbf{A}_y$)',
                 fontweight='bold', fontsize=8.4)

    # Overhead cylindrical wires
    ax.plot([1.2, 18.8], [8.05, 8.05], color='#d62728', lw=1.55)
    ax.text(10.0, 8.42, 'Overhead Cylindrical Wires ($r_w$) Coupled via Exact Coplanar Flat-Strip GMD ($\\mathbf{L}_x, \\mathbf{C}_x$)',
            ha='center', fontsize=6.8, color='#a50f15')
    for x0 in (4.5, 10.0, 15.5):
        ax.annotate('', xy=(x0, 6.82), xytext=(x0, 7.92),
                    arrowprops=dict(arrowstyle='<->', color='#666666', lw=0.7, ls='--'))

    xs_c = [2.2, 7.4, 12.6, 17.8]
    ys_c = [2.25, 4.45, 6.65]
    strip_lbls = ['$k-1$', '$k$', '$k+1$']

    # Blue longitudinal flat-strip MTL spans
    for iy, yy in enumerate(ys_c):
        ax.text(1.15, yy, f'Strip\n{strip_lbls[iy]}', ha='center', va='center', fontsize=6.2, color='#08306b')
        for seg_i, (xL, xR) in enumerate([(xs_c[0], xs_c[1]), (xs_c[1], xs_c[2]), (xs_c[2], xs_c[3])]):
            bx = 0.5 * (xL + xR)
            if seg_i == 1 and iy < 2:
                # Open seam gap on unbridged strips
                ax.add_patch(Rectangle((bx - 1.05, yy - 0.34), 2.10, 0.68, fc='#fff5f5', ec='#cb181d', lw=0.85, ls='--', zorder=4))
                ax.text(bx, yy, 'Open Seam Gap ($g$)', ha='center', va='center', fontsize=5.8, color='#cb181d', zorder=5)
            elif seg_i == 1 and iy == 2:
                # Bridged fastener span with complex contact impedance Z_c
                ax.plot([xL, xR], [yy, yy], color='#2ca02c', lw=1.7)
                ax.add_patch(FancyBboxPatch((bx - 1.55, yy - 0.36), 3.10, 0.72, boxstyle='round,pad=0.05',
                                            fc='#d9f0d3', ec='#0b4f0b', lw=0.9, zorder=4))
                ax.text(bx, yy, 'Fastener Bridge + $Z_c(\\omega)$', ha='center', va='center', fontsize=6.0, color='#0b4f0b', fontweight='bold', zorder=5)
            else:
                ax.plot([xL, xR], [yy, yy], color='#1f77b4', lw=1.6)
                ax.add_patch(FancyBboxPatch((bx - 1.25, yy - 0.34), 2.50, 0.68, boxstyle='round,pad=0.05',
                                            fc='#deebf7', ec='#1f77b4', lw=0.85, zorder=4))
                reg = 'Al ($Z_{s,Lx}$)' if seg_i == 0 else 'CFRP ($Z_{s,Rx}$)'
                ax.text(bx, yy, f'$\\mathbf{{Y}}_{{\\mathrm{{span}}}}$: {reg}', ha='center', va='center', fontsize=5.8, color='#08306b', zorder=5)

    # Green transverse branches (Z_perp,int + jw L_y,pp) at every cross-section x_m
    for xm in xs_c:
        for k in range(2):
            y1, y2 = ys_c[k], ys_c[k + 1]
            yc = 0.5 * (y1 + y2)
            ax.plot([xm, xm], [y1, y2], color='#1b7837', lw=1.55, zorder=3)
            ax.add_patch(FancyBboxPatch((xm - 0.92, yc - 0.36), 1.84, 0.72, boxstyle='round,pad=0.04',
                                        fc='#e5f5e0', ec='#1b7837', lw=0.85, zorder=4))
            ax.text(xm, yc, '$Z_{\\perp,\\mathrm{int}}+j\\omega L_{y,pp}$', ha='center', va='center', fontsize=5.5, color='#00441b', zorder=5)
        for yy in ys_c:
            ax.scatter([xm], [yy], s=20, c='black', zorder=6)

    # Purple mutual partial inductance coupling arcs M_{pq} = L_{y,pq}
    # 1. Same-bank parallel coupling (x_{m-1} <-> x_{sL})
    ax.add_patch(FancyArrowPatch((3.15, 3.45), (6.45, 3.45), connectionstyle='arc3,rad=-0.22',
                                 arrowstyle='<->', mutation_scale=8, lw=1.05, ls='--', color='#756bb1', zorder=6))
    ax.text(4.80, 3.05, 'Same-bank $M_{pq}>0$', ha='center', fontsize=5.7, color='#54278f', fontweight='bold',
            bbox=dict(fc='white', ec='none', alpha=0.85, pad=0.4))

    # 2. Opposite-bank antiparallel coupling across narrow 2-mm gap (x_{sL} <-> x_{sR})
    ax.add_patch(FancyArrowPatch((8.35, 5.45), (11.65, 5.45), connectionstyle='arc3,rad=0.22',
                                 arrowstyle='<->', mutation_scale=8, lw=1.15, ls='-', color='#756bb1', zorder=6))
    ax.text(10.0, 5.82, 'Antiparallel $M_{pq}$ (full $\\mathbf{L}_y$)',
            ha='center', fontsize=5.7, color='#54278f', fontweight='bold',
            bbox=dict(fc='white', ec='none', alpha=0.88, pad=0.4))

    # 3. Cross-strip vertical mutual coupling on right bank
    ax.add_patch(FancyArrowPatch((13.55, 3.35), (13.55, 5.55), connectionstyle='arc3,rad=0.35',
                                 arrowstyle='<->', mutation_scale=7.5, lw=0.95, ls='--', color='#756bb1', zorder=6))
    ax.text(15.25, 3.35, '$L_{y,pq}$ ($p\\neq q$)', ha='center', fontsize=5.8, color='#54278f')

    # Station labels
    for xm, lbl in zip(xs_c, ['$x_{m-1}$', '$x_{sL}$ (Al bank)', '$x_{sR}$ (CFRP bank)', '$x_{m+1}$']):
        ax.text(xm, 1.62, lbl, ha='center', fontsize=6.4, fontweight='bold' if 'bank' in lbl else 'normal')

    # Bottom 4-stage ablation / evolution callout bar (links directly to Section II-C & Section IV!)
    ax.add_patch(FancyBboxPatch((0.55, 0.15), 18.9, 1.05, boxstyle='round,pad=0.06',
                                fc='#f7f7f7', ec='#999999', lw=0.75, zorder=2))
    stages = [
        (2.85, '(a) Seg-DG', '$\\Delta\\mathbf{Y}_\\perp = \\mathbf{0}$', '#cb181d'),
        (7.55, '(b) +Sheet KCL', '$\\mathbf{Z}_y = \\mathbf{Z}_{\\perp,\\mathrm{int}}$', '#1b7837'),
        (12.35, '(c) +Self-Ind.', '$+j\\omega\\,\\mathrm{diag}(\\mathbf{L}_y)$', '#2b8cbe'),
        (17.15, '(d) Full TC-DG-MTL', '$\\mathbf{Z}_y = \\mathbf{Z}_{\\perp,\\mathrm{int}} + j\\omega\\mathbf{L}_y$', '#54278f'),
    ]
    for sx, t1, t2, col in stages:
        ax.text(sx, 0.85, t1, ha='center', va='center', fontsize=6.3, fontweight='bold', color=col, zorder=3)
        ax.text(sx, 0.42, t2, ha='center', va='center', fontsize=5.9, color='#222222', zorder=3)
    for ax_x in (5.15, 9.90, 14.65):
        ax.annotate('', xy=(ax_x + 0.55, 0.65), xytext=(ax_x - 0.35, 0.65),
                    arrowprops=dict(arrowstyle='-|>', color='#555555', lw=1.0, mutation_scale=8))

    fig.savefig(OUT / 'fig1_geometry_architecture.pdf', bbox_inches='tight')
    plt.close(fig)


def make_fig3():
    cur = np.load(DATA / 'dg_1p5mm_current_maps.npz')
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

    plot_cur(axes[0, 0], 'AC_continuous_100M', '(a) Unbroken Al–CFRP Reference', None)
    im1 = plot_cur(axes[0, 1], 'AC_edge2_100M', '(b) Case S1: Edge-Bonded Seam', [(-42.5, -37.5), (37.5, 42.5)])
    plot_cur(axes[1, 0], 'AC_asym3_100M', '(c) Case S3: Asymmetric 3-Fastener Seam', [(-47.5, -42.5), (7.5, 12.5), (42.5, 47.5)])
    plot_cur(axes[1, 1], 'AC_edge2_leg_100M', '(d) Seg-DG Failure ($J_y = 0$)', [(-42.5, -37.5), (37.5, 42.5)])

    for ax in axes[1, :]:
        ax.set_xlabel('$x$ (mm)')
    for ax in axes[:, 0]:
        ax.set_ylabel('$y$ (mm)')
    axes[0, 0].legend(loc='lower right', fontsize=6.5, facecolor='#111111', labelcolor='white', framealpha=0.78)
    cbar = fig.colorbar(im1, ax=axes, shrink=0.90, pad=0.015)
    cbar.set_label('Plate Return Current $|\\mathbf{J}_s|$ (A/m)')
    fig.savefig(OUT / 'fig3_return_current_2d.pdf', bbox_inches='tight', dpi=300)
    plt.close(fig)


def main():
    make_fig1()
    make_fig3()

    feko_raw = load_csv('feko_1p5mm_responses.csv')
    feko = {}
    feko_m2 = {}
    for r in feko_raw:
        key = (r['case'], r['mode'], float(r['f_Hz']))
        if r['level'] == 'M2':
            feko_m2[key] = r
        else:
            feko[key] = r

    dg_fig2 = {(r['method'], r['case'], r['mode'], float(r['f_Hz'])): r for r in load_csv('dg_1p5mm_fig2_responses.csv')}
    dg_nu   = {(r['case'], r['mode'], float(r['f_Hz'])): r for r in load_csv('dg_1p5mm_nonunif_responses.csv')}
    dg_hold = {(r['method'], r['case'], r['mode'], float(r['f_Hz'])): r for r in load_csv('dg_1p5mm_holdout_responses.csv')}
    dg_e6   = {(r['method'], r['case'], r['mode'], float(r['f_Hz'])): r for r in load_csv('dg_1p5mm_e6_responses.csv')}
    aniso   = load_csv('dg_1p5mm_anisotropy_zc_sweep.csv')

    metrics = {}

    # 0. M1 vs M2 Convergence Check
    m2_conv = {}
    for f in (10e6, 100e6):
        for mode, sfx in (('CM', '_c'), ('DM', '_d')):
            dd, dp = err_db_deg(z(feko[('AC_edge2', mode, f)], 'NEXT' + sfx), z(feko_m2[('AC_edge2', mode, f)], 'NEXT' + sfx))
            m2_conv[f'{mode}_{int(f/1e6)}M'] = dict(dB=round(float(dd), 3), deg=round(float(dp), 3))
    metrics['m1_vs_m2_conv'] = m2_conv

    # 1. Fig 2 Ablation Metrics (Case S1 & Case S2, 1-300 MHz, 10 pts each = 20 pts)
    for mode, sfx in (('CM', '_c'), ('DM', '_d')):
        for mname in ('Legacy_DG', 'TC_DG_noLy', 'TC_DG_MTL'):
            en, ef, ep = [], [], []
            for c in ('AC_edge2', 'AC_center1'):
                fl = sorted(k[2] for k in feko if k[0] == c and k[1] == mode and 1e6 - 1 <= k[2] <= 300.1e6)
                for f in fl:
                    rf = feko[(c, mode, f)]
                    rm = dg_fig2[(mname, c, mode, f)]
                    dn, pn = err_db_deg(z(rm, 'NEXT' + sfx), z(rf, 'NEXT' + sfx))
                    df, pf = err_db_deg(z(rm, 'FEXT' + sfx), z(rf, 'FEXT' + sfx))
                    en.append(abs(dn)); ef.append(abs(df)); ep.append(0.5 * (abs(pn) + abs(pf)))
            metrics[f'fig2_{mode}_{mname}'] = dict(
                n_pts=len(en), mean_N=round(float(np.mean(en)), 2), mean_F=round(float(np.mean(ef)), 2),
                max_dB=round(float(max(max(en), max(ef))), 2), phase=round(float(np.mean(ep)), 1),
            )

    # 2. Non-Uniform 64-strip vs Uniform 48-strip Refinement (All 4 seam cases + Case S2)
    for subset, clist in [('AllSeams', ('AA_edge2', 'CC_edge2', 'AC_edge2', 'AC_center1')), ('CaseS2', ('AC_center1',))]:
        for mode, sfx in (('CM', '_c'), ('DM', '_d')):
            for gname in ('Unif48', 'NonUnif64'):
                en, ef, ep = [], [], []
                for c in clist:
                    fl = sorted(k[2] for k in feko if k[0] == c and k[1] == mode and 1e6 - 1 <= k[2] <= 300.1e6)
                    for f in fl:
                        rf = feko[(c, mode, f)]
                        rm = dg_fig2[('TC_DG_MTL', c, mode, f)] if gname == 'Unif48' else dg_nu[(c, mode, f)]
                        dn, pn = err_db_deg(z(rm, 'NEXT' + sfx), z(rf, 'NEXT' + sfx))
                        df, pf = err_db_deg(z(rm, 'FEXT' + sfx), z(rf, 'FEXT' + sfx))
                        en.append(abs(dn)); ef.append(abs(df)); ep.append(0.5 * (abs(pn) + abs(pf)))
                metrics[f'refine_{subset}_{mode}_{gname}'] = dict(
                    n_pts=len(en), mean_N=round(float(np.mean(en)), 2), mean_F=round(float(np.mean(ef)), 2),
                    max_dB=round(float(max(max(en), max(ef))), 2), phase=round(float(np.mean(ep)), 1),
                )

    # 3. 7 Blind Holdouts (60 unseen FEKO solves)
    hold_cases = ['AC_edge2_Rc50m', 'AC_edge2_Rc500m', 'AC_asym3', 'AC_edge2_h8mm', 'AC_edge2_R200', 'AC_edge2_sig2k', 'AC_edge2_sig40k']
    hold_rows = []
    for c in hold_cases:
        for mode, sfx in (('CM', '_c'), ('DM', '_d')):
            fl = sorted(k[2] for k in feko if k[0] == c and k[1] == mode)
            for f in fl:
                rf = feko[(c, mode, f)]
                rt = dg_hold[('TC_DG_MTL', c, mode, f)]
                rl = dg_hold[('Legacy_DG', c, mode, f)]
                tn, tpn = err_db_deg(z(rt, 'NEXT' + sfx), z(rf, 'NEXT' + sfx))
                tf, tpf = err_db_deg(z(rt, 'FEXT' + sfx), z(rf, 'FEXT' + sfx))
                ln, _ = err_db_deg(z(rl, 'NEXT' + sfx), z(rf, 'NEXT' + sfx))
                lf, _ = err_db_deg(z(rl, 'FEXT' + sfx), z(rf, 'FEXT' + sfx))
                hold_rows.append(dict(case=c, mode=mode, f=f, tc_N=tn, tc_F=tf, tc_p=0.5*(abs(tpn)+abs(tpf)), leg_N=ln, leg_F=lf))
        cm_r = [r for r in hold_rows if r['case'] == c and r['mode'] == 'CM']
        dm_r = [r for r in hold_rows if r['case'] == c and r['mode'] == 'DM']
        metrics[f'holdout_{c}'] = dict(
            n_pts=len(cm_r),
            leg_cm_max=round(float(max(max(abs(r['leg_N']), abs(r['leg_F'])) for r in cm_r)), 2),
            tc_cm_mean=round(float(np.mean([0.5*(abs(r['tc_N'])+abs(r['tc_F'])) for r in cm_r])), 2),
            tc_cm_max=round(float(max(max(abs(r['tc_N']), abs(r['tc_F'])) for r in cm_r)), 2),
            tc_dm_mean=round(float(np.mean([0.5*(abs(r['tc_N'])+abs(r['tc_F'])) for r in dm_r])), 2),
            tc_dm_max=round(float(max(max(abs(r['tc_N']), abs(r['tc_F'])) for r in dm_r)), 2),
        )
    for mode in ('CM', 'DM'):
        sub = [r for r in hold_rows if r['mode'] == mode]
        metrics[f'holdout_ALL_{mode}'] = dict(
            n_pts=len(sub),
            leg_N=round(float(np.mean([abs(r['leg_N']) for r in sub])), 2),
            leg_F=round(float(np.mean([abs(r['leg_F']) for r in sub])), 2),
            leg_max=round(float(max(max(abs(r['leg_N']), abs(r['leg_F'])) for r in sub)), 2),
            tc_N=round(float(np.mean([abs(r['tc_N']) for r in sub])), 2),
            tc_F=round(float(np.mean([abs(r['tc_F']) for r in sub])), 2),
            tc_max=round(float(max(max(abs(r['tc_N']), abs(r['tc_F'])) for r in sub)), 2),
            tc_deg=round(float(np.mean([r['tc_p'] for r in sub])), 1),
        )

    # 4. Broadband & Multi-Seam (60 FEKO solves, 15 per topology)
    e6_cases = ['AC_edge2', 'AC_shift70_edge2', 'ACA_double_edge2', 'ACA_double_stagger']
    e6_rows = []
    for c in e6_cases:
        for mode, sfx in (('CM', '_c'), ('DM', '_d')):
            fl = sorted(k[2] for k in feko if k[0] == c and k[1] == mode)
            for f in fl:
                rf = feko[(c, mode, f)]
                rt = dg_e6[('TC_DG_MTL', c, mode, f)]
                rl = dg_e6[('Legacy_DG', c, mode, f)]
                tn, tpn = err_db_deg(z(rt, 'NEXT' + sfx), z(rf, 'NEXT' + sfx))
                tf, tpf = err_db_deg(z(rt, 'FEXT' + sfx), z(rf, 'FEXT' + sfx))
                ln, _ = err_db_deg(z(rl, 'NEXT' + sfx), z(rf, 'NEXT' + sfx))
                lf, _ = err_db_deg(z(rl, 'FEXT' + sfx), z(rf, 'FEXT' + sfx))
                e6_rows.append(dict(case=c, mode=mode, f=f, tc_N=tn, tc_F=tf, tc_p=0.5*(abs(tpn)+abs(tpf)), leg_N=ln, leg_F=lf))
    for band, fmax in (('le300', 300.1e6), ('le500', 500.1e6)):
        for sub_name, cs in (('All4', e6_cases), ('New3', e6_cases[1:])):
            for mode in ('CM', 'DM'):
                sub = [r for r in e6_rows if r['case'] in cs and r['mode'] == mode and r['f'] <= fmax]
                metrics[f'e6_{band}_{sub_name}_{mode}'] = dict(
                    n_pts=len(sub),
                    leg_N=round(float(np.mean([abs(r['leg_N']) for r in sub])), 2),
                    leg_F=round(float(np.mean([abs(r['leg_F']) for r in sub])), 2),
                    leg_max=round(float(max(max(abs(r['leg_N']), abs(r['leg_F'])) for r in sub)), 2),
                    tc_N=round(float(np.mean([abs(r['tc_N']) for r in sub])), 2),
                    tc_F=round(float(np.mean([abs(r['tc_F']) for r in sub])), 2),
                    tc_max=round(float(max(max(abs(r['tc_N']), abs(r['tc_F'])) for r in sub)), 2),
                    tc_deg=round(float(np.mean([r['tc_p'] for r in sub])), 1),
                )

    # 5. Anisotropy crossover & Zc regime metrics
    f_an = sorted({float(r['f_Hz']) for r in aniso})
    def gan(lbl, mode, f):
        return [r for r in aniso if r['label'] == lbl and r['mode'] == mode and float(r['f_Hz']) == f][0]
    ud0  = np.array([dB(z(gan('UD_0deg', 'CM', f), 'NEXT_c')) for f in f_an])
    ud90 = np.array([dB(z(gan('UD_90deg', 'CM', f), 'NEXT_c')) for f in f_an])
    diff_ud = ud0 - ud90
    cross_idx = int(np.where(diff_ud > 0)[0][0])
    f_cross_MHz = 0.5 * (f_an[cross_idx - 1] + f_an[cross_idx]) / 1e6
    metrics['anisotropy'] = dict(
        crossover_MHz=round(float(f_cross_MHz), 2),
        max_ud90_over_ud0_dB=round(float(np.max(ud90 - ud0)), 2),
        max_ud0_over_ud90_dB=round(float(np.max(ud0 - ud90)), 2),
        f_max_ud0_MHz=round(float(f_an[int(np.argmax(ud0 - ud90))] / 1e6), 1),
    )
    rc0_100k = dB(z(gan('Rc_0mOhm', 'CM', f_an[0]), 'NEXT_c'))
    rc500_100k = dB(z(gan('Rc_500mOhm', 'CM', f_an[0]), 'NEXT_c'))
    zc_diff_hf = [dB(z(gan('Zc_500m_2nH', 'CM', f), 'NEXT_c')) - dB(z(gan('Rc_500mOhm', 'CM', f), 'NEXT_c')) for f in f_an if 30e6 <= f <= 300e6]
    metrics['zc_regimes'] = dict(
        rc500_lift_100kHz_dB=round(float(rc500_100k - rc0_100k), 2),
        lc2nH_lift_30_300MHz_min_dB=round(float(min(zc_diff_hf)), 2),
        lc2nH_lift_30_300MHz_max_dB=round(float(max(zc_diff_hf)), 2),
    )

    # Seam lift vs continuous (AC_edge2 & AC_center1 over 10-300 MHz)
    fl_10_300 = sorted(k[2] for k in feko if k[0] == 'AC_edge2' and k[1] == 'CM' and 10e6 - 1 <= k[2] <= 300.1e6)
    e2_lifts = [dB(z(feko[('AC_edge2', 'CM', f)], 'NEXT_c')) - dB(z(feko[('AC_continuous', 'CM', f)], 'NEXT_c')) for f in fl_10_300]
    c1_lifts = [dB(z(feko[('AC_center1', 'CM', f)], 'NEXT_c')) - dB(z(feko[('AC_continuous', 'CM', f)], 'NEXT_c')) for f in fl_10_300]
    metrics['seam_cm_lift_10_300MHz'] = dict(
        edge2_min_dB=round(float(min(e2_lifts)), 2), edge2_max_dB=round(float(max(e2_lifts)), 2),
        center1_min_dB=round(float(min(c1_lifts)), 2), center1_max_dB=round(float(max(c1_lifts)), 2),
    )

    (DATA / 'metrics_1p5mm_al6061.json').write_text(json.dumps(metrics, indent=2), encoding='utf-8')
    print('SAVED metrics_1p5mm_al6061.json:')
    print(json.dumps(metrics, indent=2))

    # ==========================================================================
    # FIG 2: Seam Ablation (Clean IEEE Academic Labels)
    # ==========================================================================
    fig, axes = plt.subplots(2, 2, figsize=(7.16, 4.9), sharex=True)
    panels = [
        (axes[0, 0], 'AC_edge2',   'CM', 'NEXT_c', '(a) Case S1 (Edge-Bonded): CM NEXT'),
        (axes[0, 1], 'AC_center1', 'CM', 'NEXT_c', '(b) Case S2 (Center-Bonded): CM NEXT'),
        (axes[1, 0], 'AC_edge2',   'DM', 'NEXT_d', '(c) Case S1 (Edge-Bonded): DM NEXT'),
        (axes[1, 1], 'AC_center1', 'DM', 'NEXT_d', '(d) Case S2 (Center-Bonded): DM NEXT'),
    ]
    for ax, c, mode, key, title in panels:
        f_dg = np.array(sorted(k[3] for k in dg_fig2 if k[0] == 'TC_DG_MTL' and k[1] == c and k[2] == mode and k[3] >= 1e6 - 1))
        f_fk = np.array(sorted(k[2] for k in feko if k[0] == c and k[1] == mode and 1e6 - 1 <= k[2] <= 300.1e6))
        f_fc = np.array(sorted(k[2] for k in feko if k[0] == 'AC_continuous' and k[1] == mode and 1e6 - 1 <= k[2] <= 300.1e6))

        ax.semilogx(f_dg / 1e6, [dB(z(dg_fig2[('TC_DG_MTL', 'AC_continuous', mode, f)], key)) for f in f_dg],
                    'k:', lw=1.0, alpha=0.65, label='Unbroken ref. (TC-DG / FEKO)')
        ax.semilogx(f_fc / 1e6, [dB(z(feko[('AC_continuous', mode, f)], key)) for f in f_fc],
                    'k.', ms=4.0, alpha=0.65, ls='none')
        ax.semilogx(f_dg / 1e6, [dB(z(dg_fig2[('Legacy_DG', c, mode, f)], key)) for f in f_dg],
                    'r--', lw=1.35, label='Seg-DG (no transverse)')
        ax.semilogx(f_dg / 1e6, [dB(z(dg_fig2[('TC_DG_noLy', c, mode, f)], key)) for f in f_dg],
                    'm-.', lw=1.35, label='TC-DG (no $\\mathbf{L}_y$)')
        ax.semilogx(f_dg / 1e6, [dB(z(dg_fig2[('TC_DG_MTL', c, mode, f)], key)) for f in f_dg],
                    color='#1b9e77', lw=1.8, label='TC-DG-MTL (proposed)')
        ax.semilogx(f_fk / 1e6, [dB(z(feko[(c, mode, f)], key)) for f in f_fk],
                    'ko', ms=4.4, mfc='white', mew=1.25, ls='none', zorder=6, label='FEKO MoM (baseline mesh)')
        if c == 'AC_edge2':
            ax.semilogx([10, 100], [dB(z(feko_m2[('AC_edge2', mode, f)], key)) for f in (10e6, 100e6)],
                        'ks', ms=6.8, mfc='none', mew=1.2, ls='none', zorder=7, label='FEKO MoM (refined mesh)')
        ax.set_title(title, fontweight='bold')
        ax.grid(True, which='both', ls='--', alpha=0.3)
        ax.set_ylabel('|NEXT| (dB)')
        ax.set_xlim(0.85, 340)

    axes[1, 0].set_xlabel('Frequency (MHz)')
    axes[1, 1].set_xlabel('Frequency (MHz)')
    handles, labels = axes[0, 0].get_legend_handles_labels()
    fig.legend(handles, labels, loc='lower center', ncol=3, frameon=True, bbox_to_anchor=(0.5, -0.02))
    fig.tight_layout(rect=[0, 0.08, 1, 1])
    fig.savefig(OUT / 'fig2_seam_ablation.pdf', bbox_inches='tight')
    plt.close(fig)

    # ==========================================================================
    # FIG 4: 7 Unseen Extrapolation Cases
    # ==========================================================================
    fig, axes = plt.subplots(2, 3, figsize=(7.16, 4.45), constrained_layout=True)
    h_panels = [
        (axes[0, 0], 'AC_edge2_Rc50m',  '(a) $R_c = 50\\,\\mathrm{m}\\Omega$'),
        (axes[0, 1], 'AC_edge2_Rc500m', '(b) $R_c = 500\\,\\mathrm{m}\\Omega$'),
        (axes[0, 2], 'AC_asym3',        '(c) Case S3: Asym. 3-Fastener'),
        (axes[1, 0], 'AC_edge2_h8mm',   '(d) Wire Height $h=8$ mm'),
        (axes[1, 1], 'AC_edge2_R200',   '(e) Load $R_L = 200\\,\\Omega$'),
    ]
    for ax, c, title in h_panels:
        f_fk = np.array(sorted(k[2] for k in feko if k[0] == c and k[1] == 'CM'))
        fmin = f_fk[0]
        f_dg = np.array(sorted(k[3] for k in dg_hold if k[0] == 'TC_DG_MTL' and k[1] == c and k[2] == 'CM' and k[3] >= fmin - 1))
        ax.semilogx(f_dg / 1e6, [dB(z(dg_hold[('Legacy_DG', c, 'CM', f)], 'NEXT_c')) for f in f_dg], 'r--', lw=1.25, label='Seg-DG')
        ax.semilogx(f_dg / 1e6, [dB(z(dg_hold[('TC_DG_MTL', c, 'CM', f)], 'NEXT_c')) for f in f_dg], color='#1b9e77', lw=1.7, label='TC-DG-MTL')
        ax.semilogx(f_fk / 1e6, [dB(z(feko[(c, 'CM', f)], 'NEXT_c')) for f in f_fk], 'ko', ms=4.2, mfc='white', mew=1.2, ls='none', zorder=6, label='FEKO MoM')
        ax.set_title(title, fontweight='bold')
        ax.grid(True, which='both', ls='--', alpha=0.3)
    axes[0, 0].legend(loc='lower right', fontsize=6.4)
    axes[0, 0].set_ylabel('|CM NEXT| (dB)')
    axes[1, 0].set_ylabel('|CM NEXT| (dB)')
    axes[1, 0].set_xlabel('Frequency (MHz)')
    axes[1, 1].set_xlabel('Frequency (MHz)')

    ax = axes[1, 2]
    short_lbl = ['50mΩ', '500mΩ', 'Asym3', 'h=8mm', '200Ω', '2kS/m', '40kS/m']
    x = np.arange(len(hold_cases)); w = 0.36
    leg_e = [np.mean([abs(r['leg_N']) for r in hold_rows if r['case'] == c and r['mode'] == 'CM']) for c in hold_cases]
    tc_e = [np.mean([abs(r['tc_N']) for r in hold_rows if r['case'] == c and r['mode'] == 'CM']) for c in hold_cases]
    ax.bar(x - w/2, leg_e, width=w, color='#d62728', label='Seg-DG')
    ax.bar(x + w/2, tc_e, width=w, color='#1b9e77', label='TC-DG-MTL')
    ax.set_xticks(x); ax.set_xticklabels(short_lbl, rotation=32, ha='right', fontsize=6.6)
    ax.set_title('(f) Mean |Error| (60 Solves)', fontweight='bold')
    ax.set_ylabel('Mean |Err| (dB)')
    ax.set_ylim(0, 17.5)
    ax.grid(True, axis='y', ls='--', alpha=0.3)
    ax.legend(fontsize=6.4, loc='upper right')
    fig.savefig(OUT / 'fig4_holdout_validation.pdf', bbox_inches='tight')
    plt.close(fig)

    # ==========================================================================
    # FIG 5: Anisotropy & Contact Impedance Regimes
    # ==========================================================================
    fd_MHz = [f / 1e6 for f in f_an]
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
                    mkr, ms=4.2, mfc='none', mew=1.15, ls='none', label=lbl_m)
    ax.annotate(f'Crossover\n(~{f_cross_MHz:.0f} MHz)', xy=(f_cross_MHz, -42.5), xytext=(0.75, -32.0), fontsize=6.8,
                arrowprops=dict(arrowstyle='->', lw=0.8, color='black'),
                bbox=dict(fc='white', ec='#aaaaaa', lw=0.5, pad=1.2))
    ax.set(title='(a) 20:1 Anisotropic CFRP Ply Orientation', xlabel='Frequency (MHz)', ylabel='|CM NEXT| (dB)')
    ax.grid(True, which='both', ls='--', alpha=0.3)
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
                    mkr, ms=4.2, mfc='none', mew=1.15, ls='none', label=lbl_m)
    ax.set(title='(b) Fastener Contact Impedance $Z_c = R_c + j\\omega L_c$', xlabel='Frequency (MHz)', ylabel='|CM NEXT| (dB)')
    ax.grid(True, which='both', ls='--', alpha=0.3)
    ax.legend(fontsize=6.1, loc='lower right')
    fig.savefig(OUT / 'fig5_anisotropy_zc.pdf', bbox_inches='tight')
    plt.close(fig)

    # ==========================================================================
    # FIG 6: Broadband 0.1-500 MHz & Multi-Seam Validation
    # ==========================================================================
    titles = {
        'AC_edge2': '(a) Case S1: Centered Seam ($x_s=120$ mm)',
        'AC_shift70_edge2': '(b) Case M1: Shifted Seam ($x_s=70$ mm)',
        'ACA_double_edge2': '(c) Case M2: Aligned Double Seam (Al–CFRP–Al)',
        'ACA_double_stagger': '(d) Case M3: Staggered Double Seam',
    }
    fig, axes = plt.subplots(2, 2, figsize=(7.16, 4.95), sharex=True, sharey=True)
    for ax, c in zip(axes.ravel(), e6_cases):
        f_dg = np.array(sorted(k[3] for k in dg_e6 if k[0] == 'TC_DG_MTL' and k[1] == c and k[2] == 'CM'))
        f_fk = np.array(sorted(k[2] for k in feko if k[0] == c and k[1] == 'CM'))
        ax.axvspan(300, 520, color='#fff3cd', alpha=0.55, zorder=0)
        ax.semilogx(f_dg / 1e6, [dB(z(dg_e6[('TC_DG_MTL', c, 'CM', f)], 'NEXT_c')) for f in f_dg], color='#1f77b4', lw=1.75, label='TC-DG-MTL NEXT')
        ax.semilogx(f_dg / 1e6, [dB(z(dg_e6[('TC_DG_MTL', c, 'CM', f)], 'FEXT_c')) for f in f_dg], color='#d62728', lw=1.55, ls='--', label='TC-DG-MTL FEXT')
        ax.semilogx(f_dg / 1e6, [dB(z(dg_e6[('Legacy_DG', c, 'CM', f)], 'NEXT_c')) for f in f_dg], color='#777777', lw=1.15, ls=':', label='Seg-DG NEXT')
        ax.semilogx(f_fk / 1e6, [dB(z(feko[(c, 'CM', f)], 'NEXT_c')) for f in f_fk], 'o', color='#1f77b4', mec='black', mew=0.8, ms=4.4, ls='none', zorder=6, label='FEKO MoM NEXT')
        ax.semilogx(f_fk / 1e6, [dB(z(feko[(c, 'CM', f)], 'FEXT_c')) for f in f_fk], '^', color='#d62728', mec='black', mew=0.8, ms=4.5, ls='none', zorder=6, label='FEKO MoM FEXT')
        sub3 = [r for r in e6_rows if r['case'] == c and r['mode'] == 'CM' and r['f'] <= 300.1e6]
        sub5 = [r for r in e6_rows if r['case'] == c and r['mode'] == 'CM' and r['f'] <= 500.1e6]
        m3 = np.mean([0.5 * (abs(r['tc_N']) + abs(r['tc_F'])) for r in sub3])
        m5 = np.mean([0.5 * (abs(r['tc_N']) + abs(r['tc_F'])) for r in sub5])
        ax.text(0.03, 0.94, f'$\\leq 300$ MHz: {m3:.2f} dB\n$\\leq 500$ MHz: {m5:.2f} dB',
                transform=ax.transAxes, va='top', fontsize=6.7,
                bbox=dict(fc='white', ec='#bbbbbb', alpha=0.9, pad=1.8))
        ax.set_title(titles[c], fontweight='bold')
        ax.set_xlim(0.1, 520); ax.set_ylim(-82, -10)
        ax.grid(True, which='both', ls='--', alpha=0.28)
    axes[0, 0].text(395, -17, '$L > \\lambda/4$', fontsize=6.8, color='#8a6d00', ha='center', style='italic')
    axes[0, 0].legend(loc='lower left', fontsize=6.3, ncol=2)
    axes[0, 0].set_ylabel('CM Crosstalk (dB)'); axes[1, 0].set_ylabel('CM Crosstalk (dB)')
    axes[1, 0].set_xlabel('Frequency (MHz)'); axes[1, 1].set_xlabel('Frequency (MHz)')
    fig.tight_layout(pad=0.6)
    fig.savefig(OUT / 'fig6_e6_broadband_multiseam.pdf', bbox_inches='tight')
    plt.close(fig)

    # ==========================================================================
    # FIG 7: Multi-Seam 2D Return Currents + Broadband DM Validation
    # ==========================================================================
    e6_cur = np.load(DATA / 'dg_1p5mm_e6_current_maps.npz')
    fig = plt.figure(figsize=(7.16, 4.95), constrained_layout=True)
    gs = fig.add_gridspec(2, 2, height_ratios=[1.05, 1.0])

    for col_i, (tag, title, seams_mm) in enumerate([
        ('AC_shift70_edge2_100M', '(a) Case M1: Shifted Seam @ 100 MHz', [(69, 71, [(-42.5, -37.5), (37.5, 42.5)])]),
        ('ACA_double_stagger_100M', '(b) Case M3: Staggered Double @ 100 MHz', [(79, 81, [(-42.5, -37.5), (37.5, 42.5)]), (159, 161, [(-2.5, 2.5)])]),
    ]):
        ax = fig.add_subplot(gs[0, col_i])
        x_mid = e6_cur[tag + '_x_mid'] * 1e3
        x_nodes = e6_cur[tag + '_x_nodes'] * 1e3
        sy = e6_cur[tag + '_strip_y'] * 1e3
        Jx = e6_cur[tag + '_Jx']
        Jy_n = e6_cur[tag + '_Jy_nodes']
        Jy_s = np.zeros((len(x_nodes), len(sy)), dtype=complex)
        Jy_s[:, 0] = 0.5 * Jy_n[:, 0]; Jy_s[:, 1:-1] = 0.5 * (Jy_n[:, :-1] + Jy_n[:, 1:]); Jy_s[:, -1] = 0.5 * Jy_n[:, -1]
        Jy_mid = 0.5 * (Jy_s[:-1, :] + Jy_s[1:, :])
        gap_idxs = [int(np.argmin(np.abs(x_mid - 0.5 * (xL + xR)))) for xL, xR, _ in seams_mm]
        for gi in gap_idxs:
            Jy_mid[gi, :] = 0.0
        Jmag = np.sqrt(np.abs(Jx)**2 + np.abs(Jy_mid)**2)
        dy = sy[1] - sy[0]; y_edges = np.r_[sy - 0.5 * dy, sy[-1] + 0.5 * dy]
        im = ax.pcolormesh(x_nodes, y_edges, np.ma.masked_where(Jmag < 1e-6, Jmag).T, shading='flat',
                           cmap='inferno', norm=LogNorm(vmin=3e-4, vmax=4e-1), rasterized=True)
        ref_phase = np.angle(np.sum(Jx[2, :]))
        u_vec, v_vec = np.real(Jx * np.exp(-1j * ref_phase)), np.real(Jy_mid * np.exp(-1j * ref_phase))
        sx_idx = [i for i in range(len(x_mid)) if i not in gap_idxs and (i % 2 == 0 or any(abs(i - g) <= 2 for g in gap_idxs))]
        sy_idx = np.arange(1, len(sy), 4)
        X_q, Y_q = np.meshgrid(x_mid[sx_idx], sy[sy_idx], indexing='ij')
        U_q, V_q = u_vec[np.ix_(sx_idx, sy_idx)], v_vec[np.ix_(sx_idx, sy_idx)]
        M_q = np.hypot(U_q, V_q)
        sc = np.where(M_q > 1e-4, np.power(M_q / (M_q.max() + 1e-30), 0.38) / (M_q + 1e-30), 0.0)
        ax.quiver(X_q, Y_q, U_q * sc, V_q * sc, color='cyan', alpha=0.85, scale=24, width=0.004, headwidth=3.6, headlength=4.2)
        for xL, xR, bgs in seams_mm:
            ax.axvspan(xL, xR, color='white', alpha=0.92, zorder=4)
            for ylo, yhi in bgs:
                ax.fill_between([xL - 0.6, xR + 0.6], ylo, yhi, color='#00ff66', edgecolor='#004400', lw=0.6, zorder=5)
        ax.plot([20, 220], [-10, -10], color='#00ff00', ls='--', lw=1.1, zorder=6)
        ax.plot([20, 220], [10, 10], color='white', ls=':', lw=1.1, zorder=6)
        ax.set(xlim=(0, 240), ylim=(-60, 60), title=title, xlabel='$x$ (mm)')
        if col_i == 0:
            ax.set_ylabel('$y$ (mm)')
        cbar = fig.colorbar(im, ax=ax, pad=0.02, shrink=0.94)
        if col_i == 1:
            cbar.set_label('$|\\mathbf{J}_s|$ (A/m)')

    for col_i, (c, title) in enumerate([
        ('AC_shift70_edge2', '(c) Case M1: DM Crosstalk (0.1–500 MHz)'),
        ('ACA_double_edge2', '(d) Case M2: DM Crosstalk (0.1–500 MHz)'),
    ]):
        ax = fig.add_subplot(gs[1, col_i])
        f_dg = np.array(sorted(k[3] for k in dg_e6 if k[0] == 'TC_DG_MTL' and k[1] == c and k[2] == 'DM'))
        f_fk = np.array(sorted(k[2] for k in feko if k[0] == c and k[1] == 'DM'))
        ax.axvspan(300, 520, color='#fff3cd', alpha=0.55, zorder=0)
        ax.semilogx(f_dg / 1e6, [dB(z(dg_e6[('TC_DG_MTL', c, 'DM', f)], 'NEXT_d')) for f in f_dg], color='#1f77b4', lw=1.7, label='TC-DG-MTL NEXT')
        ax.semilogx(f_dg / 1e6, [dB(z(dg_e6[('TC_DG_MTL', c, 'DM', f)], 'FEXT_d')) for f in f_dg], color='#d62728', lw=1.5, ls='--', label='TC-DG-MTL FEXT')
        ax.semilogx(f_dg / 1e6, [dB(z(dg_e6[('Legacy_DG', c, 'DM', f)], 'NEXT_d')) for f in f_dg], color='#777777', lw=1.1, ls=':', label='Seg-DG NEXT')
        ax.semilogx(f_fk / 1e6, [dB(z(feko[(c, 'DM', f)], 'NEXT_d')) for f in f_fk], 'o', color='#1f77b4', mec='black', mew=0.8, ms=4.2, ls='none', zorder=6, label='FEKO MoM NEXT')
        ax.semilogx(f_fk / 1e6, [dB(z(feko[(c, 'DM', f)], 'FEXT_d')) for f in f_fk], '^', color='#d62728', mec='black', mew=0.8, ms=4.4, ls='none', zorder=6, label='FEKO MoM FEXT')
        sub5 = [r for r in e6_rows if r['case'] == c and r['mode'] == 'DM']
        ax.text(0.03, 0.94, f'Mean |NEXT|: {np.mean([abs(r["tc_N"]) for r in sub5]):.2f} dB\nMean |FEXT|: {np.mean([abs(r["tc_F"]) for r in sub5]):.2f} dB',
                transform=ax.transAxes, va='top', fontsize=6.6, bbox=dict(fc='white', ec='#bbbbbb', alpha=0.9, pad=1.8))
        ax.set(xlim=(0.1, 520), ylim=(-122, -25), title=title, xlabel='Frequency (MHz)')
        if col_i == 0:
            ax.set_ylabel('DM Crosstalk (dB)')
            ax.legend(loc='lower right', fontsize=6.1, ncol=2)
        ax.grid(True, which='both', ls='--', alpha=0.28)

    fig.savefig(OUT / 'fig7_e6_currents_dm.pdf', bbox_inches='tight', dpi=300)
    plt.close(fig)
    print('ALL 7 IEEE 1.5MM/6061-T6 VECTOR PDF FIGURES EXPORTED CLEANLY!')


if __name__ == '__main__':
    main()
