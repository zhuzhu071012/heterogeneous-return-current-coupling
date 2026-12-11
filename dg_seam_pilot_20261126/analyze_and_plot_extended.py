"""Analyze all 7 unseen FEKO blind-holdout cases, Zc/anisotropy sweeps, and generate 3 visual figures."""
import csv, shutil
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LogNorm

P = Path(__file__).resolve().parent
ART = Path(r'C:\Users\DELL\.gemini\antigravity\brain\a68295b9-e92c-4b4c-a9c4-51d435075c4c')


def load(name):
    with (P / name).open() as f:
        return list(csv.DictReader(f))


def z(r, k):
    return complex(float(r[k + '_real']), float(r[k + '_imag']))


def dB(v):
    return 20.0 * np.log10(max(abs(v), 1e-30))


def err(a, b):
    return 20.0 * np.log10(abs(a / b)), float(np.angle(a / b, deg=True))


feko_h = load('feko_holdout_responses.csv')
dg_h = load('dg_holdout_responses.csv')
feko_s1 = load('feko_seam_responses.csv')
aniso = load('dg_anisotropy_zc_sweep.csv')
cur = np.load(P / 'dg_current_maps.npz')

cases = ['AC_edge2_Rc50m', 'AC_edge2_Rc500m', 'AC_asym3', 'AC_edge2_h8mm', 'AC_edge2_R200', 'AC_edge2_sig2k', 'AC_edge2_sig40k']
freqs = [1e6, 10e6, 100e6, 300e6]

def gfh(case, mode, f):
    return [r for r in feko_h if r['case'] == case and r['mode'] == mode and float(r['f_Hz']) == f][0]

def gdh(method, case, mode, f):
    return [r for r in dg_h if r['method'] == method and r['case'] == case and r['mode'] == mode and float(r['f_Hz']) == f][0]

print('=== BLIND HOLDOUT VALIDATION (ZERO FITTING PARAMETERS): TC_DG_MTL vs Legacy_DG vs FEKO ===')
h_summary = []
for mode in ('CM', 'DM'):
    sfx = '_c' if mode == 'CM' else '_d'
    print(f'\n================ {mode} HOLDOUTS (Model - FEKO) ================')
    for case in cases:
        print(f'  Case: {case}')
        for f in freqs:
            rf = gfh(case, mode, f)
            rt = gdh('TC_DG_MTL', case, mode, f)
            rl = gdh('Legacy_DG', case, mode, f)
            dn_t, pn_t = err(z(rt, 'NEXT' + sfx), z(rf, 'NEXT' + sfx))
            df_t, pf_t = err(z(rt, 'FEXT' + sfx), z(rf, 'FEXT' + sfx))
            dn_l, pn_l = err(z(rl, 'NEXT' + sfx), z(rf, 'NEXT' + sfx))
            df_l, pf_l = err(z(rl, 'FEXT' + sfx), z(rf, 'FEXT' + sfx))
            print(f'    {f/1e6:3.0f}MHz | Legacy: NEXT({dn_l:+6.2f}dB,{pn_l:+6.1f}deg) FEXT({df_l:+6.2f}dB,{pf_l:+6.1f}deg) | TC-DG: NEXT({dn_t:+6.2f}dB,{pn_t:+6.1f}deg) FEXT({df_t:+6.2f}dB,{pf_t:+6.1f}deg)')
            h_summary.append(dict(case=case, mode=mode, f_Hz=f,
                                  leg_NEXT_dB=dn_l, leg_FEXT_dB=df_l, leg_NEXT_deg=pn_l,
                                  tc_NEXT_dB=dn_t, tc_FEXT_dB=df_t, tc_NEXT_deg=pn_t, tc_FEXT_deg=pf_t))

print('\n=== AGGREGATE BLIND HOLDOUT SUMMARY (ALL 7 UNSEEN CASES, 1-300 MHz) ===')
for mode in ('CM', 'DM'):
    sub = [r for r in h_summary if r['mode'] == mode]
    print(f'  {mode} Legacy_DG: mean|NEXT|={np.mean([abs(r["leg_NEXT_dB"]) for r in sub]):5.2f}dB, mean|FEXT|={np.mean([abs(r["leg_FEXT_dB"]) for r in sub]):5.2f}dB, max|dB|={max(max(abs(r["leg_NEXT_dB"]),abs(r["leg_FEXT_dB"])) for r in sub):5.2f}dB')
    print(f'  {mode} TC_DG_MTL: mean|NEXT|={np.mean([abs(r["tc_NEXT_dB"]) for r in sub]):5.2f}dB, mean|FEXT|={np.mean([abs(r["tc_FEXT_dB"]) for r in sub]):5.2f}dB, max|dB|={max(max(abs(r["tc_NEXT_dB"]),abs(r["tc_FEXT_dB"])) for r in sub):5.2f}dB, mean|deg|={np.mean([0.5*(abs(r["tc_NEXT_deg"])+abs(r["tc_FEXT_deg"])) for r in sub]):4.1f}deg')

with (P / 'holdout_comparison_summary.csv').open('w', newline='') as f_out:
    w = csv.DictWriter(f_out, fieldnames=list(h_summary[0]))
    w.writeheader()
    w.writerows(h_summary)

# Check anisotropy spread between UD_0deg and UD_90deg
print('\n=== CFRP ANISOTROPY EFFECT (UD_0deg vs UD_90deg on AC_edge2 CM NEXT) ===')
f_dense = sorted({float(r['f_Hz']) for r in aniso})
def gan(lbl, mode, f):
    return [r for r in aniso if r['label'] == lbl and r['mode'] == mode and float(r['f_Hz']) == f][0]
for idx in (0, 6, 12, 18, 25, 34):
    f = f_dense[idx]
    v0 = dB(z(gan('UD_0deg', 'CM', f), 'NEXT_c'))
    v90 = dB(z(gan('UD_90deg', 'CM', f), 'NEXT_c'))
    viso = dB(z(gan('Iso_16p5k', 'CM', f), 'NEXT_c'))
    vrc500 = dB(z(gan('Rc_500mOhm', 'CM', f), 'NEXT_c'))
    vzc = dB(z(gan('Zc_500m_2nH', 'CM', f), 'NEXT_c'))
    print(f'  f={f/1e6:7.3f} MHz: Iso={viso:6.2f}dB | UD0={v0:6.2f}dB | UD90={v90:6.2f}dB (UD0-UD90={v0-v90:+5.2f}dB) | Rc500={vrc500:6.2f}dB ({vrc500-viso:+5.2f}dB) | Zc500+2nH={vzc:6.2f}dB ({vzc-viso:+5.2f}dB)')

# ==============================================================================
# FIGURE 1: 2D Return-Current Vector & Magnitude Maps (CM @ 100 MHz)
# ==============================================================================
plt.rcParams.update({'font.size': 9.2})
fig, axes = plt.subplots(2, 2, figsize=(12.5, 7.6), constrained_layout=True)

def plot_2d_current(ax, tag, title, bridges_mm):
    x_mid = cur[tag + '_x_mid'] * 1e3      # (n_spans,) mm
    x_nodes = cur[tag + '_x_nodes'] * 1e3  # (n_nodes,) mm
    sy = cur[tag + '_strip_y'] * 1e3       # (48,) mm
    Jx = cur[tag + '_Jx']                  # (n_spans, 48) complex A/m
    Jy_n = cur[tag + '_Jy_nodes']          # (n_nodes, 47) complex A/m

    # Interpolate Jx and Jy onto a uniform visualization grid for clean heatmap + quiver!
    # Exclude seam gap [119, 121] from left/right interpolation? Better: evaluate directly on (x_mid, sy)
    # Interpolate Jy_nodes (n_nodes, 47) to (n_spans, 48):
    # First y: average adjacent y-edges onto strip centers sy (0 at outer plate edges)
    Jy_s = np.zeros((len(x_nodes), len(sy)), dtype=complex)
    Jy_s[:, 0] = 0.5 * Jy_n[:, 0]
    Jy_s[:, 1:-1] = 0.5 * (Jy_n[:, :-1] + Jy_n[:, 1:])
    Jy_s[:, -1] = 0.5 * Jy_n[:, -1]
    # Then x: average node m and m+1 onto span midpoint m (zero inside open gap!)
    Jy_mid = 0.5 * (Jy_s[:-1, :] + Jy_s[1:, :])
    gap_idx = int(np.argmin(np.abs(x_mid - 120.0)))
    Jy_mid[gap_idx, :] = 0.0

    # Magnitude |J| = sqrt(|Jx|^2 + |Jy|^2)
    Jmag = np.sqrt(np.abs(Jx)**2 + np.abs(Jy_mid)**2)
    # Build pcolormesh edges
    x_edges = x_nodes
    dy = sy[1] - sy[0]
    y_edges = np.r_[sy - 0.5 * dy, sy[-1] + 0.5 * dy]

    # Mask open gap cells (where Jmag == 0 inside gap)
    Jplot = np.ma.masked_where(Jmag < 1e-6, Jmag)
    im = ax.pcolormesh(x_edges, y_edges, Jplot.T, shading='flat', cmap='inferno',
                       norm=LogNorm(vmin=3e-4, vmax=3e-1))

    # Real-part phase-aligned snapshot of vector flow: pick dominant phase of total CM current at x=60mm
    ref_phase = np.angle(np.sum(Jx[len(x_mid)//4, :]))
    u_vec = np.real(Jx * np.exp(-1j * ref_phase))
    v_vec = np.real(Jy_mid * np.exp(-1j * ref_phase))

    # Normalize arrow lengths gently (log-compressed) so both strong & detour vectors are crisp!
    mag_rv = np.hypot(u_vec, v_vec)
    # Subsample for clean uncluttered quiver
    sx_idx = [i for i in range(len(x_mid)) if i != gap_idx]
    sy_idx = np.arange(1, len(sy), 2)
    X_q, Y_q = np.meshgrid(x_mid[sx_idx], sy[sy_idx], indexing='ij')
    U_q = u_vec[np.ix_(sx_idx, sy_idx)]
    V_q = v_vec[np.ix_(sx_idx, sy_idx)]
    M_q = np.hypot(U_q, V_q)
    scale_q = np.where(M_q > 1e-4, np.power(M_q / (M_q.max() + 1e-30), 0.38) / (M_q + 1e-30), 0.0)
    ax.quiver(X_q, Y_q, U_q * scale_q, V_q * scale_q, color='cyan', alpha=0.88,
              scale=26, width=0.0032, headwidth=3.8, headlength=4.5)

    # Overlay physical features: Al|CFRP seam, open gap, fasteners, wires, ground pins
    ax.axvline(120, color='white', ls=':', lw=0.8, alpha=0.6)
    if bridges_mm is not None:
        # Draw white/gray open slit bars outside bridges
        y_pts = [-60.0]
        for lo, hi in bridges_mm:
            y_pts.extend([lo, hi])
        y_pts.append(60.0)
        for k in range(0, len(y_pts), 2):
            if y_pts[k + 1] > y_pts[k]:
                ax.fill_between([119, 121], y_pts[k], y_pts[k + 1], color='#222222', edgecolor='white', lw=0.6, zorder=4)
        for lo, hi in bridges_mm:
            ax.fill_between([119, 121], lo, hi, color='#00ff88', alpha=0.35, edgecolor='#00ff88', lw=1.2, zorder=5)

    # Aggressor & victim wire tracks + 4 ground pins
    ax.plot([20, 220], [-10, -10], color='#ffee33', lw=2.0, ls='-', alpha=0.9, label='Aggressor pair (y=-10mm)')
    ax.plot([20, 220], [+10, +10], color='#66ccff', lw=1.8, ls='--', alpha=0.9, label='Victim pair (y=+10mm)')
    ax.scatter([20, 220, 20, 220], [-10, -10, 10, 10], c=['#ffee33', '#ffee33', '#66ccff', '#66ccff'],
               edgecolors='black', s=38, zorder=6)
    ax.text(55, 51, 'Al (3.5e7 S/m)', color='white', fontsize=8.5, weight='bold', ha='center')
    ax.text(185, 51, 'CFRP (1.65e4 S/m)', color='white', fontsize=8.5, weight='bold', ha='center')
    ax.set(xlim=(0, 240), ylim=(-60, 60), xlabel='x (mm)', ylabel='y (mm)', title=title)
    return im

im0 = plot_2d_current(axes[0, 0], 'AC_continuous_100M', '(a) AC Continuous Seam (TC-DG-MTL, 100 MHz CM)', None)
im1 = plot_2d_current(axes[0, 1], 'AC_edge2_100M',      '(b) AC 2 Edge Fasteners: Transverse Detour (TC-DG-MTL)', [(-42.5, -37.5), (37.5, 42.5)])
im2 = plot_2d_current(axes[1, 0], 'AC_asym3_100M',      '(c) AC 3 Asymmetric Fasteners: Victim Crowding (TC-DG-MTL)', [(-47.5, -42.5), (7.5, 12.5), (42.5, 47.5)])
im3 = plot_2d_current(axes[1, 1], 'AC_edge2_leg_100M',  '(d) Legacy DG on AC_edge2: Jy=0 (No Transverse Flow)', [(-42.5, -37.5), (37.5, 42.5)])

cbar = fig.colorbar(im1, ax=axes, shrink=0.88, pad=0.015)
cbar.set_label('Plate Return Current Magnitude |J| (A/m)')
axes[0, 0].legend(loc='lower right', fontsize=7.5, facecolor='#111111', labelcolor='white', framealpha=0.75)
fig.suptitle('2D Plate Return-Current Distribution & Seam-Detour Mechanism (100 MHz CM, Green = Fasteners, Black = 2mm Gap)', fontsize=11.5)
fig.savefig(P / 'return_current_2d_vectors.png', dpi=200)
shutil.copy(P / 'return_current_2d_vectors.png', ART / 'return_current_2d_vectors.png')
plt.close(fig)

# ==============================================================================
# FIGURE 2: Blind Holdout Validation (7 Unseen Configurations vs FEKO)
# ==============================================================================
fig, axes = plt.subplots(2, 3, figsize=(13.5, 7.6), constrained_layout=True)
fx = [f / 1e6 for f in freqs]
h_panels = [
    (axes[0, 0], 'AC_edge2_Rc50m',  'CM', 'NEXT_c', 'Holdout 1: Rc = 50 mOhm/fastener (CM)'),
    (axes[0, 1], 'AC_edge2_Rc500m', 'CM', 'NEXT_c', 'Holdout 2: Rc = 500 mOhm/fastener (CM)'),
    (axes[0, 2], 'AC_asym3',        'CM', 'NEXT_c', 'Holdout 3: 3 Asymmetric Fasteners (CM)'),
    (axes[1, 0], 'AC_edge2_h8mm',   'CM', 'NEXT_c', 'Holdout 4: Unseen Wire Height h=8mm (CM)'),
    (axes[1, 1], 'AC_edge2_R200',   'CM', 'NEXT_c', 'Holdout 5: Unseen Load R=200 Ohm (CM)'),
]
for ax, case, mode, key, title in h_panels:
    ax.semilogx(fx, [dB(z(gfh(case, mode, f), key)) for f in freqs], 'ko-', lw=2.0, ms=7, label='FEKO M1 (blind truth)')
    ax.semilogx(fx, [dB(z(gdh('Legacy_DG', case, mode, f), key)) for f in freqs], 'r^--', lw=1.5, ms=6, label='Legacy DG')
    ax.semilogx(fx, [dB(z(gdh('TC_DG_MTL', case, mode, f), key)) for f in freqs], 'gD-', lw=1.9, ms=6, label='TC-DG-MTL (zero fit)')
    ax.set(title=title, xlabel='Frequency (MHz)', ylabel='|NEXT_CM| (dB)')
    ax.grid(True, which='both', alpha=0.3)
    ax.legend(fontsize=7.8, loc='best')

# Panel 6: Bar chart of mean |dB| error across ALL 7 blind holdouts (CM NEXT)
ax = axes[1, 2]
short_lbl = ['Rc50m', 'Rc500m', 'asym3', 'h=8mm', 'R=200', 'sig2k', 'sig40k']
x = np.arange(len(cases)); w = 0.36
leg_e = [np.mean([abs(r['leg_NEXT_dB']) for r in h_summary if r['case'] == c and r['mode'] == 'CM']) for c in cases]
tc_e = [np.mean([abs(r['tc_NEXT_dB']) for r in h_summary if r['case'] == c and r['mode'] == 'CM']) for c in cases]
ax.bar(x - w/2, leg_e, width=w, color='#d62728', label='Legacy DG')
ax.bar(x + w/2, tc_e, width=w, color='#2ca02c', label='TC-DG-MTL')
ax.set_xticks(x); ax.set_xticklabels(short_lbl, rotation=22, ha='right')
ax.set(title='All 7 Blind Holdouts: Mean |dB| Error (CM)', ylabel='Mean |Error| (dB)')
ax.grid(True, axis='y', alpha=0.3); ax.legend(fontsize=8)

fig.suptitle('Blind Holdout Extrapolation (Zero Fitting Parameters): TC-DG-MTL vs Legacy DG vs FEKO', fontsize=12)
fig.savefig(P / 'holdout_blind_validation.png', dpi=200)
shutil.copy(P / 'holdout_blind_validation.png', ART / 'holdout_blind_validation.png')
plt.close(fig)

# ==============================================================================
# FIGURE 3: CFRP Anisotropy (20:1) & Fastener Contact Impedance Z_c (100 kHz - 300 MHz)
# ==============================================================================
fig, axes = plt.subplots(1, 2, figsize=(12.2, 4.8), constrained_layout=True)
fd_MHz = [f / 1e6 for f in f_dense]

# Left: CFRP Anisotropy (with FEKO isotropic bounds sig2k, 16.5k, 40k!)
ax = axes[0]
for lbl, sty, name in [
    ('Iso_2k',    'b--', 'TC-DG Iso 2 kS/m (lower bound)'),
    ('UD_90deg',  'c-',  'TC-DG UD-90 deg (sx=2k, sy=40k)'),
    ('Iso_16p5k', 'k-',  'TC-DG Iso 16.5 kS/m (baseline)'),
    ('UD_0deg',   'r-',  'TC-DG UD-0 deg (sx=40k, sy=2k)'),
    ('Iso_40k',   'g--', 'TC-DG Iso 40 kS/m (upper bound)'),
]:
    ax.semilogx(fd_MHz, [dB(z(gan(lbl, 'CM', f), 'NEXT_c')) for f in f_dense], sty, lw=1.8, label=name)
# Overlay FEKO points for 2k, 16.5k, 40k
ax.semilogx(fx, [dB(z(gfh('AC_edge2_sig2k', 'CM', f), 'NEXT_c')) for f in freqs], 'bo', ms=6.5, mfc='none', mew=1.7, ls='none', label='FEKO Iso 2 kS/m')
ax.semilogx(fx, [dB(z([r for r in feko_s1 if r['kind']=='AC' and r['seam']=='edge2' and r['mode']=='CM' and r['level']=='M1' and float(r['f_Hz'])==f][0], 'NEXT_c')) for f in freqs], 'ko', ms=6.5, mfc='none', mew=1.7, ls='none', label='FEKO Iso 16.5 kS/m')
ax.semilogx(fx, [dB(z(gfh('AC_edge2_sig40k', 'CM', f), 'NEXT_c')) for f in freqs], 'gs', ms=6.5, mfc='none', mew=1.7, ls='none', label='FEKO Iso 40 kS/m')
ax.set(title='CFRP Anisotropy Effect on AC_edge2 CM NEXT (20:1 Ratio)', xlabel='Frequency (MHz)', ylabel='|NEXT_CM| (dB)')
ax.grid(True, which='both', alpha=0.3); ax.legend(fontsize=7.3, loc='lower right')

# Right: Fastener Contact Impedance Zc = Rc + jwLc (with FEKO Rc=0, 50m, 500m overlaid!)
ax = axes[1]
for lbl, sty, name in [
    ('Rc_0mOhm',    'k-',  'TC-DG Ideal Al fastener (Rc~0)'),
    ('Rc_50mOhm',   'b-',  'TC-DG Rc = 50 mOhm / fastener'),
    ('Rc_500mOhm',  'r-',  'TC-DG Rc = 500 mOhm / fastener'),
    ('Zc_500m_2nH', 'm--', 'TC-DG Zc = 500 mOhm + j*w*(2 nH)'),
]:
    ax.semilogx(fd_MHz, [dB(z(gan(lbl, 'CM', f), 'NEXT_c')) for f in f_dense], sty, lw=1.9, label=name)
ax.semilogx(fx, [dB(z([r for r in feko_s1 if r['kind']=='AC' and r['seam']=='edge2' and r['mode']=='CM' and r['level']=='M1' and float(r['f_Hz'])==f][0], 'NEXT_c')) for f in freqs], 'ko', ms=6.5, mfc='none', mew=1.7, ls='none', label='FEKO Rc~0')
ax.semilogx(fx, [dB(z(gfh('AC_edge2_Rc50m', 'CM', f), 'NEXT_c')) for f in freqs], 'bs', ms=6.5, mfc='none', mew=1.7, ls='none', label='FEKO Rc=50 mOhm')
ax.semilogx(fx, [dB(z(gfh('AC_edge2_Rc500m', 'CM', f), 'NEXT_c')) for f in freqs], 'r^', ms=7.0, mfc='none', mew=1.7, ls='none', label='FEKO Rc=500 mOhm')
ax.set(title='Fastener Contact Impedance Zc Effect on AC_edge2 CM NEXT', xlabel='Frequency (MHz)', ylabel='|NEXT_CM| (dB)')
ax.grid(True, which='both', alpha=0.3); ax.legend(fontsize=7.5, loc='lower right')

fig.suptitle('Physical Extensions of TC-DG-MTL: CFRP Ply Anisotropy & Fastener Contact Impedance Zc', fontsize=11.5)
fig.savefig(P / 'anisotropy_and_zc_curves.png', dpi=200)
shutil.copy(P / 'anisotropy_and_zc_curves.png', ART / 'anisotropy_and_zc_curves.png')
plt.close(fig)
print('ALL 3 FIGURES GENERATED AND COPIED')
