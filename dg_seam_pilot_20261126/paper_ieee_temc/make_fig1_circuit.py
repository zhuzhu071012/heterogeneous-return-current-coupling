"""Generate a publication-grade IEEE T-EMC equivalent circuit diagram for TC-DG-MTL
(Fig. 1), styled directly after classic IEEE T-EMC segmented transmission-line schematics.
Zero label overlaps, crisp IEEE/IEC circuit symbols, vector TrueType PDF (fonttype 42).
"""
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, FancyArrowPatch

OUT = Path(__file__).resolve().parent / 'figures'
OUT.mkdir(parents=True, exist_ok=True)

plt.rcParams.update({
    'pdf.fonttype': 42,
    'ps.fonttype': 42,
    'font.family': 'serif',
    'font.serif': ['Times New Roman', 'DejaVu Serif'],
    'mathtext.fontset': 'stix',
    'font.size': 8.0,
})


def draw_resistor_h(ax, x1, x2, y, h=0.21, lw=1.05, ec='black', fc='white', z=5):
    cx = 0.5 * (x1 + x2)
    w = (x2 - x1) * 0.62
    ax.plot([x1, cx - 0.5 * w], [y, y], color=ec, lw=lw, zorder=z - 1)
    ax.plot([cx + 0.5 * w, x2], [y, y], color=ec, lw=lw, zorder=z - 1)
    ax.add_patch(Rectangle((cx - 0.5 * w, y - 0.5 * h), w, h, fc=fc, ec=ec, lw=lw, zorder=z))


def draw_resistor_v(ax, x, y1, y2, w=0.20, lw=1.05, ec='black', fc='white', z=5):
    cy = 0.5 * (y1 + y2)
    h = (y2 - y1) * 0.58
    ax.plot([x, x], [y1, cy - 0.5 * h], color=ec, lw=lw, zorder=z - 1)
    ax.plot([x, x], [cy + 0.5 * h, y2], color=ec, lw=lw, zorder=z - 1)
    ax.add_patch(Rectangle((x - 0.5 * w, cy - 0.5 * h), w, h, fc=fc, ec=ec, lw=lw, zorder=z))


def draw_inductor_h(ax, x1, x2, y, n_loops=3, r=0.13, lw=1.05, ec='black', z=5):
    total_w = 2 * n_loops * r
    cx = 0.5 * (x1 + x2)
    xs = cx - 0.5 * total_w
    xe = cx + 0.5 * total_w
    ax.plot([x1, xs], [y, y], color=ec, lw=lw, zorder=z - 1)
    ax.plot([xe, x2], [y, y], color=ec, lw=lw, zorder=z - 1)
    for k in range(n_loops):
        xc = xs + (2 * k + 1) * r
        t = np.linspace(np.pi, 0.0, 28)
        ax.plot(xc + r * np.cos(t), y + r * np.sin(t), color=ec, lw=lw, zorder=z)
    return xs, xe


def draw_inductor_v(ax, x, y1, y2, n_loops=3, r=0.105, side=1, lw=1.05, ec='black', z=5):
    total_h = 2 * n_loops * r
    cy = 0.5 * (y1 + y2)
    ys = cy - 0.5 * total_h
    ye = cy + 0.5 * total_h
    ax.plot([x, x], [y1, ys], color=ec, lw=lw, zorder=z - 1)
    ax.plot([x, x], [ye, y2], color=ec, lw=lw, zorder=z - 1)
    for k in range(n_loops):
        yc = ys + (2 * k + 1) * r
        t = np.linspace(-0.5 * np.pi, 0.5 * np.pi, 28)
        ax.plot(x + side * r * np.cos(t), yc + r * np.sin(t), color=ec, lw=lw, zorder=z)


def draw_capacitor_v(ax, x, y1, y2, pw=0.27, gap=0.095, lw=1.0, ec='black', z=5):
    cy = 0.5 * (y1 + y2)
    ax.plot([x, x], [y1, cy - 0.5 * gap], color=ec, lw=lw, zorder=z - 1)
    ax.plot([x, x], [cy + 0.5 * gap, y2], color=ec, lw=lw, zorder=z - 1)
    ax.plot([x - 0.5 * pw, x + 0.5 * pw], [cy - 0.5 * gap, cy - 0.5 * gap], color=ec, lw=lw * 1.15, zorder=z)
    ax.plot([x - 0.5 * pw, x + 0.5 * pw], [cy + 0.5 * gap, cy + 0.5 * gap], color=ec, lw=lw * 1.15, zorder=z)


def draw_vsource(ax, x, y, r=0.18, ec='#c02020', lw=1.05, z=6):
    ax.add_patch(Circle((x, y), r, fc='white', ec=ec, lw=lw, zorder=z))
    ts = np.linspace(-0.60 * r, 0.60 * r, 30)
    ax.plot(x + ts, y + 0.36 * r * np.sin(np.pi * ts / (0.60 * r)), color=ec, lw=lw * 0.9, zorder=z + 1)


def draw_bracket(ax, x1, x2, y, h=0.15, label='', fontsize=6.8, ec='#444444', tcol='#111111'):
    ax.plot([x1, x1, x2, x2], [y - h, y, y, y - h], color=ec, lw=0.85, zorder=3)
    if label:
        ax.text(0.5 * (x1 + x2), y + 0.12, label, ha='center', va='bottom', fontsize=fontsize,
                fontweight='bold', color=tcol)


def make_fig1():
    fig, ax = plt.subplots(figsize=(7.16, 3.72))
    ax.set_xlim(0.0, 20.0)
    ax.set_ylim(0.0, 10.35)
    ax.axis('off')

    # --- Top Banner ---
    ax.add_patch(Rectangle((1.65, 9.55), 16.70, 0.62, fc='#dcecf9', ec='none', zorder=0))
    ax.text(10.0, 9.86,
            'Global TC-DG-MTL Equivalent Circuit:  '
            '$\\left(\\mathbf{Y}_{x,n}(\\omega) + \\mathbf{Y}_{y,n}(\\omega) + \\mathbf{Y}_{\\mathrm{term}}(\\omega)\\right)\\mathbf{V}(\\omega) = \\mathbf{I}_{\\mathrm{src}}(\\omega)$',
            ha='center', va='center', fontsize=7.8, fontweight='bold', color='#08306b')

    # --- Shaded Structural Regions ---
    for x0, x1, title_r in [(0.16, 2.02, 'Near-End\nPort ($x_{wL}$)'), (17.98, 19.84, 'Far-End\nPort ($x_{wR}$)')]:
        ax.add_patch(Rectangle((x0, 0.72), x1 - x0, 8.20, fc='#eaf1f7', ec='#5b7c99', lw=0.8, ls='--', zorder=0))
        ax.text(0.5 * (x0 + x1), 8.76, title_r, ha='center', va='top', fontsize=6.4,
                fontweight='bold', color='#1f4e79')

    ax.add_patch(Rectangle((2.16, 0.72), 4.06, 7.82, fc='#e6f3fc', ec='#7aa7cf', lw=0.75, ls='--', zorder=0))
    ax.add_patch(Rectangle((13.78, 0.72), 4.06, 7.82, fc='#e6f3fc', ec='#7aa7cf', lw=0.75, ls='--', zorder=0))
    ax.add_patch(Rectangle((6.36, 0.72), 7.28, 7.82, fc='#fef2e8', ec='#d97b38', lw=0.8, ls='--', zorder=0))

    # Crisp non-overlapping top brackets
    draw_bracket(ax, 2.22, 6.16, 8.78, h=0.15, label='Al Span $\\mathbf{Y}_{x,\\mathrm{span}}^{(m-1)}$ ($Z_{s,Lx}$)', fontsize=6.5)
    draw_bracket(ax, 6.44, 13.56, 8.78, h=0.15, label='Seam ($g$) & Transverse Network $\\mathbf{Y}_{y,n}$ (all $M$ stations)', fontsize=6.4, ec='#b35412', tcol='#8c2d04')
    draw_bracket(ax, 13.84, 17.78, 8.78, h=0.15, label='CFRP Span $\\mathbf{Y}_{x,\\mathrm{span}}^{(m+1)}$ ($Z_{s,Rx}$)', fontsize=6.5)

    # --- Horizontal Conductor Y-Coordinates ---
    y_w1 = 7.25   # Leg 1 of differential pair (replicated for Pair 2 with own N)
    y_w2 = 6.28   # Leg 2 of differential pair
    y_g3 = 4.85   # Ground strip k+1 (bridged by fastener)
    y_g2 = 3.15   # Ground strip k   (open at seam)
    y_g1 = 1.45   # Ground strip k-1 (open at seam)

    # Clean wire-pair banner inside left blue span (explicit single pair + replication!)
    ax.text(4.19, 8.12, 'One Diff. Pair\n(2nd pair replicated in $y$)', ha='center', va='center',
            fontsize=5.3, color='#a50f15', fontweight='bold', linespacing=1.12)
    ax.text(2.26, y_w1 + 0.16, 'Leg 1', ha='left', va='bottom', fontsize=5.6, color='#a50f15', fontweight='bold')
    ax.text(2.26, y_w2 + 0.14, 'Leg 2', ha='left', va='bottom', fontsize=5.6, color='#a50f15', fontweight='bold')

    # --- 1. OVERHEAD CYLINDRICAL WIRES ---
    for yw in (y_w1, y_w2):
        ax.plot([1.48, 3.10], [yw, yw], color='#222222', lw=1.1, zorder=4)
        xsL, _ = draw_inductor_h(ax, 3.10, 4.70, yw, n_loops=3, r=0.13, lw=1.05, ec='#222222')
        ax.scatter([xsL - 0.12], [yw + 0.16], s=7, c='black', zorder=6)
        ax.plot([4.70, 9.00], [yw, yw], color='#222222', lw=1.1, zorder=4)
        draw_inductor_h(ax, 9.00, 11.00, yw, n_loops=3, r=0.13, lw=1.05, ec='#222222')
        ax.plot([11.00, 14.30], [yw, yw], color='#222222', lw=1.1, zorder=4)
        xsR, _ = draw_inductor_h(ax, 14.30, 15.90, yw, n_loops=3, r=0.13, lw=1.05, ec='#222222')
        ax.scatter([xsR - 0.12], [yw + 0.16], s=7, c='black', zorder=6)
        ax.plot([15.90, 18.52], [yw, yw], color='#222222', lw=1.1, zorder=4)

    # Shunt C_x capacitors in Al & CFRP spans
    for xc_cap in (5.60, 16.95):
        draw_capacitor_v(ax, xc_cap, y_w2, y_w1, pw=0.27, gap=0.095, lw=0.95)
        draw_capacitor_v(ax, xc_cap, y_g3, y_w2, pw=0.27, gap=0.095, lw=0.95)
        ax.scatter([xc_cap, xc_cap, xc_cap], [y_w1, y_w2, y_g3], s=10, c='black', zorder=6)

    ax.text(3.92, y_w1 + 0.24, '$\\mathbf{L}_x$', ha='center', va='bottom', fontsize=6.5)
    ax.text(5.86, 0.5 * (y_w2 + y_g3), '$\\mathbf{C}_x$', ha='left', va='center', fontsize=6.5)
    ax.text(10.0, y_w1 + 0.26, '$\\mathbf{L}_x^{(q)}$ (unbroken wires)', ha='center', va='bottom', fontsize=6.0, color='#333333')
    ax.text(15.12, y_w1 + 0.24, '$\\mathbf{L}_x$', ha='center', va='bottom', fontsize=6.5)
    ax.text(17.22, 0.5 * (y_w2 + y_g3), '$\\mathbf{C}_x$', ha='left', va='center', fontsize=6.5)

    # --- 2. LONGITUDINAL COPLANAR FLAT-STRIP GROUND MTL SPANS ---
    strip_tags = [(y_g3, 'Strip $k+1$'), (y_g2, 'Strip $k$'), (y_g1, 'Strip $k-1$')]
    for idx_g, (yg, slbl) in enumerate(strip_tags):
        # Left Al span (x=1.48..7.48)
        ax.plot([1.48, 2.52], [yg, yg], color='#1f77b4', lw=1.15, zorder=4)
        draw_resistor_h(ax, 2.52, 3.82, yg, h=0.21, lw=1.05, ec='#08306b', fc='white')
        draw_inductor_h(ax, 3.82, 5.18, yg, n_loops=3, r=0.125, lw=1.05, ec='#08306b')
        ax.plot([5.18, 7.48], [yg, yg], color='#1f77b4', lw=1.15, zorder=4)

        # Right CFRP span (x=12.52..18.52)
        ax.plot([12.52, 13.98], [yg, yg], color='#1f77b4', lw=1.15, zorder=4)
        draw_resistor_h(ax, 13.98, 15.28, yg, h=0.21, lw=1.05, ec='#08306b', fc='white')
        draw_inductor_h(ax, 15.28, 16.64, yg, n_loops=3, r=0.125, lw=1.05, ec='#08306b')
        ax.plot([16.64, 18.52], [yg, yg], color='#1f77b4', lw=1.15, zorder=4)

        ax.text(2.30, yg - 0.25, slbl, ha='left', va='top', fontsize=5.6, color='#08306b')

        # Seam span (x=7.48..12.52)
        if idx_g == 0:
            ax.plot([7.48, 8.68], [yg, yg], color='#0b5e0b', lw=1.35, zorder=4)
            draw_resistor_h(ax, 8.68, 9.95, yg, h=0.23, lw=1.15, ec='#0b5e0b', fc='#e5f5e0')
            draw_inductor_h(ax, 9.95, 11.32, yg, n_loops=3, r=0.135, lw=1.15, ec='#0b5e0b')
            ax.plot([11.32, 12.52], [yg, yg], color='#0b5e0b', lw=1.35, zorder=4)
            ax.text(10.0, yg + 0.30, 'Fastener Bridge: $Z_c = R_c + j\\omega L_c$',
                    ha='center', va='bottom', fontsize=6.3, fontweight='bold', color='#0b5e0b')
        else:
            ax.plot([7.48, 8.68], [yg, yg], color='#1f77b4', lw=1.1, zorder=4)
            ax.plot([11.32, 12.52], [yg, yg], color='#1f77b4', lw=1.1, zorder=4)
            ax.scatter([8.68, 11.32], [yg, yg], s=22, fc='white', ec='#b30000', lw=1.1, zorder=6)
            ax.plot([8.92, 11.08], [yg, yg], color='#b30000', lw=0.85, ls=':', zorder=3)
            ax.text(10.0, yg + 0.14, 'Open Gap ($g$)', ha='center', va='bottom',
                    fontsize=5.8, color='#b30000', style='italic')

    ax.text(3.17, y_g3 + 0.20, '$Z_{s,Lx}/w_k$', ha='center', va='bottom', fontsize=6.0, color='#08306b')
    ax.text(4.50, y_g3 + 0.20, '$\\mathbf{L}_x$', ha='center', va='bottom', fontsize=6.0, color='#08306b')
    ax.text(14.63, y_g3 + 0.20, '$Z_{s,Rx}/w_k$', ha='center', va='bottom', fontsize=6.0, color='#08306b')
    ax.text(15.96, y_g3 + 0.20, '$\\mathbf{L}_x$', ha='center', va='bottom', fontsize=6.0, color='#08306b')

    for xc_cap in (5.60, 16.95):
        draw_capacitor_v(ax, xc_cap, y_g2, y_g3, pw=0.24, gap=0.09, lw=0.9, ec='#333333')
        draw_capacitor_v(ax, xc_cap, y_g1, y_g2, pw=0.24, gap=0.09, lw=0.9, ec='#333333')
        ax.scatter([xc_cap, xc_cap], [y_g2, y_g1], s=10, c='black', zorder=6)

    # --- 3. ORTHOGONAL TRANSVERSE COUPLING LADDERS (x_{sL}=7.48, x_{sR}=12.52) ---
    for xm, side_c, bank_lbl in [(7.48, -1, '$x_{sL}$ (Al bank)'), (12.52, +1, '$x_{sR}$ (CFRP bank)')]:
        for yg in (y_g3, y_g2, y_g1):
            ax.scatter([xm], [yg], s=22, c='black', zorder=7)
        for ylo, yhi in [(y_g2, y_g3), (y_g1, y_g2)]:
            ymid = 0.5 * (ylo + yhi)
            draw_resistor_v(ax, xm, ymid + 0.04, yhi - 0.05, w=0.21, lw=1.1, ec='#1b7837', fc='#e5f5e0')
            draw_inductor_v(ax, xm, ylo + 0.05, ymid - 0.04, n_loops=3, r=0.10, side=side_c, lw=1.1, ec='#1b7837')
            ax.plot([xm, xm], [ymid - 0.05, ymid + 0.05], color='#1b7837', lw=1.1, zorder=4)
            ax.scatter([xm + side_c * 0.21], [ymid - 0.16], s=8, c='#6a3d9a', zorder=7)
        ax.text(xm, 0.84, bank_lbl, ha='center', va='bottom', fontsize=5.9, fontweight='bold', color='#8c2d04')

    # Transverse component labels placed CLEANLY inside peach margins!
    ax.text(7.24, 4.38, '$Z_{y,\\mathrm{int}}$', ha='right', va='center', fontsize=5.7, color='#00441b')
    ax.text(7.24, 3.60, '$L_{y,pp}$', ha='right', va='center', fontsize=5.7, color='#00441b')
    ax.text(12.76, 4.38, '$Z_{y,\\mathrm{int}}$', ha='left', va='center', fontsize=5.7, color='#00441b')
    ax.text(12.76, 3.60, '$L_{y,pp}$', ha='left', va='center', fontsize=5.7, color='#00441b')

    # Purple mutual partial inductance coupling arcs (100% collision-free!)
    ax.add_patch(FancyArrowPatch((7.75, 3.72), (12.25, 3.72), connectionstyle='arc3,rad=-0.16',
                                 arrowstyle='<->', mutation_scale=8, lw=1.15, color='#6a3d9a', zorder=6))
    ax.text(10.0, 4.32, 'Cross-Seam $L_{y,pq}$ (opposing flux)',
            ha='center', va='center', fontsize=5.9, fontweight='bold', color='#54278f')

    ax.add_patch(FancyArrowPatch((7.75, 2.02), (12.25, 2.02), connectionstyle='arc3,rad=-0.14',
                                 arrowstyle='<->', mutation_scale=7.5, lw=1.0, ls='--', color='#6a3d9a', zorder=6))
    ax.text(10.0, 2.55, 'All-Station Nonlocal $\\mathbf{L}_y$ ($p\\neq q$)',
            ha='center', va='center', fontsize=5.7, color='#54278f')

    ax.add_patch(FancyArrowPatch((12.92, 1.98), (12.92, 3.35), connectionstyle='arc3,rad=0.28',
                                 arrowstyle='<->', mutation_scale=7, lw=0.95, ls='--', color='#6a3d9a', zorder=6))
    ax.text(13.12, 2.66, '$M_{pq}$', ha='left', va='center', fontsize=5.6, color='#54278f', fontweight='bold')

    # --- 4. NEAR-END & FAR-END VERTICAL TERMINATION RISERS (Y_term) ---
    x_ct_L = 0.56
    ax.plot([x_ct_L, 0.72], [y_w1, y_w1], color='#c02020', lw=1.05, zorder=4)
    draw_vsource(ax, 0.90, y_w1, r=0.18, ec='#c02020', lw=1.05)
    draw_resistor_h(ax, 1.08, 1.50, y_w1, h=0.18, lw=0.95, ec='#222222')
    ax.text(0.90, y_w1 + 0.25, '$V_s$', ha='center', va='bottom', fontsize=6.2, color='#c02020', fontweight='bold')
    ax.text(1.29, y_w1 + 0.19, '$R_L$', ha='center', va='bottom', fontsize=5.5)

    ax.plot([x_ct_L, 0.85], [y_w2, y_w2], color='#222222', lw=1.0, zorder=4)
    draw_resistor_h(ax, 0.85, 1.50, y_w2, h=0.18, lw=0.95, ec='#222222')
    ax.text(1.18, y_w2 + 0.17, '$R_L,L_{\\mathrm{arm}}$', ha='center', va='bottom', fontsize=5.4)

    ax.plot([x_ct_L, x_ct_L], [y_g2 + 1.25, y_w1], color='#222222', lw=1.05, zorder=4)
    ax.scatter([x_ct_L], [0.5 * (y_w1 + y_w2)], s=15, c='black', zorder=7)
    ax.text(x_ct_L - 0.11, 0.5 * (y_w1 + y_w2), '$N_p$', ha='right', va='center', fontsize=6.0, fontweight='bold')
    draw_inductor_v(ax, x_ct_L, y_g2, y_g2 + 1.25, n_loops=3, r=0.10, side=1, lw=1.0, ec='#222222')
    ax.plot([x_ct_L, 1.48], [y_g2, y_g2], color='#1f77b4', lw=1.1, zorder=4)
    ax.scatter([1.48], [y_g2], s=14, c='black', zorder=7)
    ax.text(x_ct_L + 0.18, y_g2 + 0.62, '$L_{\\mathrm{gnd}}$', ha='left', va='center', fontsize=5.8)
    ax.plot([1.48, 1.48], [y_g1, y_g3], color='#1b7837', lw=0.9, ls=':', zorder=3)
    ax.text(1.06, 2.22, '$\\mathbf{Y}_{\\mathrm{term}}$\n(5-mm tap)\n$v_p=e_p-R_L i_p$', ha='center', va='center', fontsize=4.9, fontweight='bold', color='#1f4e79',
            bbox=dict(fc='#eaf1f7', ec='none', pad=0.7), zorder=6)

    x_ct_R = 19.44
    draw_resistor_h(ax, 18.50, 19.15, y_w1, h=0.18, lw=0.95, ec='#222222')
    ax.plot([19.15, x_ct_R], [y_w1, y_w1], color='#222222', lw=1.0, zorder=4)
    draw_resistor_h(ax, 18.50, 19.15, y_w2, h=0.18, lw=0.95, ec='#222222')
    ax.plot([19.15, x_ct_R], [y_w2, y_w2], color='#222222', lw=1.0, zorder=4)
    ax.text(18.82, y_w1 + 0.19, '$R_L,L_{\\mathrm{arm}}$', ha='center', va='bottom', fontsize=5.4)
    ax.plot([x_ct_R, x_ct_R], [y_g2 + 1.25, y_w1], color='#222222', lw=1.05, zorder=4)
    ax.scatter([x_ct_R], [0.5 * (y_w1 + y_w2)], s=15, c='black', zorder=7)
    ax.text(x_ct_R + 0.11, 0.5 * (y_w1 + y_w2), '$N_p$', ha='left', va='center', fontsize=6.0, fontweight='bold')
    draw_inductor_v(ax, x_ct_R, y_g2, y_g2 + 1.25, n_loops=3, r=0.10, side=-1, lw=1.0, ec='#222222')
    ax.plot([18.52, x_ct_R], [y_g2, y_g2], color='#1f77b4', lw=1.1, zorder=4)
    ax.scatter([18.52], [y_g2], s=14, c='black', zorder=7)
    ax.text(x_ct_R - 0.18, y_g2 + 0.62, '$L_{\\mathrm{gnd}}$', ha='right', va='center', fontsize=5.8)
    ax.plot([18.52, 18.52], [y_g1, y_g3], color='#1b7837', lw=0.9, ls=':', zorder=3)
    ax.text(18.94, 2.22, '$\\mathbf{Y}_{\\mathrm{term}}$\n(4 indep. $N_p$\nacross 2 pairs)', ha='center', va='center', fontsize=4.9, fontweight='bold', color='#1f4e79',
            bbox=dict(fc='#eaf1f7', ec='none', pad=0.7), zorder=6)

    # --- 5. Bottom Ablation Mapping Bar ---
    ax.text(10.0, 0.28,
            'Transverse network $\\mathbf{Y}_{y,n}$:  (a) Seg-DG ($\\mathbf{Y}_{y,n}=\\mathbf{0}$)  $\\to$  '
            '(b) $\\mathbf{Z}_{y,\\mathrm{int}}$  $\\to$  '
            '(c) $+j\\omega\\,\\mathrm{diag}(\\mathbf{L}_y)$  $\\to$  '
            '(d) Intra-station $\\mathbf{L}_y$  $\\to$  '
            '(e) Full nonlocal $\\mathbf{L}_y$',
            ha='center', va='center', fontsize=6.0, color='#222222',
            bbox=dict(fc='#f7f7f7', ec='#bbbbbb', lw=0.6, pad=2.0))

    fig.savefig(OUT / 'fig2_tc_dg_circuit.pdf', bbox_inches='tight')
    plt.close(fig)
    print('EXPORTED POLISHED IEEE CIRCUIT FIG2!')


if __name__ == '__main__':
    make_fig1()
