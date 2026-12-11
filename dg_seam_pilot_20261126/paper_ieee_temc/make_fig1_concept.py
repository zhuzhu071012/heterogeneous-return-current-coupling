"""Generate Fig. 1 (vector PDF, fonttype 42):
Modeling evolution from conventional DG-MTL to TC-DG-MTL (serving Sections II-A and II-B).
Three crisp, uncluttered IEEE double-column subfigures (7.16 in wide):
  (a) Physical cable harness over heterogeneous metal-CFRP fastened seam;
  (b) Conventional DG-MTL buried-cylinder longitudinal discretization & missing lateral return path;
  (c) Proposed coplanar flat-strip discretization & orthogonal longitudinal-transverse network.
All symbols match the exact Section II ledger: L^lon_DG, z^lon_cyl, Y_g, L^lon_x, C^lon_x, Z_s,x, Y_{x,n}, Y_{y,n}, L_y, Z_c.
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


def make_fig1():
    fig, (ax1, ax2, ax3) = plt.subplots(
        1, 3, figsize=(7.16, 2.75),
        gridspec_kw={'width_ratios': [1.08, 0.96, 1.04], 'wspace': 0.14}
    )

    # =========================================================================
    # (a) Physical Metal-CFRP Seam Structure (Plan View + Cross-Section Inset)
    # =========================================================================
    ax = ax1
    ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis('off')
    ax.set_title('(a) Metal–CFRP Fastener Seam', fontweight='bold', fontsize=8.4, pad=4)

    # Top mini cross-section (y = 7.35 .. 9.65)
    ax.add_patch(Rectangle((0.35, 7.35), 9.30, 2.30, fc='#fafafa', ec='#aaaaaa', lw=0.65, ls='--'))
    ax.text(5.0, 9.48, 'Cross section ($y$–$z$): cyl. wires ($r_w$)', ha='center', va='top', fontsize=6.4, style='italic', color='#222222')
    # Plate slab (thickness t_g)
    ax.add_patch(Rectangle((1.2, 7.68), 7.6, 0.36, fc='#c6dbef', ec='#2171b5', lw=0.8))
    ax.text(8.92, 7.86, '$t_g$', ha='left', va='center', fontsize=6.8)
    for xw, col in [(3.4, '#c02020'), (4.0, '#c02020'), (6.0, '#1f77b4'), (6.6, '#1f77b4')]:
        ax.add_patch(Circle((xw, 8.70), 0.14, fc=col, ec='black', lw=0.55, zorder=5))
    ax.annotate('', xy=(2.5, 8.70), xytext=(2.5, 8.04),
                arrowprops=dict(arrowstyle='<->', color='#333333', lw=0.7, mutation_scale=6))
    ax.text(2.32, 8.37, '$h$', ha='right', va='center', fontsize=6.8)

    # Main plan view (y = 0.7 .. 6.8)
    # Left Al panel, 2mm gap, Right CFRP panel
    ax.add_patch(Rectangle((0.45, 0.95), 4.35, 5.70, fc='#dbe9f6', ec='#2c5985', lw=0.95))
    ax.add_patch(Rectangle((5.20, 0.95), 4.35, 5.70, fc='#e2e2e2', ec='#444444', lw=0.95, hatch='///'))
    ax.add_patch(Rectangle((4.80, 0.95), 0.40, 5.70, fc='white', ec='#b30000', lw=0.75, ls='--'))

    # Two edge fasteners
    for yf in (1.55, 5.55):
        ax.add_patch(Rectangle((4.68, yf), 0.64, 0.50, fc='#31a354', ec='#005a32', lw=0.85, zorder=5))

    # Aggressor & Victim differential pairs
    for yw, col in [(2.82, '#c02020'), (3.08, '#c02020'), (4.52, '#1f77b4'), (4.78, '#1f77b4')]:
        ax.plot([1.25, 8.75], [yw, yw], color=col, lw=1.15, zorder=6)
    for x0 in (1.25, 8.75):
        for cy in (2.95, 4.65):
            ax.scatter([x0], [cy], s=14, c='gold', ec='black', lw=0.5, zorder=7)

    # 2D physical return-current detour arrows (orange)
    akw = dict(arrowstyle='-|>', mutation_scale=7.5, lw=1.15, color='#d95f02', zorder=7)
    ax.annotate('', xy=(4.55, 2.95), xytext=(2.0, 2.95), arrowprops=akw)
    ax.annotate('', xy=(4.55, 1.80), xytext=(4.55, 2.85), arrowprops=akw)
    ax.annotate('', xy=(5.45, 1.80), xytext=(4.55, 1.80), arrowprops=akw)
    ax.annotate('', xy=(5.45, 2.85), xytext=(5.45, 1.80), arrowprops=akw)
    ax.annotate('', xy=(8.10, 2.95), xytext=(5.45, 2.95), arrowprops=akw)

    ax.text(2.55, 6.12, '6061-T6 Al\n($\\sigma_L$)', ha='center', va='center', fontsize=6.6,
            bbox=dict(fc='white', ec='none', alpha=0.86, pad=0.8))
    ax.text(7.45, 6.12, 'CFRP\n($\\sigma_{Rx},\\sigma_{Ry}$)', ha='center', va='center', fontsize=6.6,
            bbox=dict(fc='white', ec='none', alpha=0.86, pad=0.8))
    ax.text(2.60, 5.10, 'Victim', ha='center', fontsize=6.3, color='#08519c', fontweight='bold')
    ax.text(2.60, 2.40, 'Aggressor', ha='center', fontsize=6.3, color='#a50f15', fontweight='bold')
    ax.text(7.30, 5.18, 'Fasteners ($Z_c$)', ha='center', fontsize=6.3, color='#005a32', fontweight='bold',
            bbox=dict(fc='white', ec='none', alpha=0.82, pad=0.5))
    ax.annotate('', xy=(5.32, 5.78), xytext=(6.25, 5.38),
                arrowprops=dict(arrowstyle='->', color='#005a32', lw=0.75))
    ax.text(7.40, 1.48, '2D detour ($J_x,J_y$)', ha='center', fontsize=6.3, color='#a63603', fontweight='bold',
            bbox=dict(fc='white', ec='none', alpha=0.84, pad=0.5))
    ax.text(5.0, 0.35, 'Gap $g$ ($x$–$y$ plan view)', ha='center', va='center', fontsize=6.7, color='#222222')

    # =========================================================================
    # (b) Conventional DG-MTL & Seg-DG Limitation
    # =========================================================================
    ax = ax2
    ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis('off')
    ax.set_title('(b) Conventional DG-MTL / Seg-DG', fontweight='bold', fontsize=8.4, pad=4)

    # Top cross-section: touching buried circular ground cylinders (d_g = t_g, z = -t_g/2)
    ax.add_patch(Rectangle((0.30, 7.35), 9.40, 2.30, fc='#fafafa', ec='#aaaaaa', lw=0.65, ls='--'))
    ax.text(5.0, 9.48, 'Cylinders ($d_g=t_g$, $z^{\\mathrm{lon}}_{\\mathrm{cyl}}$)', ha='center', va='top', fontsize=6.3, style='italic', color='#222222')
    for xc in np.linspace(1.3, 8.7, 13):
        ax.add_patch(Circle((xc, 8.06), 0.21, fc='#bdd7e7', ec='#2171b5', lw=0.65, zorder=4))
    for xw, col in [(3.4, '#c02020'), (4.0, '#c02020'), (6.0, '#1f77b4'), (6.6, '#1f77b4')]:
        ax.add_patch(Circle((xw, 8.72), 0.14, fc=col, ec='black', lw=0.55, zorder=5))
    ax.text(5.0, 7.43, 'Thin-wire log ($\\mathbf{L}^{\\mathrm{lon}}_{\\mathrm{DG}},\\mathbf{C}^{\\mathrm{lon}}_{\\mathrm{DG}}$)',
            ha='center', va='bottom', fontsize=6.0, color='#08306b')

    # Main plan schematic: isolated 1D longitudinal cylinders + end-only Y_g + open seam
    ax.add_patch(Rectangle((0.40, 0.95), 9.20, 5.70, fc='#f8fbfe', ec='#9ecae1', lw=0.75, ls='--'))
    ys_b = [2.15, 3.30, 4.45, 5.60]
    for xe in (0.95, 9.05):
        ax.plot([xe, xe], [ys_b[0], ys_b[-1]], color='#525252', lw=1.25, ls='-.', zorder=4)
        for yy in ys_b:
            ax.scatter([xe], [yy], s=14, c='#525252', zorder=6)
    ax.text(0.95, 6.08, 'End $\\mathbf{Y}_{\\hat{g}}$', ha='center', fontsize=6.4, color='#333333', fontweight='bold')
    ax.text(9.05, 6.08, 'End $\\mathbf{Y}_{\\hat{g}}$', ha='center', fontsize=6.4, color='#333333', fontweight='bold')

    for idx_y, yy in enumerate(ys_b):
        ax.plot([0.95, 4.45], [yy, yy], color='#1f77b4', lw=1.25, zorder=4)
        ax.plot([5.55, 9.05], [yy, yy], color='#1f77b4', lw=1.25, zorder=4)
        if idx_y == 0 or idx_y == 3:
            ax.plot([4.45, 5.55], [yy, yy], color='#31a354', lw=1.6, zorder=5)
        else:
            ax.scatter([4.45, 5.55], [yy, yy], s=20, fc='white', ec='#b30000', lw=1.0, zorder=6)
            ax.plot([4.62, 5.38], [yy, yy], color='#b30000', lw=0.8, ls=':', zorder=3)

    ax.annotate('', xy=(4.15, 3.30), xytext=(1.70, 3.30),
                arrowprops=dict(arrowstyle='-|>', mutation_scale=7.5, lw=1.2, color='#cb181d', zorder=6))
    ax.text(4.30, 3.88, '$\\times$', ha='center', va='center', fontsize=11.5, color='#cb181d', fontweight='bold', zorder=7)
    ax.text(5.0, 1.48, 'No lateral path ($\\mathbf{Y}_{y,n}=\\mathbf{0}$)',
            ha='center', va='center', fontsize=6.2, color='#a50f15', fontweight='bold',
            bbox=dict(fc='#fff5f5', ec='#fcae91', lw=0.65, pad=1.4))
    ax.text(5.0, 0.35, 'Isolated 1D conductors; end-only ties', ha='center', va='center', fontsize=6.7, color='#222222')

    # =========================================================================
    # (c) Proposed Coplanar Flat Strips + Orthogonal TC-DG-MTL Network
    # =========================================================================
    ax = ax3
    ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis('off')
    ax.set_title('(c) Proposed Coplanar TC-DG-MTL', fontweight='bold', fontsize=8.4, pad=4)

    # Top cross-section: coplanar flat strips in z=0 (arbitrary w_k) beneath cylindrical wires
    ax.add_patch(Rectangle((0.30, 7.35), 9.40, 2.30, fc='#fafafa', ec='#aaaaaa', lw=0.65, ls='--'))
    ax.text(5.0, 9.48, 'Coplanar strips ($z=0$, $Z_{s,x},Z_{s,y}$)', ha='center', va='top', fontsize=6.3, style='italic', color='#222222')
    strip_xs = [1.0, 2.1, 3.0, 3.65, 4.3, 5.0, 5.7, 6.35, 7.0, 7.9, 9.0]
    for sL, sR in zip(strip_xs[:-1], strip_xs[1:]):
        ax.add_patch(Rectangle((sL, 8.00), sR - sL - 0.04, 0.16, fc='#6baed6', ec='#08519c', lw=0.65, zorder=4))
    for xw, col in [(3.4, '#c02020'), (4.0, '#c02020'), (6.0, '#1f77b4'), (6.6, '#1f77b4')]:
        ax.add_patch(Circle((xw, 8.72), 0.14, fc=col, ec='black', lw=0.55, zorder=5))
    ax.text(5.0, 7.43, 'Exact flat-strip GMD ($\\mathbf{L}^{\\mathrm{lon}}_x,\\mathbf{C}^{\\mathrm{lon}}_x$)',
            ha='center', va='bottom', fontsize=6.0, color='#08306b')

    # Main plan schematic
    ax.add_patch(Rectangle((0.40, 0.95), 9.20, 5.70, fc='#fffaf5', ec='#fdae6b', lw=0.75, ls='--'))
    xs_c = [1.20, 3.85, 6.15, 8.80]
    for idx_y, yy in enumerate(ys_b):
        ax.plot([xs_c[0], xs_c[1]], [yy, yy], color='#1f77b4', lw=1.3, zorder=4)
        ax.plot([xs_c[2], xs_c[3]], [yy, yy], color='#1f77b4', lw=1.3, zorder=4)
        if idx_y == 0 or idx_y == 3:
            ax.plot([xs_c[1], xs_c[2]], [yy, yy], color='#31a354', lw=1.7, zorder=5)
        else:
            ax.scatter([xs_c[1] + 0.55, xs_c[2] - 0.55], [yy, yy], s=18, fc='white', ec='#b30000', lw=0.95, zorder=6)
            ax.plot([xs_c[1], xs_c[1] + 0.55], [yy, yy], color='#1f77b4', lw=1.1, zorder=4)
            ax.plot([xs_c[2] - 0.55, xs_c[2]], [yy, yy], color='#1f77b4', lw=1.1, zorder=4)
            ax.plot([xs_c[1] + 0.68, xs_c[2] - 0.68], [yy, yy], color='#b30000', lw=0.8, ls=':', zorder=3)

    for xm in xs_c:
        ax.plot([xm, xm], [ys_b[0], ys_b[-1]], color='#1b7837', lw=1.35, zorder=5)
        for yy in ys_b:
            ax.scatter([xm], [yy], s=16, c='black', zorder=7)

    ax.add_patch(FancyArrowPatch((4.05, 3.92), (5.95, 3.92), connectionstyle='arc3,rad=-0.26',
                                 arrowstyle='<->', mutation_scale=7.5, lw=1.1, color='#6a3d9a', zorder=7))
    ax.text(5.0, 4.98, '$\\mathbf{L}_y$ ($L_{y,pq}$)', ha='center', va='center', fontsize=6.4, color='#54278f', fontweight='bold')

    akw2 = dict(arrowstyle='-|>', mutation_scale=7.0, lw=1.15, color='#d95f02', zorder=8)
    ax.annotate('', xy=(3.58, 3.30), xytext=(1.60, 3.30), arrowprops=akw2)
    ax.annotate('', xy=(3.58, 2.22), xytext=(3.58, 3.22), arrowprops=akw2)
    ax.annotate('', xy=(6.42, 2.15), xytext=(3.85, 2.15), arrowprops=akw2)
    ax.annotate('', xy=(6.42, 3.22), xytext=(6.42, 2.22), arrowprops=akw2)
    ax.annotate('', xy=(8.40, 3.30), xytext=(6.42, 3.30), arrowprops=akw2)

    ax.text(2.52, 6.08, '$\\mathbf{Y}_{x,n}$ (blue)', ha='center', fontsize=6.4, color='#08306b', fontweight='bold')
    ax.text(7.48, 6.08, '$\\mathbf{Y}_{y,n}$ (green)', ha='center', fontsize=6.4, color='#005a32', fontweight='bold')
    ax.text(5.0, 1.48, 'KCL-coupled 2D detour', ha='center', va='center', fontsize=6.2, color='#a63603', fontweight='bold',
            bbox=dict(fc='white', ec='#fdae6b', lw=0.55, pad=1.2))
    ax.text(5.0, 0.35, 'Common-node KCL ($\\mathbf{Y}_{x,n}+\\mathbf{Y}_{y,n}$)', ha='center', va='center', fontsize=6.7, color='#222222')

    fig.savefig(OUT / 'fig1_modeling_concept.pdf', bbox_inches='tight')
    plt.close(fig)
    print('EXPORTED FIG1 CONCEPT:', OUT / 'fig1_modeling_concept.pdf')


if __name__ == '__main__':
    make_fig1()
